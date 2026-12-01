"""Holt die eingebaute Texterkennung (Tesseract) für den Build nach build/vendor/tesseract.

Version, Download-Adressen und SHA-256 stehen in packaging/tesseract.json. Der Installer der UB Mannheim wird in
build/vendor zwischengespeichert, geprüft und mit 7-Zip entpackt (nicht ausgeführt). Übernommen werden tesseract.exe
und die DLLs, die es tatsächlich lädt (aus den Importtabellen bestimmt), ohne Debug-Abschnitte; dazu die Sprachdaten
(tessdata_fast) und die Konfigurationen für die TSV-Ausgabe. Am Ende eine Probe: eine Seite erkennen.

Aufruf: python packaging/fetch_tesseract.py
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "packaging"))
from fetch_llama import download, sha256  # noqa: E402
from pe_strip import strip_debug  # noqa: E402

CONFIG = json.loads((ROOT / "packaging" / "tesseract.json").read_text(encoding="utf-8"))
VENDOR = ROOT / "build" / "vendor"
TARGET = VENDOR / "tesseract"
PROBE = ("Die Hochschule prüft, wie Studierende mit künstlicher Intelligenz schreiben. "
         "Größere Änderungen betreffen Prüfungen. The university examines how students write. ") * 4


def seven_zip() -> str:
    for c in (shutil.which("7z"), r"C:\Program Files\7-Zip\7z.exe", r"C:\Program Files (x86)\7-Zip\7z.exe"):
        if c and Path(c).is_file():
            return c
    raise SystemExit("7-Zip (7z.exe) nicht gefunden – nötig zum Entpacken des Tesseract-Installers. "
                     "Installation: winget install 7zip.7zip")


def dependencies(folder: Path, exe: str = "tesseract.exe") -> list[str]:
    """DLLs aus dem Ordner, die exe direkt oder indirekt lädt (Systembibliotheken bleiben weg)."""
    import pefile

    have = {p.name.lower(): p.name for p in folder.glob("*.dll")}
    need: list[str] = []
    todo = [exe]
    while todo:
        pe = pefile.PE(str(folder / todo.pop()), fast_load=True)
        pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"]])
        for entry in getattr(pe, "DIRECTORY_ENTRY_IMPORT", []):
            name = entry.dll.decode().lower()
            if name in have and have[name] not in need:
                need.append(have[name])
                todo.append(have[name])
        pe.close()
    return sorted(need, key=str.lower)


def third_party(dlls: list[str]) -> str:
    lines = [f"Tesseract {CONFIG['version']} – eingebaute Texterkennung von Zotivity / built-in text recognition",
             "",
             "Quelle / Source: Windows-Installer der UB Mannheim (gebaut mit MSYS2/MinGW-w64)",
             f"  {CONFIG['windows-x64']['url']}",
             f"  SHA-256 {CONFIG['windows-x64']['sha256']}",
             "Daraus übernommen: tesseract.exe und die DLLs, die es lädt; Debug-Abschnitte entfernt (sonst unverändert).",
             f"Sprachdaten: {CONFIG['tessdata']['repo']} ({CONFIG['tessdata']['tag']}, "
             f"Commit {CONFIG['tessdata']['commit']})",
             "",
             "Bestandteile und Lizenzen / Components and licenses:"]
    lines += [f"- {name}: {lic} ({url})" for name, lic, url in CONFIG["components"]]
    lines += ["",
              "Lizenztexte in diesem Ordner: LICENSE-Tesseract (Apache-2.0), LICENSE-tessdata_fast (Apache-2.0),",
              "GPL-2.0.txt (JBIG-KIT), LGPL-2.1.txt (libiconv). Quelltexte der Windows-Bibliotheken:",
              "https://github.com/msys2/MINGW-packages (Paketrezepte) und die oben genannten Projektseiten.",
              "",
              "Enthaltene Dateien / Included files: tesseract.exe, " + ", ".join(dlls)]
    return "\n".join(lines) + "\n"


def probe(folder: Path) -> str:
    """Eine erzeugte Seite erkennen (Deutsch und Englisch, TSV wie in Zotivity). Gibt die erkannten Wörter zurück."""
    sys.path.insert(0, str(ROOT / "src"))
    import pypdfium2 as pdfium

    from zotivity.extract import pdfmake
    from zotivity.extract.pdf import _render_gray

    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "probe.pdf"
        pdf.write_bytes(pdfmake.build([pdfmake.text_page(PROBE)]))
        doc = pdfium.PdfDocument(str(pdf))
        try:
            arr = _render_gray(doc[0], 200)
        finally:
            doc.close()
        img = Path(tmp) / "probe.pgm"
        img.write_bytes(f"P5\n{arr.shape[1]} {arr.shape[0]}\n255\n".encode() + arr.tobytes())
        r = subprocess.run([str(folder / "tesseract.exe"), str(img), "stdout", "--tessdata-dir", str(folder / "tessdata"),
                            "-l", "deu+eng", "--psm", "3", "tsv"], capture_output=True, timeout=120)
    if r.returncode != 0:
        raise SystemExit(f"Tesseract-Probe fehlgeschlagen: {r.stderr.decode('utf-8', 'replace')[:300]}")
    rows = [row.split("\t") for row in r.stdout.decode("utf-8", "replace").splitlines()[1:]]
    return " ".join(row[11] for row in rows if len(row) > 11 and row[0] == "5" and row[11].strip())


def main() -> None:
    if sys.platform != "win32":
        raise SystemExit("Nur das Windows-Paket ist eingetragen (packaging/tesseract.json).")
    spec, data = CONFIG["windows-x64"], CONFIG["tessdata"]
    build_id = f"{CONFIG['version']} {data['commit']}"
    stamp = TARGET / "BUILD.txt"
    if stamp.exists() and stamp.read_text(encoding="utf-8").strip() == build_id:
        print(f"Tesseract {CONFIG['version']} ist bereits vorhanden: {TARGET}")
        return
    VENDOR.mkdir(parents=True, exist_ok=True)
    installer = VENDOR / spec["asset"]
    if not installer.exists() or sha256(installer) != spec["sha256"]:
        download(spec["url"], installer)
    if sha256(installer) != spec["sha256"]:
        installer.unlink()
        raise SystemExit("Prüfsumme des Tesseract-Installers stimmt nicht – abgebrochen.")
    cache = VENDOR / f"tessdata_fast-{data['commit'][:12]}"
    cache.mkdir(exist_ok=True)
    for name, digest in data["files"].items():
        file = cache / name
        if not file.exists() or sha256(file) != digest:
            download(f"https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/{data['commit']}/{name}", file)
        if sha256(file) != digest:
            file.unlink()
            raise SystemExit(f"Prüfsumme von tessdata_fast/{name} stimmt nicht – abgebrochen.")

    if TARGET.exists():
        shutil.rmtree(TARGET)
    with tempfile.TemporaryDirectory(dir=VENDOR) as tmp:
        extracted = Path(tmp)
        r = subprocess.run([seven_zip(), "x", "-y", f"-o{extracted}", str(installer)], capture_output=True)
        if r.returncode != 0:
            raise SystemExit(f"Entpacken fehlgeschlagen: {r.stderr.decode('utf-8', 'replace')[:300]}")
        dlls = dependencies(extracted)
        if len(dlls) != CONFIG["dll_count"]:
            raise SystemExit(f"Tesseract lädt {len(dlls)} DLLs statt {CONFIG['dll_count']} – Paket geändert? "
                             "Liste in packaging/tesseract.json (components, dll_count) prüfen.")
        (TARGET / "tessdata" / "configs").mkdir(parents=True)
        for name in ["tesseract.exe", *dlls]:
            (TARGET / name).write_bytes(strip_debug((extracted / name).read_bytes()))
        for name in CONFIG["configs"]:
            shutil.copy2(extracted / "tessdata" / "configs" / name, TARGET / "tessdata" / "configs" / name)
        lic = TARGET / "licenses"
        lic.mkdir()
        shutil.copy2(extracted / "doc" / "LICENSE", lic / "LICENSE-Tesseract")
    for name in data["files"]:
        if name.endswith(".traineddata"):
            shutil.copy2(cache / name, TARGET / "tessdata" / name)
    shutil.copy2(cache / "LICENSE", lic / "LICENSE-tessdata_fast")
    for name in ("GPL-2.0.txt", "LGPL-2.1.txt"):
        shutil.copy2(ROOT / "packaging" / "licenses" / name, lic / name)
    (lic / "THIRD-PARTY.txt").write_text(third_party(dlls), encoding="utf-8")

    words = probe(TARGET)
    if not all(w in words for w in ("Hochschule", "Prüfungen", "university")):
        raise SystemExit(f"Tesseract-Probe: Text nicht erkannt ({words[:200]!r})")
    stamp.write_text(build_id, encoding="utf-8")
    total = sum(p.stat().st_size for p in TARGET.rglob("*") if p.is_file())
    print(f"Tesseract {CONFIG['version']}: {len(dlls)} DLLs, {total / 1e6:.1f} MB in {TARGET} (Probe bestanden)")


if __name__ == "__main__":
    main()

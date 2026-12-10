"""Sicherung aller Daten als ZIP-Datei in einen selbst gewählten Ordner (z. B. switchdrive, OneDrive, USB-Stick) und
Import einer solchen Sicherung (Einstellungen → Programm & Daten).

Die eingebaute Sicherung des Index (``Indexer.maybe_backup``) liegt im Datenordner, also auf demselben Laufwerk.
Diese hier packt alles, was sich nicht aus Zotero wiederherstellen lässt, in eine ZIP-Datei:

- ``index.sqlite3`` – Index, Projekte, Korpora, Chats, Forschungsstände, Auswertungsblätter (konsistente Kopie über
  die Sicherungsschnittstelle von SQLite, auch während Zotivity läuft);
- ``research.db`` – die Recherchen;
- ``usage.sqlite3`` – der Verlauf der Kosten (nur Zahlen);
- ``settings.json`` – die Einstellungen;
- ``csl-styles/`` – eigene Zitierstile aus dem CSL-Editor;
- ``models/*.json`` – eigene Embedding-Modelle und Präfixe (nicht die Modelldateien selbst);
- ``zotivity-sicherung.json`` – Manifest: Version, Datum, Rechner, Prüfsummen, Anbieter mit gespeichertem Schlüssel
  (nur die Namen).

API-Schlüssel gehören nicht dazu: Sie bleiben im Schlüsselspeicher des Betriebssystems.

Jede Sicherung ist eine Datei ``Zotivity-Sicherung-JJJJMMTT-HHMMSS.zip``. Sie entsteht zuerst unter einem Namen mit
``.unfertig`` und wird erst am Ende umbenannt; es bleiben die zwei neuesten (frühere Sicherungsordner gleichen Namens
zählen mit). Andere Dateien im gewählten Ordner fasst Zotivity nie an.

Import: Zotivity prüft die Sicherung (Manifest, Version, Prüfsummen, SQLite), legt vorher eine Sicherheitskopie der
jetzigen Daten an (``Vor-Import-….zip`` im Datenordner) und entpackt in ``import-bereit``. Ersetzt werden die Dateien
erst beim nächsten Start, bevor eine Datenbank geöffnet ist (``apply_pending_import``) – das Programm startet dafür
neu. Geht beim Tauschen etwas schief, kommen die bisherigen Dateien zurück.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import platform
import re
import shutil
import sqlite3
import threading
import time
import zipfile
from datetime import datetime
from pathlib import Path

from zotivity import __version__, paths

log = logging.getLogger(__name__)

PREFIX = "Zotivity-Sicherung-"
NAME_RE = re.compile(r"^Zotivity-Sicherung-(\d{8}-\d{6})(\.zip)?$")
SAFETY_PREFIX = "Vor-Import-"
SAFETY_RE = re.compile(r"^Vor-Import-(\d{8}-\d{6})\.zip$")
MANIFEST = "zotivity-sicherung.json"
KEEP = 2  # so viele Sicherungen bleiben im Ordner (Wunsch: wegen der Grösse nur zwei)
SAFETY_DAYS = 7  # Sicherheitskopie vor einem Import: so lange mindestens behalten
META_AT = "external_backup_at"
META_ERROR = "external_backup_error"
META_BYTES = "external_backup_bytes"
STARTUP_DELAY = 120  # Sekunden nach dem Start, damit der Start selbst nicht gebremst wird
MIN_RESERVE = 200 * 1024 ** 2  # Reserve auf dem Laufwerk: 10 % der Sicherung, mindestens 200 MB
STAGE = "import-bereit"
STAGE_INFO = "import.json"
REPORT = "import-bericht.json"
PARKED = "import-alt"
DBS = ("index.sqlite3", "research.db", "usage.sqlite3")
CLOUD_HINTS = ("switchdrive", "onedrive", "dropbox", "google drive", "googledrive", "icloud", "nextcloud", "owncloud",
               "box sync", "pcloud")
CHUNK = 1024 * 1024

RESTORE_TEXT = """Zotivity – Sicherung wiederherstellen / Restoring a backup

Am einfachsten: Zotivity → Einstellungen → Programm & Daten → «Sicherung importieren …» und diese ZIP-Datei wählen.
Zotivity legt vorher eine Sicherheitskopie der jetzigen Daten an und startet danach neu.

Von Hand:
1. Zotivity beenden (auch im Hintergrund: Symbol im Infobereich bzw. Task-Manager).
2. Den Datenordner öffnen: Windows %LOCALAPPDATA%\\Zotivity (Einstellungen → Programm & Daten zeigt ihn).
3. Die Dateien und Ordner aus dieser ZIP-Datei dorthin entpacken und die vorhandenen ersetzen
   (index.sqlite3, research.db, usage.sqlite3, settings.json, csl-styles, models). Dateien mit -wal oder -shm am Ende
   im Datenordner vorher löschen.
4. Zotivity starten. API-Schlüssel sind nicht in der Sicherung: unter Einstellungen erneut eintragen, falls
   es ein anderer Computer ist.

Easiest: Zotivity → Settings → Program & data → “Import backup …” and choose this ZIP file. Zotivity first saves a
safety copy of the current data and restarts afterwards.

By hand:
1. Quit Zotivity (also in the background: notification area icon or Task Manager).
2. Open the data folder: Windows %LOCALAPPDATA%\\Zotivity (Settings → Program & data shows it).
3. Extract the files and folders of this ZIP file there, replacing the existing ones (index.sqlite3, research.db,
   usage.sqlite3, settings.json, csl-styles, models). Delete files ending in -wal or -shm in the data folder first.
4. Start Zotivity. API keys are not in the backup: enter them again under Settings on another computer.
"""


class BackupError(RuntimeError):
    pass


_lock = threading.Lock()


# ---------------------------------------------------------------------------------------------- Hilfen
def research_db_file() -> Path:
    return paths.data_dir() / "research.db"


def size_text(n: float) -> str:
    """Grösse für Meldungen: „1.4 GB“, „350 MB“."""
    if n >= 1024 ** 3:
        return f"{n / 1024 ** 3:.1f} GB"
    return f"{max(1, round(n / 1024 ** 2))} MB"


def reserve(n: int) -> int:
    return max(int(n * 0.1), MIN_RESERVE)


def free_bytes(path: Path) -> int:
    return shutil.disk_usage(path).free


def same_drive(a: Path, b: Path) -> bool:
    try:
        return os.stat(a).st_dev == os.stat(b).st_dev
    except OSError:
        return False


def in_cloud_folder(folder: str | Path) -> bool:
    low = str(folder or "").lower()
    return any(h in low for h in CLOUD_HINTS)


def _sqlite_copy(src: Path, dest: Path) -> None:
    """Konsistente Kopie einer SQLite-Datenbank, auch wenn ein anderer Teil von Zotivity gerade schreibt."""
    source = sqlite3.connect(src, timeout=30)  # nur lesend benutzt; „mode=ro“ scheitert bei WAL ohne -shm
    target = sqlite3.connect(dest)
    try:
        source.backup(target)
    finally:
        target.close()
        source.close()


def _db_bytes(path: Path) -> int:
    """Grösse einer SQLite-Datenbank mit noch nicht übertragenem Protokoll (-wal)."""
    total = 0
    for p in (path, Path(str(path) + "-wal")):
        try:
            total += p.stat().st_size
        except OSError:
            pass
    return total


def _remove(path: str | Path) -> None:
    p = Path(path)
    if p.is_dir():
        shutil.rmtree(p, ignore_errors=True)
    else:
        try:
            p.unlink()
        except OSError:
            pass


def stored_keys() -> list[str]:
    """Anbieter, für die auf diesem Rechner ein Schlüssel gespeichert ist (nur die Namen, nie die Schlüssel)."""
    try:
        from zotivity.catalog import PROVIDERS
        from zotivity.keystore import get_store

        store = get_store()
        return sorted(pid for pid, p in PROVIDERS.items()
                      if (p.needs_key or pid == "openai_compatible") and store.source(pid) is not None)
    except Exception as e:  # noqa: BLE001 - die Sicherung darf daran nicht scheitern
        log.warning("Gespeicherte Schlüssel nicht ermittelt: %s", e)
        return []


def provider_label(pid: str) -> str:
    try:
        from zotivity.catalog import PROVIDERS

        return PROVIDERS[pid].label
    except Exception:  # noqa: BLE001
        return pid


# ---------------------------------------------------------------------------------------------- Inhalt
def _sources(engine) -> list[tuple[str, Path, str]]:
    """Was in die Sicherung gehört: (Name in der ZIP, Datei, Art: index | sqlite | file)."""
    data = paths.data_dir()
    index = Path(getattr(engine.store, "path", None) or paths.index_db_file())
    out: list[tuple[str, Path, str]] = [("index.sqlite3", index, "index")]
    for name in ("research.db", "usage.sqlite3"):
        p = data / name
        if p.is_file():
            out.append((name, p, "sqlite"))
    settings = Path(getattr(engine.settings_store, "path", None) or paths.settings_file())
    if settings.is_file():
        out.append(("settings.json", settings, "file"))
    styles = data / "csl-styles"
    if styles.is_dir():
        for f in sorted(styles.rglob("*")):
            if f.is_file():
                out.append(("csl-styles/" + f.relative_to(styles).as_posix(), f, "file"))
    models = data / "models"
    if models.is_dir():
        for f in sorted(models.glob("*.json")):
            out.append((f"models/{f.name}", f, "file"))
    return out


def expected_size(engine) -> dict:
    """Erwartete Grösse der nächsten Sicherung (ungepackt – der Index lässt sich kaum komprimieren) und der
    Zwischenkopien der Datenbanken, die zuerst im Datenordner entstehen."""
    total = temp = 0
    for _name, path, kind in _sources(engine):
        if kind == "file":
            total += path.stat().st_size
        else:
            n = _db_bytes(path)
            total += n
            temp += n
    return {"bytes": total, "temp": temp}


def _allowed(name: str) -> bool:
    """Nur bekannte Dateien aus einer Sicherung übernehmen – nie Pfade nach draussen („..“, Laufwerke)."""
    if name in DBS or name == "settings.json":
        return True
    if "\\" in name or ":" in name or name.startswith("/"):
        return False
    parts = name.split("/")
    if any(p in ("", ".", "..") for p in parts):
        return False
    if parts[0] == "csl-styles" and len(parts) >= 2:
        return True
    return len(parts) == 2 and parts[0] == "models" and parts[1].lower().endswith(".json")


# ---------------------------------------------------------------------------------------------- Ordner
def check_folder(folder: str | Path) -> Path:
    """Gewählten Ordner prüfen: vorhanden, beschreibbar und nicht im Datenordner von Zotivity."""
    if not str(folder or "").strip():
        raise BackupError("Kein Ordner für die Sicherung gewählt.")
    path = Path(str(folder).strip()).expanduser()
    if not path.is_dir():
        raise BackupError(f"Der Ordner für die Sicherung ist nicht erreichbar: {path}")
    data = paths.data_dir().resolve()
    target = path.resolve()
    if target == data or data in target.parents:
        raise BackupError("Der Ordner für die Sicherung darf nicht im Datenordner von Zotivity liegen.")
    return path


def list_backups(folder: str | Path) -> list[dict]:
    """Fertige Sicherungen im Ordner (ZIP-Dateien und frühere Sicherungsordner), neueste zuerst."""
    path = Path(str(folder or "").strip()).expanduser()
    if not str(folder or "").strip() or not path.is_dir():
        return []
    out = []
    for d in path.iterdir():
        m = NAME_RE.match(d.name)
        if not m:
            continue
        is_zip = bool(m.group(2))
        if (is_zip and not d.is_file()) or (not is_zip and not d.is_dir()):
            continue
        try:
            size = d.stat().st_size if is_zip else sum(f.stat().st_size for f in d.rglob("*") if f.is_file())
        except OSError:
            continue
        created = datetime.strptime(m.group(1), "%Y%m%d-%H%M%S").timestamp()
        out.append({"name": d.name, "path": str(d), "created_at": created, "bytes": size,
                    "kind": "zip" if is_zip else "folder", "stamp": m.group(1)})
    out.sort(key=lambda x: (x["stamp"], x["kind"] == "zip"), reverse=True)
    for x in out:
        del x["stamp"]
    return out


def safety_copies() -> list[dict]:
    """Sicherheitskopien vor einem Import (im Datenordner), neueste zuerst."""
    out = []
    for f in paths.data_dir().glob(SAFETY_PREFIX + "*.zip"):
        m = SAFETY_RE.match(f.name)
        if m and f.is_file():
            out.append({"name": f.name, "path": str(f), "bytes": f.stat().st_size,
                        "created_at": datetime.strptime(m.group(1), "%Y%m%d-%H%M%S").timestamp()})
    return sorted(out, key=lambda x: x["name"], reverse=True)


# ---------------------------------------------------------------------------------------------- Sichern
def write_zip(engine, dest: Path, job=None) -> dict:
    """Alle Daten in eine ZIP-Datei schreiben (ZIP64, Prüfsummen im Manifest). Die Datenbanken werden zuerst über die
    Sicherungsschnittstelle von SQLite in den Datenordner kopiert (konsistent, auch während Zotivity schreibt)."""
    tmpdir = paths.data_dir() / "sicherung-tmp"
    shutil.rmtree(tmpdir, ignore_errors=True)
    tmpdir.mkdir(parents=True)
    try:
        entries: list[tuple[str, Path]] = []
        for name, path, kind in _sources(engine):
            if job:
                job.check()
            if kind == "index":
                if job:
                    job.update(message="Index kopieren …")
                engine.store.backup(tmpdir / name)
                entries.append((name, tmpdir / name))
            elif kind == "sqlite":
                _sqlite_copy(path, tmpdir / name)
                entries.append((name, tmpdir / name))
            else:
                entries.append((name, path))
        total = sum(p.stat().st_size for _n, p in entries)
        mb = max(1, total // CHUNK)
        if job:
            job.update(total=int(mb), done=0, message="Packen …")
        done = 0
        files: dict[str, dict] = {}
        with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=1, allowZip64=True) as zf:
            for name, path in entries:
                h = hashlib.sha256()
                n = 0
                with open(path, "rb") as fin, zf.open(name, "w", force_zip64=True) as fout:
                    while chunk := fin.read(CHUNK):
                        if job:
                            job.check()
                        h.update(chunk)
                        fout.write(chunk)
                        n += len(chunk)
                        done += len(chunk)
                        if job:
                            job.update(done=int(min(mb, done // CHUNK)))
                files[name] = {"bytes": n, "sha256": h.hexdigest()}
            zf.writestr("WIEDERHERSTELLEN.txt", RESTORE_TEXT)
            manifest = {
                "app": "Zotivity", "format": 2, "version": __version__, "created_at": time.time(),
                "schema": engine.store.get_meta("schema_version"), "computer": platform.node(),
                "home": str(Path.home()), "cpus": os.cpu_count(), "bytes": total, "files": files,
                "keys": stored_keys(),
            }
            zf.writestr(MANIFEST, json.dumps(manifest, ensure_ascii=False, indent=1))
        return {"bytes": dest.stat().st_size, "data_bytes": total, "files": list(files)}
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def backup_space(engine, base: Path) -> dict:
    """Platz für die nächste Sicherung: im Zielordner (ZIP) und im Datenordner (Zwischenkopien der Datenbanken)."""
    exp = expected_size(engine)
    data = paths.data_dir()
    free_target = free_bytes(base)
    if same_drive(base, data):
        need_target, need_data, free_data = exp["bytes"] + exp["temp"] + reserve(exp["bytes"]), 0, free_target
    else:
        need_target = exp["bytes"] + reserve(exp["bytes"])
        need_data, free_data = exp["temp"] + reserve(exp["temp"]), free_bytes(data)
    return {"expected": exp["bytes"], "need": need_target, "free": free_target, "need_data": need_data,
            "free_data": free_data}


def _make_room(engine, base: Path) -> None:
    """Platz prüfen. Reicht er nur ohne die älteren Sicherungen, die nach dieser ohnehin wegfallen: diese zuerst löschen
    (die neueste bleibt immer). Reicht er auch dann nicht: abbrechen."""
    space = backup_space(engine, base)
    if space["need_data"] > space["free_data"]:
        raise BackupError(f"Zu wenig Speicherplatz im Datenordner: Braucht etwa {size_text(space['need_data'])}, "
                          f"frei sind {size_text(space['free_data'])}.")
    if space["need"] <= space["free"]:
        return
    candidates = list(reversed(list_backups(base)[KEEP - 1:]))  # älteste zuerst
    if space["free"] + sum(c["bytes"] for c in candidates) < space["need"]:
        raise BackupError(f"Zu wenig Speicherplatz für die Sicherung: Braucht etwa {size_text(space['need'])}, "
                          f"frei sind {size_text(space['free'])}.")
    for c in candidates:
        log.info("Ältere Sicherung zuerst gelöscht (Platz): %s", c["path"])
        _remove(c["path"])
        if free_bytes(base) >= space["need"]:
            return
    free = free_bytes(base)
    if free < space["need"]:
        raise BackupError(f"Zu wenig Speicherplatz für die Sicherung: Braucht etwa {size_text(space['need'])}, "
                          f"frei sind {size_text(free)}.")


def run_backup(engine, folder: str | Path | None = None, job=None) -> dict:
    """Eine Sicherung anlegen. Rückgabe: Name, Pfad, Grösse, Dateien; BackupError bei einem Problem."""
    from zotivity.jobs import JobCancelled

    cfg = engine.settings.backup
    base = check_folder(folder if folder is not None else cfg.folder)
    if not _lock.acquire(blocking=False):
        raise BackupError("Es läuft schon eine Sicherung.")
    try:
        name = PREFIX + datetime.now().strftime("%Y%m%d-%H%M%S") + ".zip"
        final = base / name
        if final.exists():
            raise BackupError("In dieser Sekunde gibt es schon eine Sicherung – bitte nochmals.")
        if job:
            job.update(phase="Sicherung", message="Speicherplatz prüfen …")
        _make_room(engine, base)
        tmp = base / (name + ".unfertig")
        try:
            result = write_zip(engine, tmp, job)
            os.replace(tmp, final)
        except (BackupError, JobCancelled):
            _remove(tmp)
            raise
        except Exception as e:  # noqa: BLE001 - als verständliche Meldung weitergeben
            _remove(tmp)
            raise BackupError(f"Sicherung fehlgeschlagen: {e}") from e
        # Erst jetzt ältere Sicherungen (ZIP und frühere Ordner) und liegengebliebene unfertige entfernen
        for old in list_backups(base)[KEEP:]:
            _remove(old["path"])
        for leftover in base.glob(PREFIX + "*.unfertig"):
            try:
                if time.time() - leftover.stat().st_mtime > 3600:
                    _remove(leftover)
            except OSError:
                pass
        # Sicherheitskopien vor einem Import: nach einer erfolgreichen Sicherung weg, sobald sie eine Woche alt sind
        for s in safety_copies():
            if time.time() - s["created_at"] > SAFETY_DAYS * 86400:
                _remove(s["path"])
        engine.store.set_meta(META_AT, str(time.time()))
        engine.store.set_meta(META_ERROR, "")
        engine.store.set_meta(META_BYTES, str(result["bytes"]))
        return {"name": name, "path": str(final), "bytes": result["bytes"], "files": result["files"]}
    finally:
        _lock.release()


def due(engine, now: float | None = None) -> bool:
    """Ist eine automatische Sicherung fällig? (Ordner gewählt, Rhythmus nicht 0, letzte lange genug her)"""
    cfg = engine.settings.backup
    if not cfg.folder.strip() or cfg.every_hours <= 0:
        return False
    if (paths.data_dir() / STAGE / STAGE_INFO).is_file():
        return False  # ein Import wartet auf den Neustart
    last = float(engine.store.get_meta(META_AT) or 0)
    return (now or time.time()) - last >= cfg.every_hours * 3600


def maybe_backup(engine, job=None) -> dict | None:
    """Automatische Sicherung, wenn fällig. Fehler (auch zu wenig Platz: dann übersprungen) werden gemerkt und in den
    Einstellungen und auf der Startseite gezeigt, nie geworfen."""
    if not due(engine):
        return None
    try:
        if job:
            job.update(phase="Sicherung", message="Sicherung in den gewählten Ordner …")
        result = run_backup(engine)
        if job:
            job.note(f"Gesichert in {result['path']}")
        return result
    except Exception as e:  # noqa: BLE001
        if type(e).__name__ == "JobCancelled":
            raise
        log.warning("Sicherung in den gewählten Ordner fehlgeschlagen: %s", e)
        engine.store.set_meta(META_ERROR, str(e))
        if job:
            job.note(f"Sicherung in den gewählten Ordner fehlgeschlagen: {e}")
        return None


def schedule_startup_backup(engine, delay: float = STARTUP_DELAY) -> threading.Timer | None:
    """Kurz nach dem Start sichern, wenn eine Sicherung fällig ist (z. B. nach einem Tag mit Recherche)."""
    if not due(engine):
        return None
    timer = threading.Timer(delay, maybe_backup, args=(engine,))
    timer.daemon = True
    timer.start()
    return timer


# ---------------------------------------------------------------------------------------------- Import: prüfen
class _Source:
    """Eine Sicherung zum Lesen: ZIP-Datei (ab 1.3.6) oder Sicherungsordner (bis 1.3.5)."""

    def __init__(self, path: str | Path):
        p = Path(str(path or "").strip().strip('"')).expanduser()
        if p.is_file() and p.name == MANIFEST:
            p = p.parent  # im Dateidialog das Manifest eines Sicherungsordners gewählt
        self.path = p
        self.zip: zipfile.ZipFile | None = None
        if p.is_file():
            try:
                self.zip = zipfile.ZipFile(p)
            except (zipfile.BadZipFile, OSError) as e:
                raise BackupError(f"Keine gültige ZIP-Datei: {p.name}") from e
            self.kind = "zip"
        elif p.is_dir():
            self.kind = "folder"
        else:
            raise BackupError(f"Sicherung nicht gefunden: {p}")

    def close(self) -> None:
        if self.zip:
            self.zip.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def names(self) -> list[str]:
        if self.zip:
            return [i.filename for i in self.zip.infolist() if not i.is_dir()]
        return [f.relative_to(self.path).as_posix() for f in self.path.rglob("*") if f.is_file()]

    def size(self, name: str) -> int:
        if self.zip:
            return self.zip.getinfo(name).file_size
        return (self.path / name).stat().st_size

    def open(self, name: str):
        if self.zip:
            return self.zip.open(name)
        return open(self.path / name, "rb")  # noqa: SIM115

    def manifest(self) -> dict:
        try:
            with self.open(MANIFEST) as f:
                m = json.loads(f.read().decode("utf-8"))
        except (KeyError, OSError, ValueError) as e:
            raise BackupError("Das ist keine Sicherung von Zotivity (zotivity-sicherung.json fehlt).") from e
        if not isinstance(m, dict) or m.get("app") != "Zotivity":
            raise BackupError("Das ist keine Sicherung von Zotivity (zotivity-sicherung.json fehlt).")
        return m


def inspect(engine, path: str | Path) -> dict:
    """Sicherung prüfen, bevor sie importiert wird: Herkunft, Version, Grösse, Platz im Datenordner."""
    from zotivity.updates import version_tuple

    with _Source(path) as src:
        m = src.manifest()
        version = str(m.get("version") or "")
        if version_tuple(version) > version_tuple(__version__):
            raise BackupError(f"Diese Sicherung stammt aus Zotivity {version} und ist neuer als diese Version "
                              f"({__version__}). Bitte zuerst Zotivity aktualisieren.")
        names = [n for n in src.names() if _allowed(n)]
        if "index.sqlite3" not in names:
            raise BackupError("In dieser Sicherung fehlt der Index (index.sqlite3).")
        size = sum(src.size(n) for n in names)
        kind, src_path = src.kind, src.path
    data = paths.data_dir()
    current = expected_size(engine)["bytes"]
    free = free_bytes(data)
    need_without = size + reserve(size)
    need = need_without + current
    have = set(stored_keys())
    keys = [k for k in (m.get("keys") or []) if isinstance(k, str)]
    return {
        "path": str(src_path), "kind": kind, "name": src_path.name, "version": version,
        "created_at": m.get("created_at"), "computer": m.get("computer") or "",
        "same_computer": (m.get("computer") or "") == platform.node(), "bytes": size, "files": sorted(names),
        "keys": keys, "missing_keys": [provider_label(k) for k in keys if k not in have],
        "current_bytes": current, "free": free, "need": need, "need_without_safety": need_without,
        "space_ok": free >= need, "space_ok_without_safety": free >= need_without,
    }


# ---------------------------------------------------------------------------------------------- Import: bereitstellen
def _moved_path(value: str, old_home: str, new_home: str) -> str | None:
    """Pfad auf diesem Rechner: unverändert, wenn vorhanden; sonst derselbe Pfad unter dem neuen Benutzerordner."""
    if not value:
        return value
    if Path(value).is_dir():
        return value
    if old_home:
        a, b = os.path.normpath(value), os.path.normpath(old_home)
        if os.path.normcase(a).startswith(os.path.normcase(b) + os.sep):
            candidate = Path(new_home) / a[len(b) + 1:]
            if candidate.is_dir():
                return str(candidate)
    return None


def adapt_settings(settings: dict, manifest: dict, current) -> list[str]:
    """Eingetragene Pfade und rechnerabhängige Werte auf diesen Rechner abstimmen. Rückgabe: Bericht (deutsch)."""
    report: list[str] = []
    old_home, new_home = str(manifest.get("home") or ""), str(Path.home())

    b = settings.setdefault("backup", {}) if isinstance(settings.get("backup", {}), dict) else {}
    b.pop("keep", None)  # bis 1.3.5 einstellbar, jetzt fest zwei
    folder = str(b.get("folder") or "")
    if folder:
        fixed = _moved_path(folder, old_home, new_home)
        if fixed and fixed != folder:
            b["folder"] = fixed
            report.append(f"Sicherungsordner angepasst: {fixed}")
        elif not fixed:
            mine = str(getattr(current.backup, "folder", "") or "")
            if mine and Path(mine).is_dir():
                b["folder"] = mine
                report.append(f"Sicherungsordner nicht vorhanden ({folder}) – der bisherige Ordner dieses Rechners "
                              f"bleibt: {mine}")
            else:
                b["folder"] = ""
                report.append(f"Sicherungsordner nicht vorhanden ({folder}) – automatische Sicherung aus, bitte "
                              "neu wählen.")

    f = settings.get("fulltext")
    if isinstance(f, dict) and f.get("downloads"):
        old = str(f["downloads"])
        fixed = _moved_path(old, old_home, new_home)
        if fixed and fixed != old:
            f["downloads"] = fixed
            report.append(f"Download-Ordner für «Selbst holen» angepasst: {fixed}")
        elif not fixed:
            f["downloads"] = ""
            report.append(f"Download-Ordner für «Selbst holen» nicht vorhanden ({old}) – jetzt der Download-Ordner "
                          "von Windows.")

    e = settings.get("embedding")
    cpus = os.cpu_count() or 0
    if isinstance(e, dict) and e.get("num_thread"):
        n = int(e["num_thread"])
        before = int(manifest.get("cpus") or 0)
        if (before and cpus < before) or n > cpus:  # weniger Kerne als der gesicherte Rechner
            e["num_thread"] = None
            report.append(f"CPU-Threads auf «automatisch» gestellt (gesichert: {n}, dieser Rechner hat {cpus} Kerne).")
    return report


def pending_import() -> dict | None:
    """Ein bereitgestellter Import, der auf den Neustart wartet."""
    info = paths.data_dir() / STAGE / STAGE_INFO
    try:
        return json.loads(info.read_text(encoding="utf-8")) if info.is_file() else None
    except (OSError, ValueError):
        return None


def discard_pending() -> bool:
    data = paths.data_dir()
    found = (data / STAGE).exists()
    shutil.rmtree(data / STAGE, ignore_errors=True)
    shutil.rmtree(data / (STAGE + ".unfertig"), ignore_errors=True)
    return found


def stage_import(engine, path: str | Path, job=None, safety: bool = True) -> dict:
    """Sicherung prüfen und für den Neustart bereitstellen; vorher eine Sicherheitskopie der jetzigen Daten.
    Ersetzt wird noch nichts – das geschieht beim nächsten Start (apply_pending_import)."""
    from zotivity.jobs import JobCancelled

    info = inspect(engine, path)
    need = info["need"] if safety else info["need_without_safety"]
    if info["free"] < need:
        raise BackupError(f"Zu wenig Speicherplatz für den Import: Braucht etwa {size_text(need)}, "
                          f"frei sind {size_text(info['free'])}.")
    if not _lock.acquire(blocking=False):
        raise BackupError("Es läuft schon eine Sicherung.")
    data = paths.data_dir()
    stage_tmp = data / (STAGE + ".unfertig")
    safety_path: Path | None = None
    try:
        discard_pending()
        if safety:
            if job:
                job.update(phase="Sicherheitskopie", message="Jetzige Daten sichern …")
            safety_path = data / (SAFETY_PREFIX + datetime.now().strftime("%Y%m%d-%H%M%S") + ".zip")
            tmp = Path(str(safety_path) + ".unfertig")
            try:
                write_zip(engine, tmp, job)
                os.replace(tmp, safety_path)
            except BaseException:
                _remove(tmp)
                raise
            for s in safety_copies():  # nur die neueste Sicherheitskopie bleibt
                if s["path"] != str(safety_path):
                    _remove(s["path"])
        if job:
            job.update(phase="Entpacken", message="Sicherung prüfen und entpacken …", done=0,
                       total=int(max(1, info["bytes"] // CHUNK)))
        stage_tmp.mkdir(parents=True)
        done = 0
        with _Source(info["path"]) as src:
            manifest = src.manifest()
            sums = manifest.get("files") if isinstance(manifest.get("files"), dict) else {}
            for name in info["files"]:
                target = stage_tmp / name
                target.parent.mkdir(parents=True, exist_ok=True)
                h = hashlib.sha256()
                with src.open(name) as fin, open(target, "wb") as fout:
                    while chunk := fin.read(CHUNK):
                        if job:
                            job.check()
                        h.update(chunk)
                        fout.write(chunk)
                        done += len(chunk)
                        if job:
                            job.update(done=int(done // CHUNK))
                want = (sums.get(name) or {}).get("sha256") if isinstance(sums.get(name), dict) else None
                if want and want != h.hexdigest():
                    raise BackupError(f"Die Datei {name} in der Sicherung ist beschädigt (Prüfsumme stimmt nicht).")
        if job:
            job.update(message="Datenbanken prüfen …")
        for name in DBS:
            p = stage_tmp / name
            if not p.is_file():
                continue
            con = sqlite3.connect(p)
            try:
                ok = con.execute("PRAGMA quick_check").fetchone()[0]
            except sqlite3.DatabaseError as e:
                ok = str(e)
            finally:
                con.close()
            if ok != "ok":
                raise BackupError(f"Die Datenbank {name} in der Sicherung ist beschädigt ({ok}).")
        report: list[str] = []
        settings_file = stage_tmp / "settings.json"
        if settings_file.is_file():
            try:
                settings = json.loads(settings_file.read_text(encoding="utf-8"))
            except ValueError as e:
                raise BackupError("Die Einstellungen in der Sicherung sind nicht lesbar.") from e
            report = adapt_settings(settings, manifest, engine.settings)
            settings_file.write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")
        staged = {
            "source": info["path"], "name": info["name"], "version": info["version"],
            "created_at": info["created_at"], "computer": info["computer"], "files": info["files"],
            "report": report, "missing_keys": info["missing_keys"],
            "safety_copy": str(safety_path) if safety_path else None, "staged_at": time.time(),
        }
        (stage_tmp / STAGE_INFO).write_text(json.dumps(staged, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(stage_tmp, data / STAGE)
        return staged
    except (BackupError, JobCancelled):
        shutil.rmtree(stage_tmp, ignore_errors=True)
        raise
    except Exception as e:  # noqa: BLE001
        shutil.rmtree(stage_tmp, ignore_errors=True)
        raise BackupError(f"Import fehlgeschlagen: {e}") from e
    finally:
        _lock.release()


# ---------------------------------------------------------------------------------------------- Import: beim Start
def _swap(stage: Path) -> None:
    """Bisherige Dateien beiseite, bereitgestellte an ihren Platz; bei einem Fehler alles zurück."""
    data = paths.data_dir()
    parked_dir = data / PARKED
    shutil.rmtree(parked_dir, ignore_errors=True)
    parked_dir.mkdir()
    settings_live = paths.settings_file()
    models_live = data / "models"

    def live_of(name: str) -> Path:
        if name == "settings.json":
            return settings_live
        return data / name  # Datenbanken, csl-styles/…, models/….json

    out: list[tuple[Path, Path]] = []
    for db in DBS:
        for suffix in ("", "-wal", "-shm", "-journal"):
            p = data / (db + suffix)
            if p.exists():
                out.append((p, parked_dir / p.name))
    if settings_live.exists():
        out.append((settings_live, parked_dir / "settings.json"))
    if (data / "csl-styles").exists():
        out.append((data / "csl-styles", parked_dir / "csl-styles"))
    if models_live.is_dir():
        for f in models_live.glob("*.json"):
            out.append((f, parked_dir / "models" / f.name))
    incoming = [(stage / n, live_of(n)) for n in (json.loads((stage / STAGE_INFO).read_text(encoding="utf-8"))
                                                  .get("files") or [])
                if _allowed(n) and (stage / n).is_file() and not n.startswith("csl-styles/")]
    if (stage / "csl-styles").is_dir():
        incoming.append((stage / "csl-styles", data / "csl-styles"))

    moved_out: list[tuple[Path, Path]] = []
    moved_in: list[tuple[Path, Path]] = []
    try:
        for live, parked in out:
            parked.parent.mkdir(parents=True, exist_ok=True)
            os.replace(live, parked)
            moved_out.append((live, parked))
        for staged, live in incoming:
            live.parent.mkdir(parents=True, exist_ok=True)
            os.replace(staged, live)
            moved_in.append((staged, live))
    except BaseException:
        for staged, live in reversed(moved_in):
            try:
                os.replace(live, staged)
            except OSError:
                log.exception("Import: %s nicht zurückgelegt", live)
        for live, parked in reversed(moved_out):
            try:
                os.replace(parked, live)
            except OSError:
                log.exception("Import: %s nicht zurückgeholt", live)
        raise
    shutil.rmtree(parked_dir, ignore_errors=True)


def apply_pending_import(wait: float = 30.0) -> dict | None:
    """Beim Start, bevor eine Datenbank geöffnet ist: einen bereitgestellten Import übernehmen. Sind Dateien noch
    gesperrt (das alte Programm beendet sich gerade), bis zu ``wait`` Sekunden erneut versuchen. Rückgabe: Bericht."""
    data = paths.data_dir()
    shutil.rmtree(data / (STAGE + ".unfertig"), ignore_errors=True)  # abgebrochene Bereitstellung
    shutil.rmtree(data / "sicherung-tmp", ignore_errors=True)
    stage = data / STAGE
    info = pending_import()
    if info is None:
        if stage.exists():
            shutil.rmtree(stage, ignore_errors=True)
        return None
    deadline = time.time() + wait
    while True:
        try:
            _swap(stage)
            break
        except PermissionError as e:
            if time.time() >= deadline:
                raise BackupError(f"Import nicht übernommen – Dateien sind noch gesperrt: {e}") from e
            time.sleep(1)
    shutil.rmtree(stage, ignore_errors=True)
    report = {**info, "applied_at": time.time()}
    (data / REPORT).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    log.info("Sicherung importiert: %s (Zotivity %s, %s)", info.get("name"), info.get("version"), info.get("computer"))
    return report


def import_report() -> dict | None:
    f = paths.data_dir() / REPORT
    try:
        return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None
    except (OSError, ValueError):
        return None


def dismiss_report() -> None:
    try:
        (paths.data_dir() / REPORT).unlink()
    except OSError:
        pass


# ---------------------------------------------------------------------------------------------- Anzeige
def status(engine) -> dict:
    cfg = engine.settings.backup
    last = float(engine.store.get_meta(META_AT) or 0) or None
    out = {"folder": cfg.folder, "keep": KEEP, "every_hours": cfg.every_hours, "last_at": last,
           "last_bytes": int(engine.store.get_meta(META_BYTES) or 0) or None,
           "error": engine.store.get_meta(META_ERROR) or "", "backups": list_backups(cfg.folder),
           "data_dir": str(paths.data_dir()), "cloud": in_cloud_folder(cfg.folder),
           "safety_copies": safety_copies(), "pending_import": pending_import(), "import_report": import_report(),
           "expected": expected_size(engine)["bytes"], "free": None, "space_ok": None}
    if cfg.folder.strip() and Path(cfg.folder).expanduser().is_dir():
        try:
            space = backup_space(engine, Path(cfg.folder).expanduser())
            # Platz, den die nächste Sicherung frei macht (ältere, die danach wegfallen), zählt mit
            freeable = sum(b["bytes"] for b in out["backups"][KEEP - 1:])
            out.update(free=space["free"], need=space["need"],
                       space_ok=space["free"] + freeable >= space["need"] and space["free_data"] >= space["need_data"])
        except OSError:
            pass
    return out

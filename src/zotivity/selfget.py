"""Volltexte selbst holen (Liste «Selbst holen» der Volltextsuche).

Manche Quellen verlangen eine Bot-Prüfung (Cloudflare, Anubis), einen Login oder liefern sehr grosse Dateien. Zotivity
löst und umgeht solche Prüfungen nie. Stattdessen:

1. **Im Browser öffnen:** Die Seite öffnet sich im normalen Browser der Person (dort laufen Prüfung, Hochschul-Login
   und VPN wie gewohnt).
2. **Download-Ordner beobachten:** Kommt dort eine neue PDF (auch als ZIP), liest Zotivity die ersten Seiten, sucht
   Titel bzw. DOI der offenen Einträge und hängt die Datei an den passenden Eintrag. Passt sie zu mehreren, fragt die
   Oberfläche nach; passt sie zu keinem, bleibt sie unbeachtet. Dateien im Ordner werden nie gelöscht oder verschoben.

Beides nur mit Bewilligung der Person: Einstellung ``fulltext.browser`` (aus als Standard). Die Beobachtung endet,
wenn alle Einträge versorgt sind, nach einer Stunde oder wenn die Person sie anhält.
"""

from __future__ import annotations

import logging
import os
import threading
import time
from collections.abc import Callable
from pathlib import Path

log = logging.getLogger(__name__)

INTERVAL = 4.0  # Sekunden zwischen zwei Blicken in den Ordner
MAX_SECONDS = 3600
MAX_FILE = 200 * 1024 * 1024


def default_downloads() -> Path:
    """Download-Ordner von Windows (bzw. ~/Downloads)."""
    if os.name == "nt":
        try:
            import winreg

            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                r"Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders") as k:
                return Path(winreg.QueryValueEx(k, "{374DE290-123F-4565-9164-39C4925E467B}")[0])
        except OSError:
            pass
    return Path.home() / "Downloads"


class Watcher:
    """Beobachtet einen Ordner auf neue PDFs/ZIPs für ``targets`` ({ref, title, doi, label}).

    ``match(data, title, doi)`` → (PDF, Grund): die passende PDF aus einer Datei (siehe ``Finder.pdf_in``).
    ``attach(target, filename, pdf)`` hängt sie an und vermerkt den Fund (Aufrufer: Recherche oder Index)."""

    def __init__(self, folder: Path, targets: list[dict], match: Callable, attach: Callable, *,
                 interval: float = INTERVAL, max_seconds: float = MAX_SECONDS, clock: Callable[[], float] = time.time):
        self.folder = Path(folder)
        self.open = list(targets)
        self.match = match
        self.attach = attach
        self.interval = interval
        self.clock = clock
        self.started = clock()
        self.until = self.started + max_seconds
        self.seen: set[str] = set()
        self.attached: list[dict] = []   # {ref, label, file}
        self.unclear: list[dict] = []    # {file, refs: [...]} – passt zu mehreren
        self.errors: list[str] = []
        self.stopped = False
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None

    # -- Ablauf ------------------------------------------------------------------------------------------
    def start(self) -> None:
        self._thread = threading.Thread(target=self._run, name="zotivity-selfget", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self.stopped = True

    @property
    def running(self) -> bool:
        return not self.stopped and bool(self.open) and self.clock() < self.until

    def _run(self) -> None:
        while self.running:
            try:
                self.scan()
            except Exception as e:  # noqa: BLE001 - die Beobachtung soll am Ordner nicht scheitern
                self._error(str(e))
            time.sleep(self.interval)
        self.stopped = True

    def scan(self) -> None:
        """Einmal in den Ordner schauen: neue Dateien seit dem Start (nicht halb geladene .crdownload/.part)."""
        if not self.folder.is_dir():
            return
        for f in sorted(self.folder.iterdir(), key=lambda p: p.stat().st_mtime if p.exists() else 0):
            name = f.name.lower()
            if not (name.endswith(".pdf") or name.endswith(".zip")) or str(f) in self.seen:
                continue
            try:
                st = f.stat()
            except OSError:
                continue
            if st.st_mtime < self.started - 5 or st.st_size > MAX_FILE:
                continue
            if self.clock() - st.st_mtime < 1.5:  # wird womöglich noch geschrieben
                continue
            self.seen.add(str(f))
            try:
                self.consider(f)
            except Exception as e:  # noqa: BLE001 - z. B. Schreibfreigabe fehlt: beim nächsten Blick nochmals versuchen
                self.seen.discard(str(f))
                self._error(f"{f.name}: {e}")

    def _error(self, msg: str) -> None:
        if not self.errors or self.errors[-1] != msg:  # dieselbe Meldung alle paar Sekunden nur einmal
            log.warning("Download-Ordner: %s", msg)
            self.errors.append(msg)

    def consider(self, f: Path) -> None:
        data = f.read_bytes()
        fits = []
        with self._lock:
            targets = list(self.open)
        for t in targets:
            pdf, _why = self.match(data, t.get("title") or "", t.get("doi") or None)
            if pdf:
                fits.append((t, pdf))
        if len(fits) == 1:
            self._attach(fits[0][0], f, fits[0][1])
        elif len(fits) > 1:
            self.unclear.append({"file": str(f), "name": f.name, "refs": [t["ref"] for t, _ in fits],
                                 "labels": [t.get("label") or t.get("title") or "" for t, _ in fits]})

    def _attach(self, target: dict, f: Path, pdf: bytes) -> None:
        self.attach(target, f.name if f.name.lower().endswith(".pdf") else f.stem + ".pdf", pdf)
        with self._lock:
            self.open = [t for t in self.open if t["ref"] != target["ref"]]
        self.attached.append({"ref": target["ref"], "label": target.get("label") or target.get("title") or "",
                              "file": f.name})

    def assign(self, file: str, ref) -> bool:
        """Unklaren Fund von Hand zuordnen (die Person hat gewählt)."""
        entry = next((u for u in self.unclear if u["file"] == file), None)
        target = next((t for t in self.open if t["ref"] == ref), None)
        if not entry or not target:
            return False
        pdf, _ = self.match(Path(file).read_bytes(), target.get("title") or "", target.get("doi") or None)
        if not pdf:
            return False
        self._attach(target, Path(file), pdf)
        self.unclear.remove(entry)
        return True

    def status(self) -> dict:
        return {"running": self.running, "folder": str(self.folder), "open": len(self.open),
                "attached": self.attached, "unclear": self.unclear, "errors": self.errors[-3:],
                "until": self.until}

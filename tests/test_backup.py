"""Sicherung aller Daten als ZIP (Einstellungen → Programm & Daten): Inhalt, zwei bleiben, Platz, Import mit
Sicherheitskopie, Tausch beim Start, Pfade auf einem neuen Rechner, Schnittstelle. Alle Daten erfunden."""

from __future__ import annotations

import json
import os
import sqlite3
import time
import zipfile
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from zotivity import __version__, backup, keystore, paths, usage_log
from zotivity.engine import Engine
from zotivity.index.indexer import Indexer
from zotivity.index.store import Store
from zotivity.jobs import Job, JobCancelled
from zotivity.server.app import create_app
from zotivity.settings import SettingsStore

H = {"X-Zotivity": "1"}
GB = 1024 ** 3


class Clock:
    """Fester Takt für die Namen der Sicherungen (sonst kollidieren Sicherungen in derselben Sekunde)."""

    def __init__(self):
        self.t = datetime(2026, 11, 26, 9, 0, 0)

    def now(self):
        self.t += timedelta(seconds=1)
        return self.t

    @staticmethod
    def strptime(*a):
        return datetime.strptime(*a)


@pytest.fixture
def target(tmp_path_factory):
    return tmp_path_factory.mktemp("switchdrive")


@pytest.fixture
def data(engine, monkeypatch):
    """Datenordner mit Recherche, Kostenverlauf, eigenem Zitierstil und eigenen Modellangaben (erfunden)."""
    d = paths.data_dir()
    # Einstellungen liegen im Test neben dem Index (conftest); der Import ersetzt dieselbe Datei
    monkeypatch.setattr(paths, "settings_file", lambda: Path(engine.settings_store.path))
    con = sqlite3.connect(d / "research.db")
    con.execute("CREATE TABLE projects(id INTEGER PRIMARY KEY, title TEXT)")
    con.execute("INSERT INTO projects(title) VALUES('Onlineaggression (erfunden)')")
    con.commit()
    con.close()
    con = sqlite3.connect(d / "usage.sqlite3")
    con.executescript(usage_log._SCHEMA)
    con.execute("INSERT INTO calls(ts, provider, model, input_tokens) VALUES(1, 'demo', 'demo-modell', 1200)")
    con.commit()
    con.close()
    (d / "csl-styles").mkdir(exist_ok=True)
    (d / "csl-styles" / "mein-stil.csl").write_text("<style/>", encoding="utf-8")
    (paths.models_dir() / "user_models.json").write_text('{"models": []}', encoding="utf-8")
    (paths.models_dir() / "modell.gguf").write_bytes(b"x" * 1000)  # Modelldateien gehören nicht in die Sicherung
    engine.store.create_corpus("Demo", ["users/0:*"])
    keystore.get_store().set("anthropic", "sk-ant-erfunden")
    return engine


def zip_names(path) -> list[str]:
    with zipfile.ZipFile(path) as zf:
        return sorted(zf.namelist())


def reopen(engine) -> Engine:
    """Wie ein Neustart: Datenbank schliessen, bereitgestellten Import übernehmen, neu öffnen."""
    path = Path(engine.settings_store.path)
    engine.store.close()
    report = backup.apply_pending_import(wait=0)
    eng = Engine(SettingsStore(path), Store(paths.data_dir() / "index.sqlite3"))
    eng.import_report = report
    return eng


# ---------------------------------------------------------------------------------------------- Sichern
def test_backup_is_one_zip_with_everything_that_zotero_cannot_restore(data, target):
    r = backup.run_backup(data, target)
    final = target / r["name"]
    assert final.is_file() and backup.NAME_RE.match(final.name) and final.suffix == ".zip"
    assert not list(target.glob("*.unfertig")) and not (paths.data_dir() / "sicherung-tmp").exists()
    assert zip_names(final) == ["WIEDERHERSTELLEN.txt", "csl-styles/mein-stil.csl", "index.sqlite3",
                                "models/user_models.json", "research.db", "settings.json", "usage.sqlite3",
                                "zotivity-sicherung.json"]
    with zipfile.ZipFile(final) as zf:
        manifest = json.loads(zf.read(backup.MANIFEST))
        index = zf.read("index.sqlite3")
    assert manifest["app"] == "Zotivity" and manifest["version"] == __version__ and manifest["format"] == 2
    assert manifest["keys"] == ["anthropic"] and "sk-ant" not in json.dumps(manifest)  # nur Namen, nie Schlüssel
    assert manifest["files"]["index.sqlite3"]["bytes"] == len(index) and len(manifest["files"]["research.db"]["sha256"]) == 64
    assert manifest["home"] and manifest["computer"] is not None and manifest["cpus"]
    assert data.store.get_meta(backup.META_BYTES) == str(r["bytes"])


def test_only_two_stay_old_folders_count_and_nothing_else_is_touched(data, target, monkeypatch):
    monkeypatch.setattr(backup, "datetime", Clock())
    (target / "Zotivity-Sicherung-20261101-080000").mkdir()  # Sicherungsordner bis 1.3.5: zählt mit
    (target / "Zotivity-Sicherung-20261101-080000" / backup.MANIFEST).write_text("{}", encoding="utf-8")
    (target / "Meine Dateien").mkdir()
    (target / "Zotivity-Sicherung-alt-von-Hand").mkdir()  # passt nicht zum Muster: bleibt
    (target / "notiz.txt").write_text("bleibt", encoding="utf-8")
    first = backup.run_backup(data, target)["name"]
    assert [b["kind"] for b in backup.list_backups(target)] == ["zip", "folder"]
    names = [backup.run_backup(data, target)["name"] for _ in range(3)]
    left = [b["name"] for b in backup.list_backups(target)]
    assert left == [names[2], names[1]] and first not in left
    assert not (target / "Zotivity-Sicherung-20261101-080000").exists()
    assert (target / "Meine Dateien").is_dir() and (target / "Zotivity-Sicherung-alt-von-Hand").is_dir()
    assert (target / "notiz.txt").read_text(encoding="utf-8") == "bleibt"


def test_folder_must_exist_and_lie_outside_the_data_folder(data, target):
    with pytest.raises(backup.BackupError, match="nicht erreichbar"):
        backup.check_folder(target / "fehlt")
    with pytest.raises(backup.BackupError, match="Datenordner"):
        backup.check_folder(paths.data_dir() / "csl-styles")
    with pytest.raises(backup.BackupError, match="Kein Ordner"):
        backup.check_folder("  ")
    assert backup.check_folder(str(target)) == target


def test_too_little_space_deletes_the_oldest_first_or_stops(data, target, monkeypatch):
    monkeypatch.setattr(backup, "datetime", Clock())
    a = backup.run_backup(data, target)["name"]
    b = backup.run_backup(data, target)["name"]
    need = backup.backup_space(data, target)["need"]
    # Platz reicht nur ohne die ältere Sicherung: diese zuerst löschen, die neuere bleibt
    freed = {"n": 0}
    monkeypatch.setattr(backup, "free_bytes", lambda p: need - 1 + freed["n"])
    real_remove = backup._remove

    def remove(p):
        freed["n"] += 10 ** 6
        real_remove(p)

    monkeypatch.setattr(backup, "_remove", remove)
    c = backup.run_backup(data, target)["name"]
    assert [x["name"] for x in backup.list_backups(target)] == [c, b] and a not in str(list(target.iterdir()))
    # Reicht er auch dann nicht: abbrechen, nichts gelöscht
    monkeypatch.setattr(backup, "free_bytes", lambda p: 10)
    with pytest.raises(backup.BackupError, match="Braucht etwa .* frei sind"):
        backup.run_backup(data, target)
    assert [x["name"] for x in backup.list_backups(target)] == [c, b]
    # die automatische Sicherung überspringt und meldet (Karte und Startseite)
    data.settings_store.update({"backup": {"folder": str(target), "every_hours": 24}})
    data.store.set_meta(backup.META_AT, "0")
    assert backup.maybe_backup(data) is None
    assert "Speicherplatz" in backup.status(data)["error"]
    client = TestClient(create_app(data))
    assert "Speicherplatz" in client.get("/api/status").json()["backup_error"]


def test_automatic_backup_when_due_and_errors_are_kept(data, target):
    assert not backup.due(data)  # kein Ordner gewählt
    data.settings_store.update({"backup": {"folder": str(target), "every_hours": 24}})
    assert backup.due(data)
    assert backup.maybe_backup(data)["name"]
    assert not backup.due(data)  # gerade gesichert
    assert backup.due(data, now=time.time() + 25 * 3600)
    data.settings_store.update({"backup": {"every_hours": 0}})
    assert not backup.due(data, now=time.time() + 999 * 3600)  # nur von Hand

    # Ordner weg (z. B. USB-Stick abgezogen): kein Abbruch, die Meldung bleibt für die Einstellungen
    data.settings_store.update({"backup": {"folder": str(target / "fehlt"), "every_hours": 24}})
    data.store.set_meta(backup.META_AT, "0")
    assert backup.maybe_backup(data) is None
    assert "nicht erreichbar" in backup.status(data)["error"]


def test_index_run_backs_up_into_the_folder(data, target):
    data.settings_store.update({"backup": {"folder": str(target)}})
    Indexer(data).run(Job("index", "t"), sync=False)
    assert len(backup.list_backups(target)) == 1


def test_cancelled_backup_leaves_nothing(data, target):
    job = Job("backup", "t")
    job.cancel()
    with pytest.raises(JobCancelled):
        backup.run_backup(data, target, job=job)
    assert list(target.iterdir()) == [] and not (paths.data_dir() / "sicherung-tmp").exists()


# ---------------------------------------------------------------------------------------------- Import
def test_round_trip_into_an_empty_instance_with_safety_copy(data, target, tmp_path_factory, monkeypatch):
    zip_path = target / backup.run_backup(data, target)["name"]
    # Danach geändert: ein zweiter Korpus, andere Einstellungen, eigener Stil weg, neue Recherche-Datenbank
    data.store.create_corpus("Nach der Sicherung", ["users/0:*"])
    data.settings_store.update({"appearance": "dark"})
    (paths.data_dir() / "csl-styles" / "mein-stil.csl").unlink()
    (paths.models_dir() / "user_models.json").write_text('{"models": [{"id": "neu"}]}', encoding="utf-8")

    info = backup.inspect(data, zip_path)
    assert info["version"] == __version__ and info["space_ok"] and "index.sqlite3" in info["files"]
    assert info["missing_keys"] == []  # Schlüssel für Anthropic ist auf diesem Rechner gespeichert
    staged = backup.stage_import(data, zip_path, Job("backup", "t"))
    assert backup.pending_import()["name"] == zip_path.name and staged["safety_copy"]
    assert Path(staged["safety_copy"]).is_file() and len(backup.safety_copies()) == 1
    assert not backup.due(data)  # während ein Import wartet, keine automatische Sicherung

    eng = reopen(data)
    try:
        assert [c["name"] for c in eng.store.corpora()] == ["Demo"]
        assert eng.settings.appearance == "system"
        assert (paths.data_dir() / "csl-styles" / "mein-stil.csl").is_file()
        assert (paths.models_dir() / "user_models.json").read_text(encoding="utf-8") == '{"models": []}'
        assert (paths.models_dir() / "modell.gguf").is_file()  # Modelldateien bleiben, wo sie sind
        assert eng.import_report["name"] == zip_path.name and backup.import_report()["applied_at"]
        assert backup.pending_import() is None and not (paths.data_dir() / backup.PARKED).exists()
        # Sicherheitskopie zurückspielen: der Stand vor dem Import ist wieder da
        backup.stage_import(eng, staged["safety_copy"], safety=False)
    finally:
        eng.store.close()
    eng = reopen(eng)
    try:
        assert sorted(c["name"] for c in eng.store.corpora()) == ["Demo", "Nach der Sicherung"]
        assert eng.settings.appearance == "dark"
    finally:
        eng.store.close()


def test_old_backup_folder_can_be_imported(data, target):
    old = target / "Zotivity-Sicherung-20261101-080000"
    old.mkdir()
    data.store.backup(old / "index.sqlite3")
    (old / "settings.json").write_text(json.dumps({"appearance": "light"}), encoding="utf-8")
    (old / backup.MANIFEST).write_text(json.dumps({"app": "Zotivity", "version": "1.3.5", "created_at": 1.0,
                                                   "files": ["index.sqlite3", "settings.json"], "bytes": 1}),
                                       encoding="utf-8")
    # im Dateidialog lässt sich das Manifest des Ordners wählen
    info = backup.inspect(data, old / backup.MANIFEST)
    assert info["kind"] == "folder" and info["files"] == ["index.sqlite3", "settings.json"]
    backup.stage_import(data, old / backup.MANIFEST, safety=False)
    eng = reopen(data)
    try:
        assert eng.settings.appearance == "light" and [c["name"] for c in eng.store.corpora()] == ["Demo"]
        assert not (paths.data_dir() / "research.db").exists()  # „alle bisherigen Daten werden ersetzt“
    finally:
        eng.store.close()


def test_newer_backup_and_foreign_files_are_rejected(data, target, tmp_path):
    zip_path = target / backup.run_backup(data, target)["name"]
    newer = tmp_path / "neuer.zip"
    with zipfile.ZipFile(zip_path) as src, zipfile.ZipFile(newer, "w") as dst:
        for name in src.namelist():
            raw = src.read(name)
            if name == backup.MANIFEST:
                raw = json.dumps({**json.loads(raw), "version": "9.0.0"}).encode()
            dst.writestr(name, raw)
    with pytest.raises(backup.BackupError, match="zuerst Zotivity aktualisieren"):
        backup.inspect(data, newer)
    other = tmp_path / "fremd.zip"
    with zipfile.ZipFile(other, "w") as zf:
        zf.writestr("hallo.txt", "kein Zotivity")
    with pytest.raises(backup.BackupError, match="keine Sicherung von Zotivity"):
        backup.inspect(data, other)
    with pytest.raises(backup.BackupError, match="nicht gefunden"):
        backup.inspect(data, tmp_path / "fehlt.zip")
    # Pfade nach draussen in einer ZIP werden nie entpackt
    evil = tmp_path / "boese.zip"
    with zipfile.ZipFile(zip_path) as src, zipfile.ZipFile(evil, "w") as dst:
        for name in src.namelist():
            raw = src.read(name)
            if name == backup.MANIFEST:
                m = json.loads(raw)
                m["files"].pop("settings.json")
                raw = json.dumps(m).encode()
            dst.writestr(name, raw)
        dst.writestr("../draussen.txt", "nein")
        dst.writestr("models/../../draussen2.json", "nein")
    info = backup.inspect(data, evil)
    assert not any(".." in n for n in info["files"])
    backup.stage_import(data, evil, safety=False)
    assert not (paths.data_dir().parent / "draussen.txt").exists()
    assert not list((paths.data_dir() / backup.STAGE).rglob("draussen*"))


def test_damaged_file_and_cancelled_import_change_nothing(data, target, tmp_path):
    zip_path = target / backup.run_backup(data, target)["name"]
    broken = tmp_path / "kaputt.zip"
    with zipfile.ZipFile(zip_path) as src, zipfile.ZipFile(broken, "w") as dst:
        for name in src.namelist():
            raw = src.read(name)
            dst.writestr(name, raw.replace(b"Onlineaggression", b"Onlineaggressiom") if name == "research.db" else raw)
    with pytest.raises(backup.BackupError, match="research.db .* beschädigt"):
        backup.stage_import(data, broken, safety=False)
    assert backup.pending_import() is None and not (paths.data_dir() / (backup.STAGE + ".unfertig")).exists()

    job = Job("backup", "t")
    job.cancel()
    with pytest.raises(JobCancelled):
        backup.stage_import(data, zip_path, job, safety=False)
    assert backup.pending_import() is None and not (paths.data_dir() / (backup.STAGE + ".unfertig")).exists()
    assert [c["name"] for c in data.store.corpora()] == ["Demo"]


def test_failed_swap_puts_everything_back(data, target, monkeypatch):
    zip_path = target / backup.run_backup(data, target)["name"]
    data.store.create_corpus("Bleibt", ["users/0:*"])
    backup.stage_import(data, zip_path, safety=False)
    data.store.close()
    real = os.replace
    calls = {"n": 0}

    def flaky(a, b):
        if str(a).startswith(str(paths.data_dir() / backup.STAGE)):
            calls["n"] += 1
            if calls["n"] == 3:  # mitten im Einsetzen
                raise OSError("Datenträger voll (erfunden)")
        return real(a, b)

    monkeypatch.setattr(backup.os, "replace", flaky)
    with pytest.raises(OSError, match="erfunden"):
        backup.apply_pending_import(wait=0)
    monkeypatch.setattr(backup.os, "replace", real)
    store = Store(paths.data_dir() / "index.sqlite3")
    try:
        assert sorted(c["name"] for c in store.corpora()) == ["Bleibt", "Demo"]  # die bisherigen Daten
        assert (paths.data_dir() / "research.db").is_file() and (paths.data_dir() / "csl-styles" / "mein-stil.csl").is_file()
        assert backup.pending_import() is not None  # der Import wartet weiter (nächster Start oder „Verwerfen“)
    finally:
        store.close()


def test_paths_and_threads_are_adapted_to_the_new_computer(data, tmp_path_factory, monkeypatch):
    old_home = r"C:\Users\alt"
    new_home = tmp_path_factory.mktemp("home")
    (new_home / "switchdrive" / "Sicherung").mkdir(parents=True)
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: new_home))
    monkeypatch.setattr(os, "cpu_count", lambda: 4)
    settings = {"backup": {"folder": old_home + r"\switchdrive\Sicherung", "keep": 3},
                "fulltext": {"downloads": old_home + r"\Downloads\PDF"},
                "embedding": {"num_thread": 12}}
    report = backup.adapt_settings(settings, {"home": old_home, "cpus": 16}, data.settings)
    assert settings["backup"] == {"folder": str(new_home / "switchdrive" / "Sicherung")}
    assert settings["fulltext"]["downloads"] == "" and settings["embedding"]["num_thread"] is None
    assert len(report) == 3 and "angepasst" in report[0] and "Download-Ordner" in report[1] and "4 Kerne" in report[2]
    # Ordner nirgends vorhanden: der bisherige Ordner dieses Rechners bleibt, sonst aus
    mine = tmp_path_factory.mktemp("mein-ordner")
    data.settings_store.update({"backup": {"folder": str(mine)}})
    s2 = {"backup": {"folder": r"D:\fehlt"}}
    assert "bisherige Ordner" in backup.adapt_settings(s2, {"home": old_home}, data.settings)[0]
    assert s2["backup"]["folder"] == str(mine)
    data.settings_store.update({"backup": {"folder": ""}})
    s3 = {"backup": {"folder": r"D:\fehlt"}, "embedding": {"num_thread": 2}}
    assert "automatische Sicherung aus" in backup.adapt_settings(s3, {"home": old_home, "cpus": 4}, data.settings)[0]
    assert s3["backup"]["folder"] == "" and s3["embedding"]["num_thread"] == 2


def test_import_needs_space_and_asks_without_safety_copy(data, target, monkeypatch):
    zip_path = target / backup.run_backup(data, target)["name"]
    info = backup.inspect(data, zip_path)
    monkeypatch.setattr(backup, "free_bytes", lambda p: info["need_without_safety"])  # nur ohne Sicherheitskopie
    info = backup.inspect(data, zip_path)
    assert not info["space_ok"] and info["space_ok_without_safety"]
    client = TestClient(create_app(data))
    r = client.post("/api/backup/import", json={"path": str(zip_path)}, headers=H)
    assert r.status_code == 400 and "Speicherplatz" in r.text
    with pytest.raises(backup.BackupError, match="Speicherplatz"):
        backup.stage_import(data, zip_path)
    backup.stage_import(data, zip_path, safety=False)
    assert backup.pending_import()["safety_copy"] is None and backup.safety_copies() == []


def test_safety_copy_goes_a_week_after_the_import(data, target, monkeypatch):
    zip_path = target / backup.run_backup(data, target)["name"]
    staged = backup.stage_import(data, zip_path)
    backup.discard_pending()
    monkeypatch.setattr(backup, "datetime", Clock())
    backup.run_backup(data, target)
    assert [s["path"] for s in backup.safety_copies()] == [staged["safety_copy"]]  # noch keine Woche alt
    monkeypatch.setattr(backup.time, "time", lambda: os.path.getmtime(zip_path) + 8 * 86400 + 10 ** 9)
    backup.run_backup(data, target)
    assert backup.safety_copies() == []


# ---------------------------------------------------------------------------------------------- Schnittstelle
def wait_job(client, job):
    for _ in range(400):
        j = client.get(f"/api/jobs/{job['id']}").json()
        if j["status"] in ("done", "error", "cancelled"):
            return j
        time.sleep(0.05)
    raise AssertionError("Auftrag läuft zu lange")


def test_backup_api(data, target):
    restarted = []
    client = TestClient(create_app(data, on_restart=lambda: restarted.append(True)))
    s = client.get("/api/backup").json()
    assert s["folder"] == "" and s["backups"] == [] and s["every_hours"] == 24 and s["keep"] == 2
    assert s["can_restart"] and s["pending_import"] is None and s["expected"] > 0
    assert client.post("/api/backup/check", json={"folder": str(target / "fehlt")}, headers=H).status_code == 400
    assert client.post("/api/backup/check", json={"folder": str(target)}, headers=H).json()["folder"] == str(target)
    job = client.post("/api/backup", json={"folder": str(target)}, headers=H).json()
    assert job["kind"] == "backup" and wait_job(client, job)["status"] == "done"
    s = client.get("/api/backup").json()
    assert len(s["backups"]) == 1 and s["error"] == "" and s["last_bytes"] and s["free"] and s["space_ok"]
    assert data.settings.backup.folder == str(target)
    assert client.put("/api/settings", json={"backup": {"keep": 5, "every_hours": 168}}, headers=H).status_code == 200
    assert client.get("/api/backup").json()["keep"] == 2  # fest zwei

    path = s["backups"][0]["path"]
    info = client.post("/api/backup/inspect", json={"path": path}, headers=H).json()
    assert info["kind"] == "zip" and info["space_ok"]
    assert client.post("/api/backup/inspect", json={"path": str(target / "fehlt.zip")}, headers=H).status_code == 400
    assert client.post("/api/backup/restart", headers=H).status_code == 400  # es wartet kein Import
    job = client.post("/api/backup/import", json={"path": path}, headers=H).json()
    assert wait_job(client, job)["status"] == "done"
    s = client.get("/api/backup").json()
    assert s["pending_import"]["name"] == Path(path).name and len(s["safety_copies"]) == 1
    assert client.post("/api/backup/restart", headers=H).json() == {"restarting": True}
    time.sleep(0.8)
    assert restarted == [True]
    assert client.delete("/api/backup/import", headers=H).json()["discarded"] is True
    assert client.get("/api/backup").json()["pending_import"] is None


def test_import_waits_for_running_jobs(data, target):
    client = TestClient(create_app(data))
    zip_path = target / backup.run_backup(data, target)["name"]
    import threading

    release = threading.Event()
    data.jobs.start("index", "Indexieren (erfunden)", lambda job: release.wait(5), group="index")
    try:
        r = client.post("/api/backup/import", json={"path": str(zip_path)}, headers=H)
        assert r.status_code == 409 and "Indexieren (erfunden)" in r.text
    finally:
        release.set()


def test_restart_command_waits_for_the_old_program(monkeypatch):
    import sys

    from zotivity import desktop

    cmd = desktop.restart_command(123, "view=settings&section=about")
    assert cmd[:3] == [sys.executable, "-m", "zotivity.desktop"]
    assert cmd[3:] == ["--wait-for", "123", "--open", "view=settings&section=about"]
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    assert desktop.restart_command(5) == [sys.executable, "--wait-for", "5"]
    assert desktop.wait_for_exit(os.getpid())  # sich selbst nie abwarten

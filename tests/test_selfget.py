"""Volltexte selbst holen: Download-Ordner beobachten, Browser nur mit Bewilligung, Plugin-Stand."""

import os

import pytest
from fastapi.testclient import TestClient

from zotivity import selfget
from zotivity.server.app import create_app

H = {"X-Zotivity": "1"}


def _match(data, title, doi):
    return (data, "") if title and title.encode() in data else (None, "Titel fehlt")


def _file(folder, name, content, mtime):
    p = folder / name
    p.write_bytes(content)
    os.utime(p, (mtime, mtime))
    return p


def test_watcher_attaches_unique_fits_and_asks_for_several(tmp_path):
    now = [1000.0]
    got = []
    targets = [{"ref": 1, "title": "Alpha"}, {"ref": 2, "title": "Beta"}, {"ref": 3, "title": "Gamma"}]
    w = selfget.Watcher(tmp_path, targets, _match, lambda t, name, pdf: got.append((t["ref"], name, pdf)),
                        clock=lambda: now[0])
    _file(tmp_path, "alt.pdf", b"Alpha", 900)            # lag schon vor dem Start im Ordner
    _file(tmp_path, "notiz.txt", b"Alpha", 1010)         # keine PDF
    _file(tmp_path, "a.pdf", b"%PDF Alpha", 1010)
    _file(tmp_path, "beide.zip", b"Beta Gamma", 1011)    # passt zu zwei Einträgen
    _file(tmp_path, "frisch.pdf", b"Gamma", 1019.5)      # wird womöglich noch geschrieben
    now[0] = 1020.0
    w.scan()
    assert got == [(1, "a.pdf", b"%PDF Alpha")]
    assert [u["name"] for u in w.unclear] == ["beide.zip"] and w.unclear[0]["refs"] == [2, 3]
    assert w.running and len(w.open) == 2

    # die Person wählt: Beta bekommt die Datei (aus der ZIP wird eine PDF)
    assert not w.assign(w.unclear[0]["file"], 1)         # Alpha ist schon versorgt
    assert w.assign(w.unclear[0]["file"], 2)
    assert got[-1] == (2, "beide.pdf", b"Beta Gamma") and not w.unclear

    now[0] = 1030.0
    w.scan()                                             # jetzt ist frisch.pdf fertig geschrieben
    assert got[-1] == (3, "frisch.pdf", b"Gamma")
    assert len(got) == 3                                 # nichts doppelt, alt.pdf und notiz.txt nie
    st = w.status()
    assert st["open"] == 0 and not st["running"] and [a["ref"] for a in st["attached"]] == [1, 2, 3]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["a.pdf", "alt.pdf", "beide.zip", "frisch.pdf", "notiz.txt"]


def test_watcher_retries_a_file_after_a_failed_attach(tmp_path):
    """Fehlt etwa die Schreibfreigabe in Zotero, kommt die Datei beim nächsten Blick nochmals dran (Meldung nur einmal)."""
    now = [1000.0]
    got, fail = [], [True]

    def attach(t, name, pdf):
        if fail[0]:
            raise RuntimeError("Schreibzugriff auf Zotero ist noch nicht freigegeben.")
        got.append(t["ref"])

    w = selfget.Watcher(tmp_path, [{"ref": 1, "title": "Alpha"}], _match, attach, clock=lambda: now[0])
    _file(tmp_path, "a.pdf", b"%PDF Alpha", 1010)
    now[0] = 1020.0
    w.scan()
    w.scan()
    assert got == [] and w.errors == ["a.pdf: Schreibzugriff auf Zotero ist noch nicht freigegeben."] and w.running
    fail[0] = False
    w.scan()
    assert got == [1] and not w.running


def test_watcher_ends_after_time_or_stop(tmp_path):
    now = [0.0]
    w = selfget.Watcher(tmp_path, [{"ref": 1, "title": "Alpha"}], _match, lambda *a: None, max_seconds=60,
                        clock=lambda: now[0])
    assert w.running
    now[0] = 61.0
    assert not w.running
    now[0] = 10.0
    w.stop()
    assert not w.running


@pytest.fixture
def client(zengine, monkeypatch):
    monkeypatch.setattr("zotivity.server.app.ollama_available", lambda url: False)
    with TestClient(create_app(zengine)) as c:
        yield c


def test_browser_only_after_permission(client, monkeypatch, tmp_path):
    opened = []
    monkeypatch.setattr("webbrowser.open", lambda url, new=0: opened.append(url))
    assert client.get("/api/settings").json()["fulltext"] == {"browser": False, "downloads": ""}
    assert client.post("/api/fulltext/open", json={"url": "https://example.org/a.pdf"}, headers=H).status_code == 403
    assert client.post("/api/fulltext/watch", json={"context": "index", "items": [{"lib": "users/1", "item_key": "AAAA1111"}]},
                       headers=H).status_code == 403
    assert opened == []

    r = client.put("/api/settings", json={"fulltext": {"browser": True, "downloads": str(tmp_path)}}, headers=H)
    assert r.status_code == 200 and r.json()["fulltext"]["browser"] is True
    assert client.post("/api/fulltext/open", json={"url": "javascript:alert(1)"}, headers=H).status_code == 400
    assert client.post("/api/fulltext/open", json={"url": "https://example.org/a.pdf"}, headers=H).status_code == 200
    assert opened == ["https://example.org/a.pdf"]

    assert client.post("/api/fulltext/watch", json={"context": "index", "items": []}, headers=H).status_code == 400
    st = client.post("/api/fulltext/watch", json={"context": "index", "items": [{"lib": "users/1", "item_key": "AAAA1111"}]},
                     headers=H).json()
    assert st["running"] and st["folder"] == str(tmp_path) and st["open"] == 1
    assert client.get("/api/fulltext/watch").json()["running"]
    assert not client.post("/api/fulltext/watch/stop", json={}, headers=H).json()["running"]
    assert client.post("/api/fulltext/watch/assign", json={"file": "x.pdf", "ref": "users/1|AAAA1111"},
                       headers=H).status_code == 409


def test_plugin_status_needs_recent_plugin(client):
    p = client.get("/api/plugin").json()
    assert not p["seen"] and not p["ok"] and p["min"] == "1.3.1"
    client.get("/api/plugin/info", params={"client": "zotero-plugin", "version": "1.3.0"})
    p = client.get("/api/plugin").json()
    assert p["seen"] and p["version"] == "1.3.0" and not p["ok"]
    client.get("/api/plugin/info", params={"client": "zotero-plugin", "version": "1.3.1"})
    assert client.get("/api/plugin").json()["ok"]

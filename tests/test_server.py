import io
import json
import re
import time
import zipfile
from pathlib import Path

import pytest
from fakes import ScriptedModel
from fastapi.testclient import TestClient
from test_indexing_search import build_library, run_index

import zotivity
from zotivity.rag import chat as chat_mod
from zotivity.server.app import create_app

H = {"X-Zotivity": "1"}


@pytest.fixture
def client(zengine, fake_zotero, monkeypatch):
    build_library(fake_zotero)
    run_index(zengine)
    monkeypatch.setattr("zotivity.server.app.ollama_available", lambda url: False)
    app = create_app(zengine)
    with TestClient(app) as c:
        yield c


def test_csrf_and_host_protection(client):
    assert client.put("/api/settings", json={"retrieval": {"top_k": 5}}).status_code == 403
    assert client.get("/api/status", headers={"Host": "evil.example"}).status_code == 403
    r = client.put("/api/settings", json={"retrieval": {"top_k": 5}}, headers=H)
    assert r.status_code == 200 and r.json()["retrieval"]["top_k"] == 5


def test_static_files_are_revalidated(client):
    """Ohne no-cache verwendet der Browser nach einem Update veraltete Module – die Oberfläche startet dann nicht."""
    r = client.get("/static/js/core/util.js")
    assert r.headers["cache-control"] == "no-cache" and r.headers.get("etag")
    assert client.get("/static/js/core/util.js", headers={"If-None-Match": r.headers["etag"]}).status_code == 304
    page = client.get("/")
    assert page.headers["cache-control"] == "no-cache"
    # Module unter einem Pfad je Version: nach einem Update stammt nichts aus dem Zwischenspeicher der alten Version
    from zotivity import __version__

    assert f'src="/static/v{__version__}/js/main.js"' in page.text and '"/static/js/' not in page.text
    r = client.get(f"/static/v{__version__}/js/main.js")
    assert r.status_code == 200 and "boot()" in r.text and r.headers["cache-control"] == "no-cache"


def test_status_and_ui(client):
    st = client.get("/api/status").json()
    assert st["zotero"]["running"] and st["index"]["items"] == 2
    assert st["keystore"]["secure"]
    page = client.get("/").text
    assert "Zotivity" in page
    for asset in re.findall(r'(?:src|href)="(/static/[^"]+)"', page):
        assert client.get(asset).status_code == 200, asset


def test_llm_choice_healed_on_start(zengine):
    """Früher gespeicherter Gemini-Schlüssel, eingestellt ist noch Anthropic ohne Schlüssel → beim Start umstellen."""
    from zotivity.keystore import get_store

    get_store().set("gemini", "test-gemini-key-1234")
    zengine.settings_store.update({"llm": {"provider": "anthropic", "helper_provider": "anthropic"}})
    create_app(zengine)
    llm = zengine.settings.llm
    assert (llm.provider, llm.model) == ("gemini", "gemini-4-hydrogen")
    assert (llm.helper_provider, llm.helper_model) == ("gemini", "gemini-3.8-flash")


def test_update_check_and_defaults(client, tmp_path, monkeypatch):
    from zotivity import updates

    # Ohne Umgebungsvariable gilt fest das Manifest des neuesten Releases auf GitHub (hier ohne Netz geprüft)
    monkeypatch.delenv("ZOTIVITY_UPDATE_URL", raising=False)
    assert updates.source() == updates.UPDATE_URL
    assert updates.UPDATE_URL == "https://github.com/avibecoder42/Zotivity/releases/latest/download/zotivity-update.json"
    assert client.get("/api/app/info").json()["releases_url"] == "https://github.com/avibecoder42/Zotivity/releases"

    manifest = tmp_path / "zotivity-update.json"
    manifest.write_text(json.dumps({"version": "99.0.0", "url": "Zotivity-Setup-99.0.0.exe", "sha256": "ab"}))
    monkeypatch.setenv("ZOTIVITY_UPDATE_URL", str(manifest))
    r = client.post("/api/update/check", json={}, headers=H).json()
    assert r["available"] and r["latest"] == "99.0.0"
    assert Path(r["installer"]) == tmp_path / "Zotivity-Setup-99.0.0.exe"
    # Weder Anfrage noch Einstellungen ändern die Quelle (Code-Prüfung 2026-11-11, A2/A3)
    r = client.post("/api/update/check", json={"url": "https://example.org/u.json"}, headers=H).json()
    assert r["latest"] == "99.0.0"
    client.app.state.engine.settings_store.update({"update_url": "https://example.org/u.json"})
    assert client.post("/api/update/check", json={}, headers=H).json()["latest"] == "99.0.0"
    # Unverschlüsseltes HTTP wird abgelehnt
    monkeypatch.setenv("ZOTIVITY_UPDATE_URL", "http://example.org/u.json")
    assert client.post("/api/update/check", json={}, headers=H).status_code == 400
    assert client.get("/api/settings/defaults").json()["retrieval"]["top_k"] == 15


def test_update_installs_only_what_the_configured_source_offers(client, tmp_path, monkeypatch):
    """Installer und Prüfsumme stammen aus dem Manifest der festen Update-Quelle, nie aus der Anfrage – sonst
    könnte jedes Programm auf dem Rechner den Dienst eine beliebige Datei starten lassen (Code-Prüfung 2026-11-11, A2)."""
    import hashlib

    from zotivity import updates

    started = []
    monkeypatch.setattr(updates, "run_installer", lambda path: started.append(Path(path)) or False)
    monkeypatch.setattr(updates.tempfile, "gettempdir", lambda: str(tmp_path))
    foreign = tmp_path / "fremd.exe"
    foreign.write_bytes(b"fremdes Programm")

    def install():  # so fragte die Oberfläche früher: Installer und (leere) Prüfsumme in der Anfrage
        return client.post("/api/update/install", headers=H,
                           json={"installer": str(foreign), "sha256": "", "version": "99.0.0"})

    # Ohne lesbare Quelle wird nichts geladen oder gestartet, was auch immer die Anfrage nennt
    manifest = tmp_path / "zotivity-update.json"
    monkeypatch.setenv("ZOTIVITY_UPDATE_URL", str(manifest))
    r = install()
    assert r.status_code == 400 and "Update-Quelle" in r.text and not started

    installer = tmp_path / "Zotivity-Setup-99.0.0.exe"
    installer.write_bytes(b"echter Installer")
    good = {"version": "99.0.0", "url": installer.name, "sha256": hashlib.sha256(b"echter Installer").hexdigest()}

    for bad, message in (({**good, "sha256": ""}, "Prüfsumme"),                       # ohne Prüfsumme startet nichts
                         ({**good, "sha256": "ab" * 32}, "Prüfsumme des Installers"),  # falsche Prüfsumme
                         ({**good, "version": "0.0.1"}, "keine neuere Version"),       # kein Zurückstufen
                         ({**good, "version": "99.1.0"}, "andere Version")):           # nicht das, was bestätigt wurde
        manifest.write_text(json.dumps(bad))
        r = install()
        assert r.status_code == 400 and message in r.text, bad
    assert not started

    manifest.write_text(json.dumps(good))
    r = install()
    assert r.status_code == 200 and len(started) == 1
    assert started[0].read_bytes() == b"echter Installer" and Path(r.json()["path"]) == started[0]


def test_frontend_imports_resolve():
    """Ohne Build-Schritt: jeder Import muss auf eine vorhandene Datei und einen exportierten Namen zeigen."""
    root = Path(zotivity.__file__).parent / "server" / "static" / "js"
    exports: dict[Path, set[str]] = {}

    def exported(path: Path) -> set[str]:
        if path not in exports:
            text = path.read_text(encoding="utf-8")
            names = set(re.findall(r"export\s+(?:async\s+)?(?:function|const|let|class)\s+(\w+)", text))
            for group in re.findall(r"export\s*\{([^}]*)\}", text):
                names.update(p.split(" as ")[-1].strip() for p in group.split(",") if p.strip())
            exports[path] = names
        return exports[path]

    files = list(root.rglob("*.js"))
    assert len(files) > 10
    for f in files:
        text = f.read_text(encoding="utf-8")
        for names, target in re.findall(r"import\s*\{([^}]*)\}\s*from\s*'([^']+)'", text):
            dep = (f.parent / target).resolve()
            assert dep.is_file(), f"{f.name}: {target} fehlt"
            for n in (x.split(" as ")[0].strip() for x in names.split(",") if x.strip()):
                assert n in exported(dep), f"{f.name}: {n} wird von {target} nicht exportiert"
        for target in re.findall(r"import\s+\*\s+as\s+\w+\s+from\s+'([^']+)'", text):
            assert (f.parent / target).resolve().is_file(), f"{f.name}: {target} fehlt"


def test_invalid_settings_rejected(client):
    r = client.put("/api/settings", json={"retrieval": {"hybrid_weight": 7}}, headers=H)
    assert r.status_code == 422


def test_keys_never_returned(client):
    r = client.put("/api/keys/anthropic", json={"key": "sk-ant-geheim-0000ABCD"}, headers=H)
    assert r.json() == {"stored": True, "masked": "••••ABCD", "switched": None}
    listing = client.get("/api/keys").text
    assert "geheim" not in listing and "••••ABCD" in listing
    assert client.delete("/api/keys/anthropic", headers=H).json()["deleted"] is True


def test_search_and_chat_stream(client, monkeypatch):
    model = ScriptedModel([("Textstellen aus der Bibliothek", "Antwort mit Beleg [1].")], default='{"queries": []}')
    monkeypatch.setattr(chat_mod, "helper_model", lambda cfg, meter=None: model)
    monkeypatch.setattr(chat_mod, "main_model", lambda cfg, meter=None: model)
    client.put("/api/keys/anthropic", json={"key": "sk-ant-test-0000"}, headers=H)
    r = client.post("/api/search", json={"query": "Chatbots Jugendliche"}, headers=H)
    assert r.json()["sources"][0]["item_key"] == "ITEMA001"
    with client.stream("POST", "/api/chat", json={"question": "Wie nutzen Jugendliche Chatbots?"}, headers=H) as r:
        events = [json.loads(line[6:]) for line in r.iter_lines() if line.startswith("data: ")]
    assert events[-1]["type"] == "done"
    assert "".join(e["text"] for e in events if e["type"] == "delta") == "Antwort mit Beleg [1]."
    assert client.get("/api/chats").json()["chats"][0]["title"].startswith("Wie nutzen")


def wait_job(client, job_id):
    for _ in range(200):
        state = client.get(f"/api/jobs/{job_id}").json()
        if state["status"] not in ("queued", "running"):
            return state
        time.sleep(0.05)
    raise AssertionError("Auftrag läuft zu lange")


def test_sheet_view(client, zengine):
    q = {"lib": "users/0", "key": "ITEMA001"}
    assert client.get("/api/sheets", params=q).status_code == 404
    zengine.store.put_sheet("users/0", "ITEMA001", {"methode": "Befragung", "_basis": "Volltext", "kernzitate": [
        {"zitat": "emotionale Unterstützung das wichtigste Motiv ist", "seite": "1"}]}, "test-model")
    r = client.get("/api/sheets", params=q).json()
    assert r["sheet"] == {"methode": "Befragung"} and r["model"] == "test-model" and r["basis"] == "Volltext"
    assert r["quotes"][0]["url"].startswith("zotero://open-pdf/library/items/ATTA0001") and r["note_select"] is None


def test_zotero_tree(client):
    tree = client.get("/api/zotero/tree").json()
    assert tree["online"] is True
    lib = tree["libraries"][0]
    assert lib["name"] == "Meine Bibliothek" and lib["id"] == "users/0:*"
    top = {c["name"]: c for c in lib["collections"]}
    assert set(top) == {"KI und Jugend", "Soziale Arbeit"}
    assert [c["name"] for c in top["KI und Jugend"]["children"]] == ["Unterordner"]


def test_corpus_crud_and_index(client):
    r = client.post("/api/corpora", json={"name": "Jugend", "sources": ["users/0:COLA0001"]}, headers=H)
    assert r.status_code == 200
    c = r.json()
    assert c["sources_info"][0]["label"] == "KI und Jugend"
    assert c["stats"]["documents"] == 1  # Eintrag liegt in der Untersammlung
    assert client.post("/api/corpora", json={"name": "jugend"}, headers=H).status_code == 409
    assert client.post("/api/corpora", json={"name": " "}, headers=H).status_code == 400
    r = client.put(f"/api/corpora/{c['id']}", json={"name": "Jugend & KI", "sources": ["users/0:*"]}, headers=H)
    assert r.json()["name"] == "Jugend & KI" and r.json()["stats"]["documents"] == 2
    state = wait_job(client, client.post(f"/api/corpora/{c['id']}/index", headers=H).json()["id"])
    assert state["status"] == "done" and state["counters"]["docs_total"] == 0  # bereits aktuell
    # Fragen nur im Korpus
    r = client.post("/api/search", json={"query": "Chatbots", "filters": {"corpus_id": c["id"]}}, headers=H)
    assert r.json()["sources"]
    assert client.delete(f"/api/corpora/{c['id']}", headers=H).json() == {"deleted": c["id"]}


def test_plugin_index_creates_corpus(client):
    job = client.post("/api/plugin/index", json={"lib": "users/0", "collections": ["COLB0002"]}, headers=H).json()
    assert job["kind"] == "index"
    assert wait_job(client, job["id"])["status"] == "done"
    names = [c["name"] for c in client.get("/api/corpora").json()["corpora"]]
    assert "Soziale Arbeit" in names
    # Nochmals: kein zweiter Korpus für dieselbe Sammlung
    wait_job(client, client.post("/api/plugin/index", json={"lib": "users/0", "collections": ["COLB0002"]},
                                 headers=H).json()["id"])
    assert [c["name"] for c in client.get("/api/corpora").json()["corpora"]].count("Soziale Arbeit") == 1


def test_plugin_index_items_asks_for_corpus(zengine, fake_zotero, monkeypatch):
    """Einträge ohne Korpus: nicht indexieren, sondern im Programmfenster nach dem Korpus fragen; die übrigen sofort –
    auch neue Einträge, die Zotivity noch nicht kennt (Sammlungen laut Plugin)."""
    build_library(fake_zotero)
    run_index(zengine)
    monkeypatch.setattr("zotivity.server.app.ollama_available", lambda url: False)
    c = zengine.store.corpora()[0]
    zengine.store.update_corpus(c["id"], sources=["users/0:COLB0002"])
    fake_zotero.add_item("ITEMD001", "Fallakten digital", "Keller", "2025", collections=["COLB0002"])
    fake_zotero.add_pdf("ATTD0001", "ITEMD001", ["Digitale Fallakten in der Sozialen Arbeit. " * 40])
    fake_zotero.add_item("ITEME001", "Jugend online", "Huber", "2023", collections=["COLC0003"])
    fake_zotero.add_pdf("ATTE0001", "ITEME001", ["Jugendliche und soziale Medien im Alltag. " * 40])
    opened = []
    app = create_app(zengine, on_open_ui=lambda p: opened.append(p) or True)
    with TestClient(app) as cl:
        body = {"items": ["users/0:ITEMD001", "users/0:ITEME001"],
                "item_collections": {"users/0:ITEMD001": ["COLB0002"], "users/0:ITEME001": ["COLC0003"]},
                "titles": {"users/0:ITEME001": "Huber 2023 – Jugend online"}}
        r = cl.post("/api/plugin/index", json=body, headers=H).json()
        assert r["known"] == 1 and r["orphans"] == 1 and r["corpora"] == ["Alles"]
        assert r["needs_corpus"] and r["shown"] and opened == [{"assign": r["assign"]}]
        assert wait_job(cl, r["id"])["counters"]["docs_total"] == 1
        assert zengine.store.attachment("users/0", "ATTD0001")["status"] == "indexed"
        assert zengine.store.attachment("users/0", "ATTE0001")["status"] == "pending"
        a = cl.get(f"/api/plugin/assign/{r['assign']}").json()
        assert [(x["ref"], x["corpora"]) for x in a["items"]] == [("users/0:ITEME001", [])]
        assert a["items"][0]["label"] == "Jugend online"  # inzwischen abgeglichen: Titel aus dem Index
        # Korpus gewählt (wie der Dialog): aufnehmen, dann genau diesen Eintrag indexieren
        cl.post(f"/api/corpora/{c['id']}/items", json={"items": [{"lib": "users/0", "key": "ITEME001"}]}, headers=H)
        job = cl.post("/api/index/run", json={"sync": True, "items": ["users/0:ITEME001"]}, headers=H).json()
        assert wait_job(cl, job["id"])["counters"]["docs_total"] == 1
        assert cl.delete(f"/api/plugin/assign/{r['assign']}", headers=H).json() == {"done": r["assign"]}
        assert cl.get(f"/api/plugin/assign/{r['assign']}").status_code == 404
        # Älteres Plugin (Bibliothek + Schlüssel): Eintrag im Korpus → sofort, ohne Fenster
        r = cl.post("/api/plugin/index", json={"lib": "users/0", "items": ["ITEME001"]}, headers=H).json()
        assert r["known"] == 1 and not r.get("needs_corpus") and len(opened) == 1
        wait_job(cl, r["id"])


def test_setup_and_provider_switch(client):
    steps = {s["id"]: s for s in client.get("/api/setup").json()["steps"]}
    assert steps["zotero"]["done"] and steps["corpus"]["done"] and steps["index"]["done"]
    assert not steps["llm"]["done"] and "Anthropic" in steps["llm"]["detail"]
    r = client.put("/api/keys/gemini", json={"key": "AIza-test-1234"}, headers=H).json()
    assert r["switched"] == {"provider": "Google Gemini", "model": "gemini-4-hydrogen",
                             "helper_model": "gemini-3.8-flash"}
    llm = client.get("/api/settings").json()["llm"]
    assert (llm["provider"], llm["helper_provider"]) == ("gemini", "gemini")
    # Weiterer Schlüssel ändert die funktionierende Auswahl nicht
    assert client.put("/api/keys/openai", json={"key": "sk-test-5678"}, headers=H).json()["switched"] is None
    assert client.get("/api/setup").json()["steps"][1]["done"]


def test_setup_separates_technical_steps_from_work(client):
    r = client.get("/api/setup").json()
    groups = {s["id"]: s["group"] for s in r["steps"]}
    assert groups["corpus"] == groups["index"] == "project" and groups["zotero"] == groups["llm"] == groups["databases"] == "technical"
    assert not r["first_run"]  # es gibt schon einen Korpus
    # Korpus und Indexieren entscheiden nicht, ob die Einrichtung fertig ist
    client.put("/api/keys/gemini", json={"key": "AIza-test-1234"}, headers=H)
    r = client.get("/api/setup").json()
    done = {s["id"]: s["done"] for s in r["steps"]}
    assert r["ready"] == all(done[k] for k in ("zotero", "llm", "embedding"))


def test_first_run_ends_when_setup_is_done(client):
    engine = client.app.state.engine
    for c in engine.store.corpora():
        engine.store.delete_corpus(c["id"])
    assert client.get("/api/setup").json()["first_run"]
    assert client.post("/api/setup/done", json={}, headers=H).json()["ok"]
    assert not client.get("/api/setup").json()["first_run"]


def test_research_keys_are_never_shown_in_plain_text(client):
    assert client.put("/api/research-keys/unbekannt", json={"key": "x"}, headers=H).status_code == 404
    assert client.put("/api/research-keys/openalex", json={"key": "OPENALEX-SECRET-1234"}, headers=H).json()["masked"] == "••••1234"
    r = client.get("/api/research-keys")
    assert "OPENALEX-SECRET" not in r.text
    keys = {k["id"]: k for k in r.json()["keys"]}
    assert keys["openalex"]["stored"] and not keys["ncbi"]["stored"] and keys["zotero-web"]["url"].startswith("https://www.zotero.org")
    assert client.app.state.research.info()["keys"]["openalex"] is True
    step = next(s for s in client.get("/api/setup").json()["steps"] if s["id"] == "databases")
    assert step["optional"] and not step["done"] and "OpenAlex" not in step["detail"] and "PubMed" in step["detail"]
    assert client.delete("/api/research-keys/openalex", headers=H).json()["deleted"]
    assert not client.app.state.research.info()["keys"]["openalex"]


def test_research_errors_follow_the_interface_language(client):
    client.app.state.research.create_project({"title": "T", "zotero_backend": "web"})
    pid = client.app.state.research.store.projects()[0]["id"]
    client.put("/api/settings", json={"language": "en"}, headers=H)
    r = client.post(f"/api/research/projects/{pid}/zotero/match", json={}, headers=H)
    assert r.status_code == 400 and "No key stored for the Zotero web API" in r.json()["detail"] and "config.ini" not in r.text


def test_provider_models_without_key_use_catalog(client):
    r = client.get("/api/providers/gemini/models").json()
    assert r["loaded"] is False and r["models"][0] == "gemini-pro-latest" and r["default_main"] == "gemini-4-hydrogen"


def test_plugin_package(client):
    r = client.get("/plugin/zotivity.xpi")
    z = zipfile.ZipFile(io.BytesIO(r.content))
    names = set(z.namelist())
    assert {"manifest.json", "bootstrap.js", "prefs.js", "content/zotivity.js", "locale/de-DE/zotivity.ftl"} <= names
    manifest = json.loads(z.read("manifest.json"))
    assert manifest["applications"]["zotero"]["id"] == "zotivity@zotivity.local"
    assert manifest["applications"]["zotero"]["update_url"].startswith("https:")
    assert "content/icon.svg" in names


def test_costs_and_model_info_endpoints(client):
    from zotivity import usage_log

    assert usage_log.enabled()  # der Dienst schaltet das Protokoll ein
    usage_log.record("anthropic", "claude-sonnet-5-5", task="Fragen", input_tokens=1_000_000, output_tokens=100_000)
    st = client.get("/api/status").json()
    assert st["costs"]["cost"]["USD"] == pytest.approx(3.0) and st["costs"]["models"][0]["model"] == "claude-sonnet-5-5"
    u = client.get("/api/usage").json()
    assert u["enabled"] and u["periods"]["session"]["cost"]["USD"] == pytest.approx(3.0)
    u = client.put("/api/usage/since", json={"since": "now"}, headers=H).json()
    assert u["since"] and u["periods"]["total"]["requests"] == 0
    assert client.put("/api/usage/since", json={"since": None}, headers=H).json()["periods"]["total"]["requests"] == 1
    mi = client.get("/api/model-info").json()
    assert mi["status"]["origin"] == "eingebaut" and mi["auto_cap"] == 64000 and mi["recommendations"]["items"]
    f = client.get("/api/model-info/model", params={"provider": "anthropic", "model": "claude-haiku-5-5"}).json()
    assert f["auto"] == 64000 and f["price"]["source"] == "modell-infos" and f["recommended"][0]["role"] == "helper"
    client.put("/api/settings", json={"llm": {"prices": {"claude-haiku-5-5": [1.0, 2.0, 0.1]}}}, headers=H)
    f = client.get("/api/model-info/model", params={"provider": "anthropic", "model": "claude-haiku-5-5"}).json()
    assert f["price"]["source"] == "eigene" and f["info_price"]["input"] == 0.1 and f["deprecated"] is None
    r = client.post("/api/model-info/refresh", headers=H).json()  # Quelle fehlt im Test: bisherige Fassung bleibt
    assert r["error"] and r["origin"] == "eingebaut"

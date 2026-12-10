"""Index → Texte im Korpus → „Ohne PDF“: Volltexte für Einträge suchen, die in Zotero keine lesbare Datei haben.

Derselbe Weg wie in der Recherche (``research.fulltext_find.find_and_attach``): fehlende DOI ergänzen und in Zotero
eintragen, Zotero selbst suchen lassen (Plugin; Verlage mit Hochschulzugang, VPN), freie Fassungen prüfen und anhängen.
Was gefunden wird, hängt danach in Zotero. Der Abgleich am Ende holt die neuen Anhänge in den Index; gelesen werden sie
beim nächsten Indexierlauf (unter „Offen“). Je Eintrag merkt sich Zotivity den letzten Versuch („Nochmals suchen“).
"""

from __future__ import annotations

from collections import Counter

from zotivity.jobs import Job
from zotivity.research.fulltext_find import Target, find_and_attach

# Keine Werke: hier gibt es nichts zu suchen
SKIP_TYPES = frozenset({"note", "attachment", "annotation"})
# Einträge je Schritt (Zotero sucht stapelweise; freie Fassungen bei verschiedenen Servern gleichzeitig)
BATCH = 4


def missing(engine, indexer, corpus_id: int | None = None, items: list[tuple[str, str]] | None = None) -> list[dict]:
    """Einträge des Korpus (oder die genannten Einträge, z. B. unter Fragen ausgewählte) ohne lesbare Datei (Dubletten
    aufgelöst: zählt die gewählte Kopie), mit dem letzten Versuch. Anhänge, die Zotivity überspringt (andere
    Dateiarten) oder die doppelt sind, zählen nicht als Datei."""
    scope = engine.resolve_copies(set(items)) if items is not None else indexer.scope(corpus_id=corpus_id)
    if not scope:
        return []
    have = {(r["lib"], r["parent"]) for r in engine.store.con.execute(
        "SELECT lib, parent FROM attachments WHERE status NOT IN ('skipped','redundant')")}
    pairs = [p for p in scope if p not in have]
    items = engine.store.items(pairs)
    finds = engine.store.fulltext_finds(pairs)
    out = []
    for pair in pairs:
        it = items.get(pair)
        if not it or it.get("item_type") in SKIP_TYPES:
            continue
        f = finds.get(pair)
        out.append({"lib": pair[0], "item_key": pair[1], "item": it,
                    "find": {"found": bool(f["found"]), "source": f["source"] or "", "url": f["url"] or "",
                             "note": f["note"] or "", "at": f["at"]} if f else None})
    return out


def find(engine, indexer, port, finder, job: Job, corpus_id: int | None, again: bool = False,
         items: list[tuple[str, str]] | None = None) -> dict:
    """Auftrag „Volltexte suchen“ für einen Korpus oder genannte Einträge. again: auch die schon erfolglos versuchten
    nochmals."""
    entries = missing(engine, indexer, corpus_id, items)
    if again:
        engine.store.forget_fulltext_finds([(e["lib"], e["item_key"]) for e in entries
                                            if e["find"] and not e["find"]["found"]])
        entries = missing(engine, indexer, corpus_id, items)
    todo = [e for e in entries if not e["find"]]
    job.update(phase="Volltexte suchen", total=len(todo), done=0)
    counts: Counter = Counter()
    zotero_state = ""
    touched: set[str] = set()  # Bibliotheken mit neuen Anhängen
    for i in range(0, len(todo), BATCH):
        job.check()
        batch = todo[i:i + BATCH]
        job.update(message=f"{i + 1}–{i + len(batch)} von {len(todo)}")
        targets = [Target((e["lib"], e["item_key"]), e["lib"], e["item_key"], e["item"].get("title") or "",
                          e["item"].get("year"), e["item"].get("doi") or "", e["item"].get("url") or "") for e in batch]
        results, state, c = find_and_attach(port, finder, targets)
        counts.update(c)
        zotero_state = zotero_state or state
        for t, r in zip(targets, results):
            engine.store.set_fulltext_find(t.lib, t.item_key, r.found, r.source, r.url, r.note)
            if r.found:
                touched.add(t.lib)
            job.note(f"{'gefunden über ' + r.source if r.found else 'nicht gefunden'}: {(t.title or t.item_key)[:80]}")
        job.step(len(batch))
    found = sum(v for k, v in counts.items() if k not in ("nicht gefunden", "DOI ergänzt"))
    if touched:
        job.update(phase="Abgleich", message="Neue Anhänge aus Zotero holen")
        indexer.sync_metadata(job, libraries=sorted(touched))
    parts = [f"{found} gefunden", f"{counts['nicht gefunden']} nicht gefunden"]
    if counts["DOI ergänzt"]:
        parts.append(f"{counts['DOI ergänzt']} DOI ergänzt")
    message = ", ".join(parts)
    if zotero_state == "plugin":
        message += " – Zotero hat nicht selbst gesucht: Das Zotivity-Plugin fehlt in Zotero oder ist zu alt"
    job.update(phase="Fertig", message=message, done=len(todo), total=len(todo))
    return {"processed": len(todo), "found": found, "not_found": counts["nicht gefunden"], "counts": dict(counts),
            "zotero": zotero_state}

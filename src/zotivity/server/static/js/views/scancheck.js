// Vor einem Lauf von Hand: Sind unter den offenen PDFs Scans ohne Textebene, und ist die Texterkennung aus, fragt
// Zotivity, ob sie eingeschaltet werden soll – mit Seitenzahl und ungefährer Dauer. Läufe im Hintergrund, aus Zotero
// (Sammlungen, Einträge) und „Erneut versuchen“ fragen nicht; „Nicht mehr fragen“ schaltet die Prüfung ab.
import { h } from '../core/vdom.js';
import { state, update, toast, openModal, closeModal, saveSettings, addBeforeIndexHandler } from '../core/store.js';
import * as api from '../core/api.js';
import { t } from '../core/i18n.js';
import { fmtInt } from '../core/util.js';
import { checkbox } from '../ui/components.js';

const SHOWN = 30;

function openScanDialog(r) {
  return new Promise(resolve => {
    const st = { never: false, busy: false };
    const finish = async (ocr) => {
      st.busy = true; update();
      try {
        const patch = {};
        if (ocr) patch.ocr = true;
        if (st.never) patch.ask_scans = false;
        if (Object.keys(patch).length) await saveSettings({ indexing: patch });
      } catch { st.busy = false; update(); return; }
      closeModal();
      resolve(true);
    };
    const n = r.scans.length;
    openModal({
      title: n === 1 ? t('Vor dem Indexieren: 1 eingescannter Text') : t('Vor dem Indexieren: {n} eingescannte Texte', { n: fmtInt(n) }),
      cls: 'modal-wide', onClose: () => resolve(false),
      body: () => h('div', { class: 'stack' },
        h('p', { class: 'muted small' }, t('Diese PDFs haben keine Textebene. Ohne Texterkennung nimmt Zotivity sie nur mit Titel und Abstract auf („ohne Text“). Mit Texterkennung liest es den Text aus dem Bild der Seiten (eingebautes Tesseract, Deutsch und Englisch).')),
        h('p', null, h('strong', null, r.minutes === 1 ? t('Zusammen {p} Seiten, Texterkennung etwa 1 Minute.', { p: fmtInt(r.pages) })
          : t('Zusammen {p} Seiten, Texterkennung etwa {m} Minuten.', { p: fmtInt(r.pages), m: fmtInt(r.minutes) }))),
        h('div', { class: 'scan-list stack-sm' }, r.scans.slice(0, SHOWN).map(e => h('div', { key: `${e.lib}:${e.att_key}`, class: 'small' },
          h('div', null, e.title),
          h('div', { class: 'muted' }, [e.creators, e.year, e.pages ? `${fmtInt(e.pages)} ${t('S.')}` : ''].filter(Boolean).join(' · '))))),
        n > SHOWN ? h('p', { class: 'muted small' }, t('… und {n} weitere.', { n: fmtInt(n - SHOWN) })) : null,
        r.unchecked ? h('p', { class: 'muted small' }, t('{n} weitere offene PDFs wurden aus Zeitgründen nicht vorgeprüft; Scans darunter nennt die Meldung nach dem Lauf.', { n: fmtInt(r.unchecked) })) : null,
        checkbox({ checked: st.never, label: t('Künftig nicht mehr fragen'), onChange: v => { st.never = v; update(); } })),
      actions: () => [
        { label: t('Abbrechen'), onClick: () => { closeModal(); resolve(false); } },
        { label: t('Ohne Texterkennung indexieren'), disabled: st.busy, onClick: () => finish(false) },
        { label: t('Texterkennung einschalten und indexieren'), kind: 'primary', icon: 'play', disabled: st.busy, onClick: () => finish(true) }],
    });
  });
}

async function askBeforeIndex(path, body) {
  const cfg = state.settings && state.settings.indexing;
  if (!cfg || cfg.ocr || cfg.ask_scans === false || body.collections || body.items || body.retry_errors || body.embed_only) return true;
  const m = /\/api\/corpora\/(\d+)\/index/.exec(path);
  const cid = m ? Number(m[1]) : body.corpus_id || null;
  const slow = setTimeout(() => toast(t('Prüfe auf eingescannte Texte …'), 'info', 3000), 800);
  let r;
  try {
    r = await api.get(`/api/index/scan-check${cid ? `?corpus_id=${cid}` : ''}`);
  } catch {
    return true;  // Prüfung nicht möglich: Lauf wie bisher, die Meldung danach nennt Scans
  } finally {
    clearTimeout(slow);
  }
  return r.scans && r.scans.length ? openScanDialog(r) : true;
}
addBeforeIndexHandler(askBeforeIndex);

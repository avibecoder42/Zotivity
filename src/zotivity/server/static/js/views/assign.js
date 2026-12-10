// Rückfrage aus Zotero (Rechtsklick → Zotivity → Ausgewählte Einträge indexieren): Einträge, die in keinem Korpus
// vorkommen, wären bei Fragen und im Forschungsstand nirgends auswählbar. Darum zuerst: Korpus wählen, einen neuen
// anlegen oder ohne Korpus indexieren. Indexiert werden danach genau diese Einträge.
import { h } from '../core/vdom.js';
import { state, update, toast, run, loadCorpora, loadProjects, project, openModal, closeModal, submitIndexRun } from '../core/store.js';
import * as api from '../core/api.js';
import { t } from '../core/i18n.js';
import { icon } from '../ui/icons.js';
import { field, textInput, select } from '../ui/components.js';
import { fmtInt } from '../core/util.js';
import { navigate } from './shell.js';

const SHOWN = 5;  // so viele Einträge stehen im Dialog, der Rest als „und … weitere“

export async function assignDialog(aid) {
  let req;
  try {
    req = await api.get(`/api/plugin/assign/${encodeURIComponent(aid)}`);
  } catch (err) {
    toast(err.message, 'warning', 6000);
    return;
  }
  if (!state.corpora) await loadCorpora();
  if (!state.projects) await loadProjects();
  const items = req.items;
  const finish = () => api.del(`/api/plugin/assign/${encodeURIComponent(aid)}`).catch(() => {});
  // Inzwischen in einem Korpus (z. B. in einer zweiten Rückfrage zugeordnet): ohne Frage indexieren
  if (items.every(x => (x.corpora || []).length)) {
    finish();
    await startIndex(items, null);
    return;
  }
  chooseCorpus(items, finish);
}

async function startIndex(items, corpus) {
  // Ausdrücklich gewählt: auch früher nicht lesbare Dateien nochmals lesen
  const job = await submitIndexRun('/api/index/run', { sync: true, items: items.map(x => x.ref), retry_errors: true });
  if (job === false) return;  // eine Rückfrage vor dem Lauf (Dubletten, Scans) wurde abgebrochen
  const show = state.view === 'index' ? null : { label: t('Anzeigen'), onClick: () => navigate('index') };
  const n = items.length;
  if (corpus) {
    toast(n === 1 ? t('In „{name}“ aufgenommen – der Eintrag wird indexiert.', { name: corpus.name })
      : t('{n} Einträge in „{name}“ aufgenommen – sie werden indexiert.', { n: fmtInt(n), name: corpus.name }), 'success', 6000, job ? show : null);
  } else if (job) {
    toast(n === 1 ? t('Der Eintrag wird ohne Korpus indexiert.') : t('{n} Einträge werden ohne Korpus indexiert.', { n: fmtInt(n) }), 'success', 6000, show);
  }
}

function itemList(items) {
  const rest = items.length - SHOWN;
  return h('ul', { class: 'assign-items' },
    items.slice(0, SHOWN).map(x => h('li', { key: x.ref }, h('span', null, x.label), h('span', { class: 'muted small' }, x.path))),
    rest > 0 ? h('li', { class: 'muted small' }, t('und {n} weitere', { n: fmtInt(rest) })) : null);
}

const projectNames = c => (state.projects || []).filter(p => (c.project_ids || []).includes(p.id)).map(p => p.name).join(', ');

function chooseCorpus(items, finish) {
  const v = { filter: '' };
  const p = project();
  const n = items.length;
  const groups = () => {
    const f = v.filter.trim().toLowerCase();
    const all = (state.corpora || []).filter(c => !f || c.name.toLowerCase().includes(f));
    const own = c => p && (c.project_ids || []).includes(p.id);
    return [[p ? t('Projekt „{name}“', { name: p.name }) : t('Aktives Projekt'), all.filter(own)],
      [t('Andere Projekte'), all.filter(c => !own(c) && (c.project_ids || []).length)],
      [t('Ohne Projekt'), all.filter(c => !(c.project_ids || []).length)]].filter(([, list]) => list.length);
  };
  const pick = async c => {
    closeModal();
    finish();
    await run(() => api.post(`/api/corpora/${c.id}/items`, { items: items.map(x => ({ lib: x.lib, key: x.key })) }));
    await loadCorpora();
    await startIndex(items, c);
    // Korpus ohne Projekt: anbieten, ihn dem aktiven Projekt zuzuordnen (wie in der Suche)
    if (!(c.project_ids || []).length && state.projectId != null) {
      toast(t('„{name}“ gehört zu keinem Projekt.', { name: c.name }), 'info', 9000, { label: t('Diesem Projekt zuordnen'), onClick: async () => {
        await run(() => api.put(`/api/projects/${state.projectId}/corpora/${c.id}`, { assigned: true }));
        await Promise.all([loadCorpora(), loadProjects()]);
        update();
      } });
    }
  };
  const row = c => h('button', { type: 'button', key: c.id, class: 'menu-item corpus-pick', onclick: () => pick(c) },
    icon('corpus', 15),
    h('span', { class: 'menu-label' }, h('span', null, c.name),
      (c.project_ids || []).some(id => !p || id !== p.id) ? h('span', { class: 'muted small' }, projectNames(c)) : null));
  const cancel = () => { closeModal(); finish(); };
  openModal({
    title: n === 1 ? t('In welchen Korpus gehört der Eintrag?') : t('In welchen Korpus gehören die {n} Einträge?', { n: fmtInt(n) }),
    onClose: finish,
    body: () => h('div', { class: 'stack' },
      h('p', null, n === 1
        ? t('Dieser Eintrag aus Zotero ist in keinem Wissenskorpus. Ohne Korpus lässt er sich bei Fragen und im Forschungsstand nicht auswählen – nur in Zotero über Rechtsklick → Zotivity → „Fragen zu ausgewählten Einträgen …“.')
        : t('Diese Einträge aus Zotero sind in keinem Wissenskorpus. Ohne Korpus lassen sie sich bei Fragen und im Forschungsstand nicht auswählen – nur in Zotero über Rechtsklick → Zotivity → „Fragen zu ausgewählten Einträgen …“.')),
      itemList(items),
      (state.corpora || []).length > 6 ? textInput({ value: v.filter, placeholder: t('Korpus filtern …'), label: t('Korpus filtern'), onInput: x => { v.filter = x; update(); } }) : null,
      (state.corpora || []).length ? groups().map(([title, list]) => h('div', { key: title, class: 'corpus-pick-group' }, h('div', { class: 'eyebrow' }, title), list.map(row)))
        : h('p', { class: 'muted small' }, t('Noch kein Korpus.'))),
    actions: () => [{ label: t('Abbrechen'), onClick: cancel },
      { label: t('Ohne Korpus indexieren'), onClick: async () => { closeModal(); finish(); await startIndex(items, null); } },
      { label: t('Neuer Korpus …'), icon: 'plus', kind: (state.corpora || []).length ? undefined : 'primary', onClick: () => { closeModal(); newCorpus(items, finish); } }],
  });
}

function newCorpus(items, finish) {
  const v = { name: '', project: state.projectId ?? '' };
  const projects = (state.projects || []).filter(p => !p.archived_at);
  openModal({
    title: items.length === 1 ? t('Neuer Korpus mit diesem Eintrag') : t('Neuer Korpus aus {n} Einträgen', { n: fmtInt(items.length) }),
    onClose: finish,
    body: () => h('div', { class: 'stack' },
      field(t('Name'), textInput({ value: v.name, id: 'assign-corpus-name', onInput: x => { v.name = x; } })),
      field(t('Gehört zu'), select({ value: v.project, onChange: x => { v.project = x; }, options: [
        ...projects.map(p => ({ value: p.id, label: p.name })), { value: '', label: t('kein Projekt') }] })),
      h('p', { class: 'muted small' }, t('Der Korpus enthält genau diese Einträge. Sammlungen lassen sich später unter „Korpora“ ergänzen.'))),
    actions: [{ label: t('Zurück'), onClick: () => { closeModal(); chooseCorpus(items, finish); } },
      { label: t('Anlegen und indexieren'), kind: 'primary', onClick: async () => {
        if (!v.name.trim()) { toast(t('Bitte einen Namen eingeben.'), 'warning'); return; }
        const c = await run(() => api.post('/api/corpora', { name: v.name.trim(), project_id: v.project || null,
          sources: items.map(x => `${x.lib}:@${x.key}`) }));
        closeModal();
        finish();
        await Promise.all([loadCorpora(), loadProjects()]);
        await startIndex(items, c);
      } }],
  });
  requestAnimationFrame(() => document.getElementById('assign-corpus-name')?.focus());
}

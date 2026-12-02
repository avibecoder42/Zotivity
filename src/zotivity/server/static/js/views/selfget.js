// Liste „Selbst holen“ der Volltextsuche (Recherche → Volltexte, Index → Ohne PDF): Einträge, deren Quelle eine
// Bot-Prüfung oder einen Login verlangt oder eine sehr grosse Datei liefert. Zotivity umgeht solche Prüfungen nie: Die
// Seite öffnet sich im normalen Browser der Person, und auf Wunsch beobachtet Zotivity den Download-Ordner und hängt
// passende PDFs an. Beides nur mit Bewilligung (Einstellung „fulltext.browser“, aus als Standard).
import { h } from '../core/vdom.js';
import { state, update, ui, run, openModal, closeModal, saveSettings } from '../core/store.js';
import * as api from '../core/api.js';
import { t } from '../core/i18n.js';
import { fmtInt } from '../core/util.js';
import { btn, card, notice } from '../ui/components.js';

const sg = () => ui('selfget', { status: null, timer: null, plugin: null, pluginAsked: false });
// run() meldet Fehler selbst und wirft sie weiter – hier genügt die Meldung
const tryRun = fn => run(fn).catch(() => null);

export const selfGetAllowed = () => !!(state.settings && state.settings.fulltext && state.settings.fulltext.browser);

// Vor dem Start warnen: Zotero sucht nur mit dem Zotivity-Plugin ab 1.3.1 selbst mit (Hochschulzugang)
export function pluginWarning() {
  const g = sg();
  if (!g.pluginAsked) {
    g.pluginAsked = true;
    api.get('/api/plugin').then(p => { g.plugin = p; update(); }).catch(() => {});
  }
  const p = g.plugin;
  if (!p || p.ok) return null;
  return notice('warning', p.seen
    ? t('Das Zotivity-Plugin in Zotero ist veraltet ({v}). Zotero sucht erst ab Plugin {m} selbst mit; bis dahin kommen nur freie Fassungen. Das Plugin neu installieren: Einstellungen › Zotero und Export.', { v: p.version || '?', m: p.min })
    : t('Das Zotivity-Plugin ist in Zotero nicht installiert (oder Zotero lief seit dem Start von Zotivity nicht). Ohne Plugin sucht Zotero nicht selbst mit – es kommen nur freie Fassungen.'));
}

// Erklären und bewilligen lassen (erstes Mal); dasselbe steht unter Einstellungen › Zotero und Export
export function allowDialog(onDone) {
  openModal({
    title: t('Browser und Download-Ordner bewilligen'),
    body: () => h('div', { class: 'stack small' },
      h('p', null, t('Manche Quellen verlangen eine Bot-Prüfung oder einen Login. Zotivity löst oder umgeht solche Prüfungen nie. Stattdessen öffnet es die Seite in deinem normalen Browser; dort erledigst du Prüfung, Login oder VPN wie gewohnt und lädst die PDF herunter.')),
      h('p', null, t('Wenn du willst, beobachtet Zotivity danach deinen Download-Ordner (höchstens eine Stunde, bis du anhältst oder alle Einträge versorgt sind): Neue PDFs, auch als ZIP, liest es kurz, vergleicht Titel und DOI mit den offenen Einträgen und hängt sie in Zotero an. Passt eine Datei zu mehreren Einträgen, fragt es nach. Dateien im Ordner werden nie gelöscht oder verschoben.')),
      h('p', { class: 'muted' }, t('Du kannst das unter Einstellungen › Zotero und Export jederzeit wieder ausschalten und dort einen anderen Ordner wählen.'))),
    actions: () => [{ label: t('Abbrechen'), onClick: closeModal },
      { label: t('Bewilligen'), kind: 'primary', onClick: async () => {
        const saved = await saveSettings({ fulltext: { browser: true } }).catch(() => null);
        closeModal();
        if (saved && onDone) onDone();
      } }],
  });
}

async function openPage(url) {
  if (!selfGetAllowed()) { allowDialog(() => openPage(url)); return; }
  await tryRun(() => api.post('/api/fulltext/open', { url }));
}

function poll() {
  const g = sg();
  if (g.timer) return;
  g.timer = setInterval(async () => {
    try {
      g.status = await api.get('/api/fulltext/watch');
    } catch { g.status = null; }
    if (!g.status || !g.status.running) { clearInterval(g.timer); g.timer = null; }
    update();
  }, 4000);
}

async function startWatch(ctx, entries) {
  if (!selfGetAllowed()) { allowDialog(() => startWatch(ctx, entries)); return; }
  const body = ctx.context === 'research'
    ? { context: 'research', pid: ctx.pid, refs: entries.map(e => e.ref) }
    : { context: 'index', items: entries.map(e => ({ lib: e.lib, item_key: e.item_key })) };
  const st = await tryRun(() => api.post('/api/fulltext/watch', body));
  if (!st) return;
  sg().status = st;
  poll();
  update();
}

async function stopWatch() {
  const st = await tryRun(() => api.post('/api/fulltext/watch/stop', {}));
  if (st) sg().status = st;
  if (ctxDone) ctxDone();
  update();
}

let ctxDone = null;

// entries: [{ref, lib?, item_key?, title, url, note}]; ctx: {context: 'research', pid} | {context: 'index'};
// onAttached: nach dem Anhängen den Stand neu laden
export function selfGetCard(entries, ctx, onAttached) {
  if (!entries.length) return null;
  const g = sg();
  ctxDone = onAttached;
  if (!g.statusAsked) {  // läuft schon eine Beobachtung (etwa nach dem Neuladen der Seite)? Dann weiter anzeigen
    g.statusAsked = true;
    api.get('/api/fulltext/watch').then(s => { g.status = s; if (s.running) poll(); update(); }).catch(() => {});
  }
  const st = g.status;
  const running = !!(st && st.running);
  if (st && !running && st.attached && st.attached.length && onAttached && !g.reloaded) { g.reloaded = true; onAttached(); }
  if (running) g.reloaded = false;
  return card(t('Selbst holen ({n})', { n: fmtInt(entries.length) }), 'download', h('div', { class: 'stack-sm' },
    h('p', { class: 'muted small' }, t('Hier verlangt die Quelle eine Bot-Prüfung oder einen Login, oder die Datei ist sehr gross. Öffne die Seite im eigenen Browser und lade die PDF herunter – Zotivity kann sie danach aus dem Download-Ordner anhängen. Ohne Zugang: Bibliothek oder Fernleihe (swisscovery).')),
    !selfGetAllowed() ? notice('info', t('Browser und Download-Ordner sind noch nicht bewilligt.'),
      h('div', { class: 'notice-actions' }, btn(t('Bewilligen …'), { size: 'sm', onClick: () => allowDialog() }))) : null,
    h('div', { class: 'stack-sm' }, entries.slice(0, 50).map(e => h('div', { key: String(e.ref), class: 'row' },
      h('div', { class: 'grow small', title: e.note || '' }, e.title || e.item_key || e.url),
      btn(t('Öffnen'), { size: 'sm', kind: 'ghost', icon: 'external', title: e.url, onClick: () => openPage(e.url) })))),
    // z. B. fehlende Schreibfreigabe in Zotero: Zotivity versucht es beim nächsten Blick in den Ordner nochmals
    st && st.errors && st.errors.length ? notice('warning', st.errors[st.errors.length - 1]) : null,
    running
      ? h('div', { class: 'stack-sm' },
        h('div', { class: 'small', style: { overflowWrap: 'anywhere' } }, t('Beobachte {f}: {a} angehängt, {o} offen.', { f: st.folder, a: fmtInt(st.attached.length), o: fmtInt(st.open) })),
        (st.unclear || []).map(u => notice('warning', t('„{f}“ passt zu mehreren Einträgen. Welcher bekommt die Datei?', { f: u.name }),
          h('div', { class: 'notice-actions' }, u.refs.map((ref, i) => btn(u.labels[i] || String(ref), { size: 'sm', onClick: async () => {
            const res = await tryRun(() => api.post('/api/fulltext/watch/assign', { file: u.file, ref }));
            if (res) { sg().status = res; update(); }
          } }))))),
        btn(t('Beobachtung anhalten'), { size: 'sm', icon: 'stop', onClick: stopWatch }))
      : h('div', { class: 'stack-sm' },
        st && st.attached && st.attached.length ? h('div', { class: 'small' }, t('{n} selbst geholte PDFs angehängt.', { n: fmtInt(st.attached.length) })) : null,
        btn(t('Download-Ordner beobachten'), { size: 'sm', icon: 'folder', onClick: () => startWatch(ctx, entries),
          title: t('Neue PDFs im Download-Ordner erkennen und an den passenden Eintrag hängen') }))));
}

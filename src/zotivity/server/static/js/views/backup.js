// Sicherung aller Daten als ZIP-Datei (Einstellungen → Programm & Daten): Ordner, automatisch, „Jetzt sichern“,
// „Sicherung importieren …“ (ersetzt alle Daten; vorher eine Sicherheitskopie, danach Neustart). Server: backup.py.
import { h } from '../core/vdom.js';
import { state, update, ui, toast, run, saveSettings, watchJob, openModal, closeModal } from '../core/store.js';
import * as api from '../core/api.js';
import { t } from '../core/i18n.js';
import { icon } from '../ui/icons.js';
import { btn, iconBtn, card, notice, field, select, textInput, progress } from '../ui/components.js';
import { fmtBytes, fmtDateTime } from '../core/util.js';

const st = () => ui('backup', { data: undefined, draft: undefined, job: null, jobState: null });

function load() {
  const s = st();
  s.data = null;
  api.get('/api/backup').then(r => { s.data = r; update(); })
    .catch(err => { s.data = { error: err.message, backups: [], safety_copies: [] }; update(); });
}

const reload = () => { st().data = undefined; update(); };

async function follow(job, done) {
  const s = st();
  s.job = job.id; s.jobState = job; update();
  const j = await watchJob(job.id, x => { s.jobState = x; });
  s.job = null; s.jobState = null;
  if (j.status === 'done') await done(j);
  else if (j.status === 'cancelled') toast(t('Abgebrochen.'), 'info');
  else toast(j.error || j.message || t('Fehler'), 'error', 0);
  reload();
}

async function backupNow() {
  const job = await run(() => api.post('/api/backup', {})).catch(() => null);
  if (!job) { reload(); return; }
  follow(job, async () => {
    const r = await api.get('/api/backup');
    const last = r.backups && r.backups[0];
    toast(last ? t('Gesichert: {p}', { p: last.path }) : t('Gesichert.'), 'success', 8000);
  });
}

// Pfad wählen: im Programmfenster mit dem Dateidialog, im Browser von Hand
async function choosePath() {
  if (api.isDesktop()) return api.chooseFile(st().data && st().data.folder);
  return new Promise(resolve => {
    let v = '';
    openModal({ title: t('Sicherung importieren …'), onClose: () => resolve(null),
      body: h('div', { class: 'stack' },
        field(t('Pfad der Sicherung'), textInput({ value: '', label: t('Pfad der Sicherung'), placeholder: 'C:\\…\\Zotivity-Sicherung-….zip', onInput: x => { v = x; } }),
          { help: t('Eine ZIP-Datei «Zotivity-Sicherung-…» oder ein früherer Sicherungsordner.') })),
      actions: [
        { label: t('Abbrechen'), onClick: () => { closeModal(); resolve(null); } },
        { label: t('Weiter'), kind: 'primary', onClick: () => { closeModal(); resolve(v.trim() || null); } },
      ] });
  });
}

function importBody(info, safety) {
  const date = info.created_at ? fmtDateTime(info.created_at) : '–';
  return h('div', { class: 'stack' },
    h('p', null, t('Sicherung vom {d} von «{c}» (Zotivity {v}), {s}.', { d: date, c: info.computer || '–', v: info.version || '–', s: fmtBytes(info.bytes) })),
    notice('warning', t('Alle bisherigen Daten werden ersetzt: Index, Projekte, Korpora, Chats, Forschungsstände, Recherchen, Kostenverlauf, Einstellungen und eigene Zitierstile.')),
    safety
      ? h('p', { class: 'small' }, t('Vorher legt Zotivity eine Sicherheitskopie der jetzigen Daten im Datenordner an (bis {s}). Mit ihr lässt sich der Import rückgängig machen.', { s: fmtBytes(info.current_bytes) }))
      : notice('danger', t('Für eine Sicherheitskopie der jetzigen Daten reicht der Platz nicht (braucht etwa {n}, frei sind {f}). Ohne sie sind die jetzigen Daten nach dem Import weg.', { n: fmtBytes(info.need), f: fmtBytes(info.free) })),
    info.missing_keys && info.missing_keys.length
      ? h('p', { class: 'small' }, t('Auf diesem Rechner fehlen Schlüssel für: {k}. API-Schlüssel sind nie in einer Sicherung – danach unter Sprachmodelle eintragen.', { k: info.missing_keys.join(', ') })) : null,
    h('p', { class: 'muted small' }, t('Zotero gehört nicht dazu: vorher in Zotero synchronisieren. Auf einem anderen Rechner gleicht Zotivity die Bibliothek neu ab. Ohne Zotero-Sync bekommt «Meine Bibliothek» dort neue Schlüssel – dann passt der Index nicht zu ihr.')),
    h('p', { class: 'muted small' }, t('Danach startet Zotivity neu und übernimmt die Sicherung.')));
}

export async function importBackup(path) {
  path = path || await choosePath();
  if (!path) return;
  let info;
  try { info = await run(() => api.post('/api/backup/inspect', { path })); } catch { return; }
  if (!info.space_ok_without_safety) {
    openModal({ title: t('Sicherung importieren'), body: notice('danger', t('Zu wenig Speicherplatz im Datenordner: Braucht etwa {n}, frei sind {f}.', { n: fmtBytes(info.need_without_safety), f: fmtBytes(info.free) })),
      actions: [{ label: t('Schliessen'), onClick: closeModal }] });
    return;
  }
  const safety = !!info.space_ok;
  const ok = await new Promise(resolve => {
    openModal({ title: t('Sicherung importieren?'), wide: true, body: importBody(info, safety), onClose: () => resolve(false),
      actions: [
        { label: t('Abbrechen'), onClick: () => { closeModal(); resolve(false); } },
        { label: safety ? t('Importieren und neu starten') : t('Ohne Sicherheitskopie importieren'), kind: 'danger', onClick: () => { closeModal(); resolve(true); } },
      ] });
  });
  if (!ok) return;
  const job = await run(() => api.post('/api/backup/import', { path: info.path, safety })).catch(() => null);
  if (!job) return;
  follow(job, async () => {
    const r = await api.get('/api/backup');
    if (r.can_restart) {
      toast(t('Zotivity startet neu und übernimmt die Sicherung …'), 'info', 0);
      await api.post('/api/backup/restart', {}).catch(err => toast(err.message, 'error', 0));
    } else {
      toast(t('Sicherung bereit. Zotivity beenden und neu starten – beim Start wird sie übernommen.'), 'success', 0);
    }
  });
}

async function restartNow() {
  const r = await run(() => api.post('/api/backup/restart', {})).catch(() => null);
  if (r && r.restarting) toast(t('Zotivity startet neu und übernimmt die Sicherung …'), 'info', 0);
  else if (r) toast(t('Zotivity beenden und neu starten – beim Start wird die Sicherung übernommen.'), 'info', 0);
}

function reportNotice(rep, goSetup) {
  const lines = [...(rep.report || [])];
  if (rep.missing_keys && rep.missing_keys.length) lines.push(t('Schlüssel fehlen für: {k} – unter Sprachmodelle eintragen.', { k: rep.missing_keys.join(', ') }));
  return notice('success', h('div', { class: 'stack-sm' },
    h('b', null, t('Sicherung importiert: {n}', { n: rep.name || '' })),
    h('div', { class: 'small' }, t('Stand vom {d}, Rechner «{c}», Zotivity {v}.', { d: rep.created_at ? fmtDateTime(rep.created_at) : '–', c: rep.computer || '–', v: rep.version || '–' })),
    lines.length ? h('ul', { class: 'small' }, lines.map((x, i) => h('li', { key: i }, x))) : null,
    h('div', { class: 'small' }, t('Nicht in der Sicherung: Modelldatei des eingebauten Embedding-Modells, Zugriff auf Zotero, Zotero-Plugin. Die Einrichtung zeigt, was noch fehlt.')),
    rep.safety_copy ? h('div', { class: 'small muted' }, t('Rückgängig: die Sicherheitskopie unten importieren.')) : null),
  h('div', { class: 'notice-actions' },
    btn(t('Einrichtung öffnen'), { size: 'sm', icon: 'check', onClick: goSetup }),
    btn(t('OK'), { size: 'sm', kind: 'ghost', onClick: async () => { await api.del('/api/backup/report').catch(() => {}); reload(); } })));
}

export function dataBackupCard(goSetup) {
  const s = st();
  const cfg = state.settings && state.settings.backup;
  if (!cfg) return null;
  if (s.data === undefined) load();
  const b = s.data;
  const busy = !!s.job;
  const setFolder = async folder => {
    const v = (folder || '').trim();
    if (!v) { await saveSettings({ backup: { folder: '' } }); s.draft = undefined; reload(); return; }
    let r;
    try { r = await run(() => api.post('/api/backup/check', { folder: v })); } catch { return; }
    await saveSettings({ backup: { folder: r.folder } });
    s.draft = undefined;
    reload();
  };
  const choose = async () => { const p = await api.chooseFolder(cfg.folder); if (p) await setFolder(p); };
  const draft = s.draft !== undefined ? s.draft : cfg.folder;
  const j = s.jobState;
  const pend = b && b.pending_import;
  return card(t('Sicherung'), 'download', h('div', { class: 'stack' },
    h('p', { class: 'muted small' }, t('Packt Index, Projekte, Chats, Forschungsstände, Recherchen, Kostenverlauf, Einstellungen und eigene Zitierstile in eine ZIP-Datei – z. B. in switchdrive, OneDrive oder auf einen USB-Stick. Es bleiben die zwei neuesten. Eine solche Datei lässt sich auf einem neuen Rechner direkt importieren. API-Schlüssel gehören nicht dazu; sie bleiben im Schlüsselspeicher des Betriebssystems.')),
    b && b.import_report ? reportNotice(b.import_report, goSetup) : null,
    pend ? notice('info', h('span', null, h('b', null, t('Import bereit: {n}', { n: pend.name || '' })), ' ',
      b.can_restart ? t('Er wird beim Neustart übernommen.') : t('Zotivity beenden und neu starten – beim Start wird er übernommen.')),
    h('div', { class: 'notice-actions' },
      b.can_restart ? btn(t('Jetzt neu starten'), { size: 'sm', kind: 'primary', icon: 'refresh', onClick: restartNow }) : null,
      btn(t('Verwerfen'), { size: 'sm', kind: 'ghost', onClick: async () => { await run(() => api.del('/api/backup/import')).catch(() => {}); reload(); } }))) : null,
    field(t('Ordner'), h('div', { class: 'row' },
      h('div', { class: 'grow' }, textInput({ value: draft, label: t('Ordner für die Sicherung'), placeholder: t('kein Ordner – Sicherung aus'),
        onInput: v => { s.draft = v; }, onChange: v => setFolder(v), onKeyDown: e => { if (e.key === 'Enter') setFolder(e.target.value); } })),
      api.isDesktop() ? btn(t('Wählen …'), { size: 'sm', icon: 'folder', onClick: choose }) : null,
      cfg.folder ? iconBtn('x', t('Keine Sicherung in einen Ordner'), () => setFolder('')) : null)),
    cfg.folder ? field(t('Automatisch'), select({ value: String(cfg.every_hours), label: t('Automatisch sichern'), onChange: v => saveSettings({ backup: { every_hours: Number(v) } }),
      options: [{ value: '24', label: t('täglich (nach Indexierläufen und beim Start)') }, { value: '168', label: t('wöchentlich') },
        { value: '0', label: t('nur von Hand') }].concat(['24', '168', '0'].includes(String(cfg.every_hours)) ? [] : [{ value: String(cfg.every_hours), label: t('alle {n} Stunden', { n: cfg.every_hours }) }]) })) : null,
    b && b.error ? notice('warning', t('Letzte Sicherung fehlgeschlagen: {e}', { e: b.error })) : null,
    cfg.folder && b && b.free != null ? h('p', { class: 'small' }, [
      b.last_bytes ? t('Letzte Sicherung: {s}', { s: fmtBytes(b.last_bytes) }) : null,
      t('frei im Ordner: {s}', { s: fmtBytes(b.free) }),
      t('nächste etwa {s} (ungepackt)', { s: fmtBytes(b.expected) }),
    ].filter(Boolean).join(' · ')) : null,
    cfg.folder && b && b.space_ok === false ? notice('warning', t('Zu wenig Platz für die nächste Sicherung: Braucht etwa {n}, frei sind {f}. Automatische Sicherungen werden übersprungen.', { n: fmtBytes(b.need), f: fmtBytes(b.free) })) : null,
    cfg.folder && b && b.cloud ? h('p', { class: 'muted small' }, t('Der Ordner liegt in einem Cloud-Ordner: Die Sicherung enthält Volltextabschnitte, Chats und Forschungsstände. Zotivity prüft den Platz auf der Festplatte, nicht das Kontingent in der Cloud.')) : null,
    cfg.folder && b ? (b.backups && b.backups.length ? h('div', { class: 'stack-sm' }, b.backups.map(x => h('div', { key: x.name, class: 'row small' },
      icon(x.kind === 'zip' ? 'file' : 'folder', 13), h('span', { class: 'grow', title: x.path }, fmtDateTime(x.created_at)), h('span', { class: 'muted' }, fmtBytes(x.bytes)),
      btn(t('Importieren …'), { size: 'sm', kind: 'ghost', disabled: busy, onClick: () => importBackup(x.path) }))))
      : h('p', { class: 'muted small' }, t('In diesem Ordner liegt noch keine Sicherung.'))) : null,
    j ? h('div', { class: 'stack-sm' }, progress(j.done, j.total, [j.phase, j.message].filter(Boolean).join(' – ')),
      btn(t('Abbrechen'), { size: 'sm', kind: 'ghost', icon: 'x', onClick: () => api.post(`/api/jobs/${j.id}/cancel`).catch(() => {}) })) : null,
    h('div', { class: 'row wrap' },
      cfg.folder ? btn(t('Jetzt sichern'), { size: 'sm', kind: 'primary', icon: 'download', busy, disabled: busy || !!pend, why: pend ? t('Ein Import wartet auf den Neustart.') : null, onClick: backupNow }) : null,
      btn(t('Sicherung importieren …'), { size: 'sm', icon: 'upload', disabled: busy, onClick: () => importBackup() }),
      cfg.folder && api.isDesktop() ? btn(t('Ordner öffnen'), { size: 'sm', kind: 'ghost', icon: 'folder', onClick: () => api.revealPath(cfg.folder) }) : null),
    b && b.safety_copies && b.safety_copies.length ? h('div', { class: 'stack-sm' },
      h('div', { class: 'small muted' }, t('Sicherheitskopie vor dem letzten Import (im Datenordner; wird nach einer Woche mit der nächsten Sicherung gelöscht):')),
      b.safety_copies.map(x => h('div', { key: x.name, class: 'row small' }, icon('file', 13), h('span', { class: 'grow', title: x.path }, fmtDateTime(x.created_at)), h('span', { class: 'muted' }, fmtBytes(x.bytes)),
        btn(t('Importieren …'), { size: 'sm', kind: 'ghost', disabled: busy, title: t('Macht den Import rückgängig'), onClick: () => importBackup(x.path) })))) : null));
}

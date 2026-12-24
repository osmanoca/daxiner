// Daxînera Mamoste — pêveka Chrome: daxistinan digire û dişîne bernameya Daxînera Mamoste (127.0.0.1:47321).
// Eger Daxînera Mamoste ne vekirî be, Chrome wek her car bi xwe dadixe.
const API = 'http://127.0.0.1:47321';
const DEF = { on: true, minMB: 0 };

const cfg = () => chrome.storage.local.get(DEF);

async function alive() {
  try {
    const c = new AbortController(); const t = setTimeout(() => c.abort(), 900);
    const r = await fetch(API + '/ping', { signal: c.signal }); clearTimeout(t);
    return r.ok && (await r.json()).app === 'Daxiner';
  } catch (e) { return false; }
}

async function cookieFor(url) {
  try {
    const cs = await chrome.cookies.getAll({ url });
    return cs.map(c => c.name + '=' + c.value).join('; ');
  } catch (e) { return ''; }
}

async function send(url, filename, referrer, size, ask = true) {
  const body = { url, filename: filename || '', referrer: referrer || '', size: size || -1, cookie: await cookieFor(url), ask };
  const r = await fetch(API + '/add', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  return r.ok;
}

const base = p => (p || '').split(/[\\/]/).pop();

chrome.downloads.onCreated.addListener(async item => {
  const c = await cfg();
  const url = item.finalUrl || item.url || '';
  if (!c.on || !/^https?:\/\//i.test(url) || item.byExtensionId === chrome.runtime.id) return;
  if (item.state !== 'in_progress') return;
  if (c.minMB > 0 && item.totalBytes > 0 && item.totalBytes < c.minMB * 1048576) return;   // pelên biçûk bila Chrome daxe
  if (!(await alive())) { flag('!', '#c62828', 'Daxînera Mamoste ne vekirî ye: Chrome bi xwe dadixe.'); return; }
  try {
    await chrome.downloads.cancel(item.id);
    await chrome.downloads.erase({ id: item.id });
    const ok = await send(url, base(item.filename), item.referrer, item.totalBytes);
    if (ok) flag('✓', '#2e7d32', 'Hate şandin Daxînera Mamoste', 3000);
    else chrome.downloads.download({ url });           // nehat şandin: dîsa bi Chrome
  } catch (e) {
    chrome.downloads.download({ url });
  }
});

function flag(text, color, title, clearMs) {
  chrome.action.setBadgeText({ text });
  chrome.action.setBadgeBackgroundColor({ color });
  chrome.action.setTitle({ title: 'Daxînera Mamoste — ' + title });
  if (clearMs) setTimeout(() => { chrome.action.setBadgeText({ text: '' }); chrome.action.setTitle({ title: 'Daxînera Mamoste' }); }, clearMs);
}

// bişkoka rastê ya mişkê: "Bi Daxînera Mamoste daxe"
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({ id: 'dax-link', title: '⬇ Bi Daxînera Mamoste daxe', contexts: ['link', 'video', 'audio', 'image'] });
});
chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  const url = info.linkUrl || info.srcUrl;
  if (!url || !/^https?:\/\//i.test(url)) return;
  if (!(await alive())) { flag('!', '#c62828', 'Pêşî Daxînera Mamoste veke.'); return; }
  await send(url, '', tab && tab.url, -1);
});

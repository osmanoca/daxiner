// Daxînera Mamoste — pêveka Chrome: daxistinan digire û dişîne bernameya Daxînera Mamoste (127.0.0.1:47321).
// Eger Daxînera Mamoste ne vekirî be, Chrome wek her car bi xwe dadixe.
const API = 'http://127.0.0.1:47321';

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
  const url = item.finalUrl || item.url || '';
  if (!/^https?:\/\//i.test(url) || item.byExtensionId === chrome.runtime.id) return;
  if (item.state !== 'in_progress') return;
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

function flag(text, color, title, clearMs = 10000) {
  chrome.action.setBadgeText({ text });
  chrome.action.setBadgeBackgroundColor({ color });
  chrome.action.setTitle({ title: 'Daxînera Mamoste — ' + title });
  if (clearMs) setTimeout(() => { chrome.action.setBadgeText({ text: '' }); chrome.action.setTitle({ title: 'Daxînera Mamoste' }); }, clearMs);
}

// rûpela vîdeo, playlist an kanaleke YouTube/TikTokê? (heman rêzik di video.py de jî: is_video)
function isVideo(url) {
  let u;
  try { u = new URL(url); } catch (e) { return false; }
  const h = u.hostname;
  if (h === 'youtu.be') return u.pathname.length > 1;
  if (h === 'youtube.com' || h.endsWith('.youtube.com'))
    return u.searchParams.has('v') || u.searchParams.has('list') || /^\/(@[^/]+|(channel|c|user|shorts|live|embed)\/[^/]+)/.test(u.pathname);
  if (h === 'vm.tiktok.com' || h === 'vt.tiktok.com') return u.pathname.length > 1;
  if (h === 'tiktok.com' || h.endsWith('.tiktok.com')) return /^\/(@[^/]+|t\/[^/]+)/.test(u.pathname);
  return false;
}

async function sendPage(url, referrer) {
  if (!(await alive())) { flag('!', '#c62828', 'Pêşî Daxînera Mamoste veke.'); return 'closed'; }
  try {
    if (await send(url, '', referrer, -1)) { flag('✓', '#2e7d32', 'Hate şandin Daxînera Mamoste', 3000); return 'ok'; }
  } catch (e) { /* li jêr */ }
  flag('!', '#c62828', 'Nehat şandin.');
  return 'no';
}

// Di rûpelê de dixebite (executeScript): hemû wêne an hemû lînk. Divê bi serê xwe be, tiştekî ji derve bi kar nayne.
function collect(kind) {
  const out = new Map();
  const abs = u => { try { const x = new URL(u, document.baseURI); return /^https?:$/.test(x.protocol) ? x.href : ''; } catch (e) { return ''; } };
  const put = (u, name, w, h) => { u = u && abs(u); if (u && !out.has(u)) out.set(u, { url: u, name: (name || '').trim().replace(/\s+/g, ' ').slice(0, 200), w: w || 0, h: h || 0 }); };
  if (kind === 'links') {
    const here = location.href.split('#')[0];
    for (const a of document.querySelectorAll('a[href], area[href]')) {
      const u = abs(a.getAttribute('href')).split('#')[0];
      if (u && u !== here) put(u, a.innerText || a.title || a.getAttribute('aria-label'));
    }
    return [...out.values()];
  }
  const IMG = /\.(jpe?g|png|gif|webp|avif|bmp|svg|tiff?)$/i;
  const isImg = u => { try { return IMG.test(new URL(u, document.baseURI).pathname); } catch (e) { return false; } };
  const biggest = set => {                                   // srcset: ya herî mezin
    let best = '', n = -1;
    for (const m of (set || '').matchAll(/(\S+?)(?:\s+([\d.]+)[wx])?\s*(?:,\s+|,?$)/g)) if (m[1] && (+m[2] || 0) > n) { best = m[1]; n = +m[2] || 0; }
    return best;
  };
  for (const i of document.images) {
    if (i.complete && i.naturalWidth && i.naturalWidth <= 48 && i.naturalHeight <= 48) continue;      // îkon
    const a = i.closest('a[href]');
    if (a && isImg(a.href)) { put(a.href, i.alt); continue; }                                            // wêneya mezin li pişt ya biçûk
    const set = biggest(i.getAttribute('srcset') || i.dataset.srcset || i.dataset.lazySrcset);
    const u = set || i.dataset.src || i.dataset.lazySrc || i.dataset.original || i.currentSrc || i.src;
    const same = u && abs(u) === (i.currentSrc || i.src);
    put(u, i.alt, same ? i.naturalWidth : 0, same ? i.naturalHeight : 0);
  }
  for (const a of document.querySelectorAll('a[href]')) if (isImg(a.href)) put(a.href, a.innerText);
  for (const e of document.querySelectorAll('[style*="background"]')) {
    const m = /url\(["']?([^"')]+)/.exec(e.style.backgroundImage || '');
    if (m) put(m[1], e.title);
  }
  return [...out.values()];
}

async function sendAll(kind, tab) {
  if (!(await alive())) { flag('!', '#c62828', 'Pêşî Daxînera Mamoste veke.'); return 'closed'; }
  try {
    const res = await chrome.scripting.executeScript({ target: { tabId: tab.id, allFrames: true }, func: collect, args: [kind] });
    const seen = new Set(), items = [];
    for (const r of res) for (const x of r.result || []) if (!seen.has(x.url)) { seen.add(x.url); items.push(x); }
    if (!items.length) { flag('0', '#66737c', kind === 'images' ? 'Di vê rûpelê de wêne tune ne.' : 'Di vê rûpelê de lînk tune ne.'); return 'empty'; }
    // cookie tenê yên malpera rûpelê ne; Daxîner wan tenê ji heman malperê re dişîne
    const body = { kind, page: tab.url, title: tab.title || '', items: items.slice(0, 5000), cookie: await cookieFor(tab.url) };
    const r = await fetch(API + '/list', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    if (r.ok) { flag('✓', '#2e7d32', 'Hate şandin Daxînera Mamoste', 3000); return 'ok'; }
    flag('!', '#c62828', 'Nehat şandin: Daxînera Mamoste nû bike.');
    return 'old';
  } catch (e) { flag('!', '#c62828', 'Chrome nahêle ev rûpel were xwendin.'); return 'blocked'; }
}

// bişkoka rastê ya mişkê: li ser lînk/vîdeo/wêne li her derê; li ser rûpelê bi xwe tenê li YouTube û TikTokê
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.removeAll(() => {
    chrome.contextMenus.create({ id: 'dax-link', title: '⬇ Bi Daxînera Mamoste daxe', contexts: ['link', 'video', 'audio', 'image'] });
    chrome.contextMenus.create({ id: 'dax-page', title: '⬇ Vê vîdeoyê an lîsteyê bi Daxînera Mamoste daxe', contexts: ['page', 'selection'],
      documentUrlPatterns: ['*://*.youtube.com/*', '*://youtu.be/*', '*://*.tiktok.com/*'] });
    const web = { contexts: ['page', 'selection'], documentUrlPatterns: ['http://*/*', 'https://*/*'] };
    chrome.contextMenus.create({ id: 'dax-images', title: '🖼 Hemû wêneyên vê rûpelê daxe', ...web });
    chrome.contextMenus.create({ id: 'dax-links', title: '🔗 Hemû lînkên vê rûpelê daxe', ...web });
  });
});
chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId === 'dax-images' || info.menuItemId === 'dax-links') { await sendAll(info.menuItemId.slice(4), tab); return; }
  const page = (tab && tab.url) || info.pageUrl || '';
  let url = info.menuItemId === 'dax-page' ? page : (info.linkUrl || info.srcUrl || '');
  if (!info.linkUrl && isVideo(page) && info.mediaType !== 'image') url = page;     // vîdeoya YouTubeyê "blob:" e: rûpelê bişîne
  if (!/^https?:\/\//i.test(url)) return;
  if (info.menuItemId === 'dax-page' && !isVideo(url)) { flag('!', '#c62828', 'Pêşî vîdeoyek, playlistek an kanalekê veke.', 5000); return; }
  await sendPage(url, page);
});

// ji paceya pêvekê (popup.js)
chrome.runtime.onMessage.addListener((m, sender, reply) => {
  if (m.type === 'isVideo') { reply(isVideo(m.url)); return false; }
  if (m.type === 'list') { sendAll(m.kind, m.tab).then(reply); return true; }
  if (m.type === 'page') { sendPage(m.url, m.url).then(reply); return true; }
  return false;
});

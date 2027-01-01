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
  if (!(await alive())) { flag('!', '#c62828', 'Daxînera Mamoste ne vekirî ye: gerok bi xwe dadixe.'); return; }
  try {
    await chrome.downloads.cancel(item.id);
  } catch (e) { return; }                              // Firefox: pelê biçûk jixwe qediyaye, bila bimîne
  try {
    await chrome.downloads.erase({ id: item.id });
    if (await send(url, base(item.filename), item.referrer, item.totalBytes)) { flag('✓', '#2e7d32', 'Hate şandin Daxînera Mamoste', 3000); return; }
  } catch (e) { /* li jêr */ }
  chrome.downloads.download({ url });                  // nehat şandin: dîsa bi gerokê
});

function flag(text, color, title, clearMs = 10000) {
  chrome.action.setBadgeText({ text });
  chrome.action.setBadgeBackgroundColor({ color });
  chrome.action.setTitle({ title: 'Daxînera Mamoste — ' + title });
  if (clearMs) setTimeout(() => { chrome.action.setBadgeText({ text: '' }); chrome.action.setTitle({ title: 'Daxînera Mamoste' }); }, clearMs);
}

// rûpela vîdeo, playlist an kanaleke YouTube/TikTokê, an vîdeoyeke Facebook/Instagramê? (heman rêzik di video.py de jî: is_video)
function isVideo(url) {
  let u;
  try { u = new URL(url); } catch (e) { return false; }
  const h = u.hostname;
  if (h === 'youtu.be') return u.pathname.length > 1;
  if (h === 'youtube.com' || h.endsWith('.youtube.com'))
    return u.searchParams.has('v') || u.searchParams.has('list') || /^\/(@[^/]+|(channel|c|user|shorts|live|embed)\/[^/]+)/.test(u.pathname);
  if (h === 'vm.tiktok.com' || h === 'vt.tiktok.com') return u.pathname.length > 1;
  if (h === 'tiktok.com' || h.endsWith('.tiktok.com')) return /^\/(@[^/]+|t\/[^/]+)/.test(u.pathname);
  if (h === 'fb.watch') return u.pathname.length > 1;
  if (h === 'facebook.com' || h.endsWith('.facebook.com'))
    return (/^\/(watch|video\.php|story\.php|permalink\.php)\/?/.test(u.pathname) && /[?&](v|story_fbid)=\w/.test(u.search)) ||
      /^\/(reel\/\d|share\/[vr]\/\w|[^/]+\/videos\/(.+\/)?\d|[^/]+\/posts\/\w|groups\/[^/]+\/(posts|permalink)\/\d)/.test(u.pathname);
  if (h === 'instagram.com' || h.endsWith('.instagram.com'))
    return /^\/([^/]+\/)?(p|reels?|tv)\/(?!audio\/)[\w-]{5,}/.test(u.pathname) || /^\/share\/((p|reel)\/)?[\w-]{5,}/.test(u.pathname);
  return false;
}

// "Malperê daxe…": Daxîner dipirse: peldank, rûpel an hemû malper (bê cookie)
async function sendSite(url) {
  if (!(await alive())) { flag('!', '#c62828', 'Pêşî Daxînera Mamoste veke.'); return 'closed'; }
  try {
    const r = await fetch(API + '/add', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url, site: true }) });
    if (r.ok) { flag('✓', '#2e7d32', 'Hate şandin Daxînera Mamoste', 3000); return 'ok'; }
  } catch (e) { /* li jêr */ }
  flag('!', '#c62828', 'Nehat şandin. Daxînera Mamoste nû bike.');
  return 'old';
}

async function sendPage(url, referrer) {
  if (!(await alive())) { flag('!', '#c62828', 'Pêşî Daxînera Mamoste veke.'); return 'closed'; }
  try {
    if (await send(url, '', referrer, -1)) { flag('✓', '#2e7d32', 'Hate şandin Daxînera Mamoste', 3000); return 'ok'; }
  } catch (e) { /* li jêr */ }
  flag('!', '#c62828', 'Nehat şandin.');
  return 'no';
}

// cureyên pelan ji bo her beşê ya menuyê
const TYPES = {
  images: 'jpg jpeg jpe jfif png gif webp svg svgz bmp tif tiff ico avif heic heif jxl psd raw cr2 nef dng',
  docs: 'html htm mht mhtml pdf doc docx docm dot dotx odt rtf txt md log tex xls xlsx xlsm ods csv tsv ppt pptx pps ppsx odp epub mobi azw azw3 djvu fb2 chm xps xml json yaml yml',
  archives: 'zip zipx rar 7z tar gz tgz bz2 tbz2 xz txz zst lz lzma iso cab arj',
  audio: 'mp3 wav flac m4a m4b aac ogg oga opus wma aiff aif amr ape mid midi mka ac3',
  video: 'mp4 mkv avi mov webm wmv flv m4v 3gp mpg mpeg ts m2ts vob ogv',
  other: 'exe msi msix apk xapk aab appx dmg pkg deb rpm appimage jar bin img torrent srt vtt ass sub ttf otf woff woff2 eot ai eps cdr sketch fig dwg dxf stl obj sql db sqlite iss reg',
};
const KINDS = [
  ['all', '⬇ Her tiştî daxe'],
  ['images', '🖼 Hemû wêneyan daxe'],
  ['docs', '📄 Hemû belgeyan daxe (html, pdf, docx, txt…)'],
  ['archives', '🗜 Hemû zip û rar daxe'],
  ['audio', '🎵 Hemû dengan daxe (mp3, wav…)'],
  ['video', '🎬 Hemû vîdeoyan daxe (mp4, mkv…)'],
  ['other', '📦 Tiştên din daxe (exe, apk, torrent…)'],
];

// Di rûpelê de dixebite (executeScript): pelên beşekê kom dike. Divê bi serê xwe be, tiştekî ji derve bi kar nayne.
function collect(kind, types) {
  const out = new Map(), group = {};
  for (const g in types) for (const e of types[g].split(' ')) group[e] = g;
  const abs = u => { try { const x = new URL(u, document.baseURI); x.hash = ''; return /^https?:$/.test(x.protocol) ? x.href : ''; } catch (e) { return ''; } };
  const last = p => { try { return decodeURIComponent(p.split('/').pop()); } catch (e) { return p.split('/').pop(); } };
  const ext = n => { const m = /[^.]\.([a-z0-9]{1,8})$/i.exec(n); return m ? group[m[1].toLowerCase()] : undefined; };
  // [beş, navê pelî]; "page" = rûpeleke asayî
  const what = (u, dl) => {
    const x = new URL(u), n = last(x.pathname);
    if (dl && ext(dl)) return [ext(dl), dl];
    if (ext(n) && !/^[^.]+:/.test(n)) return [ext(n), ''];                      // "File:x.jpg" (Wikipedia) rûpel e
    const vals = []; x.searchParams.forEach(v => vals.push(v));                    // Firefox: values() di rûpelê de nayê gerandin
    for (const v of vals) { const q = last(v); if (!/\s/.test(q) && ext(q) && !ext(n)) return [ext(q), q]; }
    return [dl === null ? 'page' : 'other', dl || ''];
  };
  const put = (u, g, name, file, w, h) => {
    if (!u || (kind !== 'all' && g !== kind)) return;
    if (!out.has(u)) out.set(u, { url: u, g, name: (name || '').trim().replace(/\s+/g, ' ').slice(0, 200), file: (file || '').slice(0, 200), w: w || 0, h: h || 0 });
  };
  const biggest = set => {                                   // srcset: ya herî mezin
    let best = '', n = -1;
    for (const m of (set || '').matchAll(/(\S+?)(?:\s+([\d.]+)[wx])?\s*(?:,\s+|,?$)/g)) if (m[1] && (+m[2] || 0) > n) { best = m[1]; n = +m[2] || 0; }
    return best;
  };
  const isImg = u => u && what(u, null)[0] === 'images';
  for (const i of document.images) {
    if (i.complete && i.naturalWidth && i.naturalWidth <= 48 && i.naturalHeight <= 48) continue;      // îkon
    const a = i.closest('a[href]'), big = a && abs(a.href);
    if (isImg(big)) { put(big, 'images', i.alt); continue; }                                             // wêneya mezin li pişt ya biçûk
    const u = abs(biggest(i.getAttribute('srcset') || i.dataset.srcset || i.dataset.lazySrcset) || i.dataset.src || i.dataset.lazySrc || i.dataset.original || i.currentSrc || i.src);
    const same = u && u === abs(i.currentSrc || i.src);
    put(u, 'images', i.alt, '', same ? i.naturalWidth : 0, same ? i.naturalHeight : 0);
  }
  for (const e of document.querySelectorAll('[style*="background"]')) {
    const m = /url\(["']?([^"')]+)/.exec(e.style.backgroundImage || '');
    if (m) put(abs(m[1]), 'images', e.title);
  }
  for (const m of document.querySelectorAll('audio, video')) {
    const g = m.localName;
    for (const x of [m, ...m.querySelectorAll('source')]) if (x.src) put(abs(x.src), g, m.title || m.getAttribute('aria-label'));
  }
  for (const e of document.querySelectorAll('embed[src], object[data], iframe[src]')) {
    const u = abs(e.getAttribute('src') || e.getAttribute('data'));
    if (u) { const [g, f] = what(u, null); if (g !== 'page' && !/\.html?$/i.test(new URL(u).pathname)) put(u, g, e.title, f); }
  }
  const here = abs(location.href);
  for (const a of document.querySelectorAll('a[href], area[href]')) {
    const u = abs(a.getAttribute('href'));
    if (!u || u === here) continue;
    const [g, f] = what(u, a.hasAttribute('download') ? a.getAttribute('download') : null);
    put(u, g, a.innerText || a.title || a.getAttribute('aria-label'), f);
  }
  return [...out.values()].sort((a, b) => (a.g === 'page') - (b.g === 'page'));      // rûpelên asayî li dawiyê
}

async function sendAll(kind, tab) {
  if (!(await alive())) { flag('!', '#c62828', 'Pêşî Daxînera Mamoste veke.'); return 'closed'; }
  try {
    const res = await chrome.scripting.executeScript({ target: { tabId: tab.id, allFrames: true }, func: collect, args: [kind, TYPES] });
    if (!res.some(r => r.result)) throw new Error('collect');
    const seen = new Set(), items = [];
    for (const r of res) for (const x of r.result || []) if (!seen.has(x.url)) { seen.add(x.url); items.push(x); }
    if (!items.length) { flag('0', '#66737c', 'Di vê rûpelê de tiştekî wisa tune ye.'); return 'empty'; }
    // cookie tenê yên malpera rûpelê ne; Daxîner wan tenê ji heman malperê re dişîne
    const body = { kind, page: tab.url, title: tab.title || '', items: items.slice(0, 5000), cookie: await cookieFor(tab.url) };
    const r = await fetch(API + '/list', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    if (r.ok) { flag('✓', '#2e7d32', 'Hate şandin Daxînera Mamoste', 3000); return 'ok'; }
    flag('!', '#c62828', 'Nehat şandin: Daxînera Mamoste nû bike.');
    return 'old';
  } catch (e) { flag('!', '#c62828', 'Ev rûpel nayê xwendin.'); return 'blocked'; }
}

// bişkoka rastê ya mişkê, li her derê rûpelê: pêşî tiştê ku li ser hatiye tikandin, paşê heft beş
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.removeAll(() => {
    const add = o => chrome.contextMenus.create({ documentUrlPatterns: ['http://*/*', 'https://*/*'], ...o });
    const here = ['link', 'video', 'audio', 'image'], video = ['*://*.youtube.com/*', '*://youtu.be/*', '*://*.tiktok.com/*',
      '*://*.facebook.com/*', '*://fb.watch/*', '*://*.instagram.com/*'];
    add({ id: 'dax-link', title: '⬇ Tenê vê daxe', contexts: here });
    add({ id: 'dax-page', title: '⬇ Vê vîdeoyê an lîsteyê daxe', contexts: ['page', 'frame', 'selection'], documentUrlPatterns: video });
    add({ id: 'sep1', type: 'separator', contexts: here });
    add({ id: 'sep2', type: 'separator', contexts: ['page', 'frame', 'selection'], documentUrlPatterns: video });
    for (const [k, title] of KINDS) add({ id: 'all-' + k, title, contexts: ['page', 'frame', 'selection', ...here] });
    add({ id: 'sep3', type: 'separator', contexts: ['page', 'frame', 'selection', ...here] });
    add({ id: 'site', title: '🌐 Malperê daxe…', contexts: ['page', 'frame', 'selection', ...here] });
  });
});
chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId.startsWith('all-')) { await sendAll(info.menuItemId.slice(4), tab); return; }
  const page = (tab && tab.url) || info.pageUrl || '';
  if (info.menuItemId === 'site') { await sendSite(page); return; }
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
  if (m.type === 'site') { sendSite(m.url).then(reply); return true; }
  if (m.type === 'page') { sendPage(m.url, m.url).then(reply); return true; }
  return false;
});

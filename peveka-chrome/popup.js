const $ = id => document.getElementById(id);

// kar: daxistin ji vê rûpelê
const WHY = {
  closed: 'Pêşî Daxînera Mamoste veke.',
  empty: 'Di vê rûpelê de tiştekî wisa tune ye.',
  old: 'Nehat şandin: Daxînera Mamoste nû bike.',
  blocked: 'Ev rûpel nayê xwendin.',
};
const KINDS = ['all', 'images', 'docs', 'archives', 'audio', 'video', 'other'];
const buttons = [$('dax'), $('site'), ...KINDS.map($)];
let up = false, web = false;
const refresh = () => buttons.forEach(b => { b.disabled = !up || !web; });
const say = t => { $('msg').textContent = t; $('msg').hidden = !t; };
refresh();

async function run(message) {
  say('');
  buttons.forEach(b => { b.disabled = true; });
  const r = await chrome.runtime.sendMessage(message);
  if (r === 'ok') { window.close(); return; }
  say(WHY[r] || 'Nehat şandin, dîsa biceribîne.');
  refresh();
}

chrome.tabs.query({ active: true, currentWindow: true }).then(async ([tab]) => {
  const url = (tab && tab.url) || '';
  web = /^https?:/i.test(url);
  if (!web) say('Ev rûpela gerokê bi xwe ye. Malperekê veke.');
  refresh();
  if (!web) return;
  $('dax').hidden = !(await chrome.runtime.sendMessage({ type: 'isVideo', url }));
  $('site').onclick = () => run({ type: 'site', url });
  $('dax').onclick = () => run({ type: 'page', url });
  for (const kind of KINDS) $(kind).onclick = () => run({ type: 'list', kind, tab: { id: tab.id, url, title: tab.title } });
});

fetch('http://127.0.0.1:47321/ping').then(r => r.json()).then(() => {
  up = true;
  $('st').textContent = 'Girêdayî ye';
  $('st').className = 'ok';
  chrome.action.setBadgeText({ text: '' });
}).catch(() => {
  $('st').textContent = 'Daxînera Mamoste ne vekirî ye. Wê veke, paşê dîsa li vir bitikîne.';
  $('st').className = 'no';
}).finally(refresh);

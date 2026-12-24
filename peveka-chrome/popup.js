const $ = id => document.getElementById(id);
chrome.storage.local.get({ on: true, minMB: 0 }).then(c => { $('on').checked = c.on; $('min').value = c.minMB; });
$('on').onchange = () => chrome.storage.local.set({ on: $('on').checked });
$('min').onchange = () => chrome.storage.local.set({ minMB: Math.max(0, +$('min').value || 0) });
fetch('http://127.0.0.1:47321/ping').then(r => r.json()).then(j => {
  $('st').textContent = '✓ Bi Daxînera Mamoste ve girêdayî ye (' + j.ver + ')'; $('st').className = 'st ok';
  chrome.action.setBadgeText({ text: '' });
}).catch(() => { $('st').textContent = '✗ Daxînera Mamoste ne vekirî ye'; $('st').className = 'st no'; });

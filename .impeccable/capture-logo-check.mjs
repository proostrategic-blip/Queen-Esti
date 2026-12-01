import fs from 'node:fs/promises';

const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
let targets;
for (let i = 0; i < 50; i++) {
  try { targets = await (await fetch('http://127.0.0.1:9225/json')).json(); if (targets.length) break; } catch {}
  await delay(200);
}
const target = targets?.find(item => item.type === 'page');
if (!target) throw new Error('Chrome debugging target not found.');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
let serial = 0;
const waiting = new Map();
ws.onmessage = event => { const data = JSON.parse(event.data); if (waiting.has(data.id)) { waiting.get(data.id)(data); waiting.delete(data.id); } };
const command = (method, params = {}) => new Promise(resolve => { const id = ++serial; waiting.set(id, resolve); ws.send(JSON.stringify({ id, method, params })); });
const evaluate = async expression => (await command('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })).result.result.value;
await command('Page.enable'); await command('Runtime.enable');
await command('Page.navigate', { url: 'http://127.0.0.1:3000/' }); await delay(1200);
await evaluate("document.querySelector('#adult-entry-choice')?.click(); document.querySelector('#enter-queen-esti')?.click()"); await delay(450);
await evaluate("Promise.all([...document.images].map(img=>{img.loading='eager';return img.decode().catch(()=>null)}))");
const record = async () => JSON.parse(await evaluate("JSON.stringify({heading:document.querySelector('#page-title')?.innerText,kicker:document.querySelector('.hero-eyebrow')?.innerText,logo:document.querySelector('.wordmark img')?.currentSrc,logoBroken:![...document.images].find(i=>i.classList.contains('logo'))?.naturalWidth,overflow:document.documentElement.scrollWidth>innerWidth,width:innerWidth})"));
await command('Emulation.setDeviceMetricsOverride', { width: 1440, height: 1000, screenWidth: 1440, screenHeight: 1000, deviceScaleFactor: 1, mobile: false }); await delay(350);
const desktop = await record();
let shot = await command('Page.captureScreenshot', { format: 'jpeg', quality: 78, fromSurface: true });
await fs.writeFile('D:/Work/Antigravity/Projects/Websites/Queen Esti/.impeccable/screenshots/queen-esti-desktop.jpg', Buffer.from(shot.result.data, 'base64'));
await command('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, screenWidth: 390, screenHeight: 844, deviceScaleFactor: 1, mobile: true }); await delay(350);
const mobile = await record();
shot = await command('Page.captureScreenshot', { format: 'jpeg', quality: 78, fromSurface: true });
await fs.writeFile('D:/Work/Antigravity/Projects/Websites/Queen Esti/.impeccable/screenshots/queen-esti-mobile.jpg', Buffer.from(shot.result.data, 'base64'));
ws.close(); console.log(JSON.stringify({ desktop, mobile }));

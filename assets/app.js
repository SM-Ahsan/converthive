/* ConvertHive engine — every conversion runs locally in the visitor's browser. No uploads. */
(() => {
'use strict';
const D = document;
const $ = (s, r = D) => r.querySelector(s);
const $$ = (s, r = D) => [...r.querySelectorAll(s)];
const BASE = D.documentElement.dataset.base || '';

/* ---------- lazy library loader ---------- */
const LIBSRC = { pdflib: 'pdf-lib.min.js', pdfjs: 'pdf.min.js', jszip: 'jszip.min.js', heic: 'heic2any.min.js', lame: 'lame.min.js', xlsx: 'xlsx.full.min.js', yaml: 'js-yaml.min.js', marked: 'marked.min.js', turndown: 'turndown.js', mammoth: 'mammoth.browser.min.js', qr: 'qrcode.min.js' };
const libs = {};
function lib(k) {
  return libs[k] || (libs[k] = new Promise((res, rej) => {
    const s = D.createElement('script');
    s.src = `${BASE}/vendor/${LIBSRC[k]}`;
    s.onload = res;
    s.onerror = () => { delete libs[k]; rej(new Error('Could not load a required component. Check your connection and try again.')); };
    D.head.appendChild(s);
  }));
}

/* ---------- small helpers ---------- */
const baseName = n => n.replace(/\.[^.]+$/, '');
const extOf = n => ((n.match(/\.([^.]+)$/) || [, ''])[1] || '').toLowerCase();
const toBlob = (c, type, q) => new Promise(r => c.toBlob(r, type, q));
const sleep = ms => new Promise(r => setTimeout(r, ms));
const tick = () => new Promise(r => setTimeout(r, 0));
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
function fmtBytes(b) {
  if (b < 1024) return b + ' B';
  if (b < 1048576) return (b / 1024).toFixed(b < 10240 ? 1 : 0) + ' KB';
  return (b / 1048576).toFixed(b < 10485760 ? 2 : 1) + ' MB';
}
const txt = async it => it.text != null ? it.text : await it.file.text();
const buf = async it => it.file.arrayBuffer();
const mk = (text, name, mime) => ({ blob: new Blob([text], { type: mime + ';charset=utf-8' }), name, text });

function parseRanges(str, n) {
  const out = [];
  (str || '').split(',').map(s => s.trim()).filter(Boolean).forEach(part => {
    const m = part.match(/^(\d*)\s*-\s*(\d*)$/);
    if (m && (m[1] || m[2])) {
      let a = m[1] ? +m[1] : 1, b = m[2] ? +m[2] : n;
      if (a > b) [a, b] = [b, a];
      if (a > n) throw new Error(`Page ${a} does not exist — this PDF has ${n} page${n === 1 ? '' : 's'}.`);
      a = Math.max(1, a); b = Math.min(n, b);
      const r = []; for (let i = a; i <= b; i++) r.push(i - 1); out.push(r);
    } else if (/^\d+$/.test(part)) {
      const p = +part;
      if (p < 1 || p > n) throw new Error(`Page ${p} does not exist — this PDF has ${n} page${n === 1 ? '' : 's'}.`);
      out.push([p - 1]);
    } else throw new Error(`I could not understand "${part}". Try something like 1-3, 5, 8-`);
  });
  return out;
}

/* ---------- CSV / JSON utilities ---------- */
function parseCSV(t, delim) {
  t = t.replace(/^﻿/, '');
  if (!delim || delim === 'auto') {
    const first = t.split(/\r?\n/, 1)[0] || '';
    const c = { ',': 0, ';': 0, '\t': 0, '|': 0 }; let q = false;
    for (const ch of first) { if (ch === '"') q = !q; else if (!q && ch in c) c[ch]++; }
    delim = Object.entries(c).sort((a, b) => b[1] - a[1])[0][0];
    if (!c[delim]) delim = ',';
  } else if (delim === 'tab') delim = '\t';
  const rows = []; let row = [], f = '', q = false;
  for (let i = 0; i < t.length; i++) {
    const ch = t[i];
    if (q) { if (ch === '"') { if (t[i + 1] === '"') { f += '"'; i++; } else q = false; } else f += ch; }
    else if (ch === '"') q = true;
    else if (ch === delim) { row.push(f); f = ''; }
    else if (ch === '\n' || ch === '\r') { if (ch === '\r' && t[i + 1] === '\n') i++; row.push(f); f = ''; rows.push(row); row = []; }
    else f += ch;
  }
  if (f !== '' || row.length) { row.push(f); rows.push(row); }
  return rows.filter(r => !(r.length === 1 && r[0] === ''));
}
function infer(v) {
  if (typeof v !== 'string') return v;
  const s = v.trim();
  if (/^(true|false)$/i.test(s)) return s.toLowerCase() === 'true';
  if (/^-?(0|[1-9]\d*)(\.\d+)?([eE][+-]?\d+)?$/.test(s) && Math.abs(+s) <= Number.MAX_SAFE_INTEGER) return +s;
  return v;
}
function csvEscape(v, d) {
  if (v == null) return '';
  if (typeof v === 'object') v = JSON.stringify(v);
  v = String(v);
  return (v.includes(d) || /["\n\r]/.test(v) || /^\s|\s$/.test(v)) ? '"' + v.replace(/"/g, '""') + '"' : v;
}
function toCSV(rows, delim, bom) {
  const d = delim === 'tab' ? '\t' : (delim || ',');
  return (bom ? '﻿' : '') + rows.map(r => r.map(v => csvEscape(v, d)).join(d)).join('\r\n') + '\r\n';
}
function rowsToObjects(rows, doInfer) {
  if (!rows.length) return [];
  const seen = {};
  const head = rows[0].map((h, i) => {
    let k = (h || '').trim() || `column${i + 1}`;
    if (seen[k]) { seen[k]++; k = `${k}_${seen[k]}`; } else seen[k] = 1;
    return k;
  });
  return rows.slice(1).map(r => { const o = {}; head.forEach((h, i) => { const v = r[i] === undefined ? '' : r[i]; o[h] = doInfer ? infer(v) : v; }); return o; });
}
function parseJSON(text) {
  const t = text.replace(/^﻿/, '').trim();
  if (!t) throw new Error('Nothing to convert yet — paste some JSON or choose a file.');
  try { return JSON.parse(t); } catch (e) {
    const lines = t.split(/\r?\n/).filter(l => l.trim());
    if (lines.length > 1) { try { return lines.map(l => JSON.parse(l)); } catch (_) { /* fall through */ } }
    let msg = e.message, m = msg.match(/position (\d+)/);
    if (m) { const pos = +m[1], before = t.slice(0, pos).split('\n'); msg = `Invalid JSON at line ${before.length}, column ${before[before.length - 1].length + 1}. ${msg.replace(/ in JSON at position \d+.*/, '').replace(/\(line.*\)/, '')}`; }
    throw new Error(msg);
  }
}
function flatten(o, pre = '', out = {}) {
  if (o === null || typeof o !== 'object' || Array.isArray(o)) { out[pre || 'value'] = o; return out; }
  const ks = Object.keys(o);
  if (!ks.length && pre) out[pre] = '';
  ks.forEach(k => {
    const v = o[k], key = pre ? `${pre}.${k}` : k;
    if (v && typeof v === 'object' && !Array.isArray(v)) flatten(v, key, out); else out[key] = v;
  });
  return out;
}
function jsonToRows(data, doFlatten) {
  let arr = Array.isArray(data) ? data : (data && typeof data === 'object' ? [data] : null);
  if (!arr) throw new Error('This JSON is a single value, not a list or object, so there is no table to build.');
  if (arr.length && arr.every(x => Array.isArray(x))) return arr;
  arr = arr.map(x => (x && typeof x === 'object' && !Array.isArray(x)) ? (doFlatten ? flatten(x) : x) : { value: x });
  const keys = []; const set = new Set();
  arr.forEach(o => Object.keys(o).forEach(k => { if (!set.has(k)) { set.add(k); keys.push(k); } }));
  return [keys, ...arr.map(o => keys.map(k => o[k]))];
}

/* ---------- image helpers ---------- */
async function loadImage(file) {
  let f = file;
  const e = extOf(file.name);
  if (e === 'heic' || e === 'heif' || /hei[cf]/i.test(file.type)) {
    await lib('heic');
    const out = await window.heic2any({ blob: file, toType: 'image/png' });
    f = Array.isArray(out) ? out[0] : out;
  }
  const url = URL.createObjectURL(f);
  const img = new Image();
  await new Promise((res, rej) => {
    img.onload = res;
    img.onerror = () => rej(new Error(`Your browser could not read “${file.name}”. It may be damaged or in a format this browser does not support (try Chrome, Edge or Firefox).`));
    img.src = url;
  });
  let w = img.naturalWidth, h = img.naturalHeight;
  if (!w || !h) { w = 1024; h = 1024; }
  return { img, w, h, url, svg: e === 'svg' };
}
function drawCanvas(img, w, h, bg) {
  const c = D.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h));
  const x = c.getContext('2d');
  if (bg) { x.fillStyle = bg; x.fillRect(0, 0, c.width, c.height); }
  x.imageSmoothingQuality = 'high';
  x.drawImage(img, 0, 0, c.width, c.height);
  return c;
}
function fit(w, h, maxW, maxH) {
  let s = 1;
  if (maxW && w > maxW) s = Math.min(s, maxW / w);
  if (maxH && h > maxH) s = Math.min(s, maxH / h);
  return [w * s, h * s];
}
async function encodeCanvas(c, mime, q) {
  const b = await toBlob(c, mime, q);
  if (!b) throw new Error('This image is too large for your browser to process. Try a smaller image.');
  if (b.type !== mime) throw new Error(`Your browser cannot create ${mime.split('/')[1].toUpperCase()} files. Please use Chrome, Edge or Firefox for this conversion.`);
  return b;
}

/* ---------- PDF helpers ---------- */
async function openPdf(file) {
  await lib('pdfjs');
  window.pdfjsLib.GlobalWorkerOptions.workerSrc = `${BASE}/vendor/pdf.worker.min.js`;
  const data = new Uint8Array(await file.arrayBuffer());
  try { return await window.pdfjsLib.getDocument({ data }).promise; }
  catch (e) {
    if (e && e.name === 'PasswordException') throw new Error(`“${file.name}” is password-protected. Remove the password first, then convert it.`);
    throw new Error(`“${file.name}” does not look like a valid PDF file.`);
  }
}
async function loadPdfLib(file) {
  await lib('pdflib');
  try { return await window.PDFLib.PDFDocument.load(await file.arrayBuffer(), { ignoreEncryption: true }); }
  catch (e) { throw new Error(`“${file.name}” could not be opened — it may be damaged or encrypted.`); }
}
async function renderPage(pdf, n, scale, bg) {
  const pg = await pdf.getPage(n);
  let vp = pg.getViewport({ scale });
  const px = vp.width * vp.height, MAX = 24e6;
  if (px > MAX) vp = pg.getViewport({ scale: scale * Math.sqrt(MAX / px) });
  const c = D.createElement('canvas'); c.width = Math.ceil(vp.width); c.height = Math.ceil(vp.height);
  const x = c.getContext('2d');
  if (bg) { x.fillStyle = bg; x.fillRect(0, 0, c.width, c.height); }
  await pg.render({ canvasContext: x, viewport: vp }).promise;
  return c;
}
async function pdfParagraphs(pdf, ctx) {
  const pages = [];
  for (let p = 1; p <= pdf.numPages; p++) {
    ctx.progress((p - 1) / pdf.numPages);
    const pg = await pdf.getPage(p);
    const tc = await pg.getTextContent();
    const lines = []; let cur = null;
    for (const it of tc.items) {
      if (it.str === undefined) continue;
      const y = it.transform[5], h = it.height || Math.abs(it.transform[3]) || 10;
      if (!cur || Math.abs(y - cur.y) > Math.max(2, h * 0.4)) { cur = { y, h, s: '' }; lines.push(cur); }
      cur.s += it.str;
      if (it.hasEOL) cur = null;
    }
    const paras = []; let para = [], prev = null;
    for (const l of lines) {
      const t = l.s.replace(/\s+$/, '');
      if (!t.trim()) { prev = l; continue; }
      if (prev && para.length && (prev.y - l.y) > l.h * 1.7) { paras.push(para); para = []; }
      para.push(t); prev = l;
    }
    if (para.length) paras.push(para);
    pages.push(paras);
  }
  return pages;
}
async function buildDocx(blocks) {
  await lib('jszip');
  const clean = s => String(s).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F￾￿]/g, '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const body = blocks.map(b => b === '\f' ? '<w:p><w:r><w:br w:type="page"/></w:r></w:p>' : `<w:p><w:r><w:t xml:space="preserve">${clean(b)}</w:t></w:r></w:p>`).join('');
  const z = new window.JSZip();
  z.file('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>');
  z.file('_rels/.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>');
  z.file('word/document.xml', `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>${body}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="708" w:footer="708" w:gutter="0"/></w:sectPr></w:body></w:document>`);
  return z.generateAsync({ type: 'blob', mimeType: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', compression: 'DEFLATE' });
}

/* ---------- audio helpers ---------- */
async function decodeAudio(file) {
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) throw new Error('Your browser does not support audio decoding. Please use a recent Chrome, Edge, Firefox or Safari.');
  const ac = new AC();
  try { return await ac.decodeAudioData(await file.arrayBuffer()); }
  catch (e) { throw new Error(`Your browser could not decode the audio in “${file.name}”. The file may be damaged, DRM-protected, or use a codec this browser lacks (Chrome and Edge support the most).`); }
  finally { ac.close && ac.close(); }
}
async function resample(ab, rate) {
  const len = Math.ceil(ab.duration * rate);
  const oc = new (window.OfflineAudioContext || window.webkitOfflineAudioContext)(Math.min(2, ab.numberOfChannels), len, rate);
  const src = oc.createBufferSource(); src.buffer = ab; src.connect(oc.destination); src.start();
  return oc.startRendering();
}
function encodeWav(ab) {
  const ch = Math.min(2, ab.numberOfChannels), n = ab.length, rate = ab.sampleRate;
  const out = new DataView(new ArrayBuffer(44 + n * ch * 2));
  const w = (o, s) => { for (let i = 0; i < s.length; i++) out.setUint8(o + i, s.charCodeAt(i)); };
  w(0, 'RIFF'); out.setUint32(4, 36 + n * ch * 2, true); w(8, 'WAVE'); w(12, 'fmt '); out.setUint32(16, 16, true); out.setUint16(20, 1, true);
  out.setUint16(22, ch, true); out.setUint32(24, rate, true); out.setUint32(28, rate * ch * 2, true); out.setUint16(32, ch * 2, true); out.setUint16(34, 16, true);
  w(36, 'data'); out.setUint32(40, n * ch * 2, true);
  const data = []; for (let c = 0; c < ch; c++) data.push(ab.getChannelData(c));
  let o = 44;
  for (let i = 0; i < n; i++) for (let c = 0; c < ch; c++) { const s = Math.max(-1, Math.min(1, data[c][i])); out.setInt16(o, s < 0 ? s * 0x8000 : s * 0x7FFF, true); o += 2; }
  return new Blob([out], { type: 'audio/wav' });
}
async function encodeMp3(ab, kbps, mono, ctx) {
  await lib('lame');
  if (![32000, 44100, 48000].includes(ab.sampleRate)) ab = await resample(ab, 44100);
  const ch = mono ? 1 : Math.min(2, ab.numberOfChannels);
  const enc = new window.lamejs.Mp3Encoder(ch, ab.sampleRate, kbps);
  const conv = a => { const o = new Int16Array(a.length); for (let i = 0; i < a.length; i++) { const s = Math.max(-1, Math.min(1, a[i])); o[i] = s < 0 ? s * 0x8000 : s * 0x7FFF; } return o; };
  let L = ab.getChannelData(0), R = ab.numberOfChannels > 1 ? ab.getChannelData(1) : L;
  if (mono && ab.numberOfChannels > 1) { const m = new Float32Array(L.length); for (let i = 0; i < m.length; i++) m[i] = (L[i] + R[i]) / 2; L = m; }
  const l16 = conv(L), r16 = ch === 2 ? conv(R) : null;
  const parts = [], blk = 1152 * 20;
  for (let i = 0; i < l16.length; i += blk) {
    const b = ch === 2 ? enc.encodeBuffer(l16.subarray(i, i + blk), r16.subarray(i, i + blk)) : enc.encodeBuffer(l16.subarray(i, i + blk));
    if (b.length) parts.push(new Uint8Array(b));
    if ((i / blk) % 8 === 0) { ctx.progress(i / l16.length); await tick(); }
  }
  const end = enc.flush(); if (end.length) parts.push(new Uint8Array(end));
  return new Blob(parts, { type: 'audio/mpeg' });
}

/* ---------- XML <-> JSON ---------- */
function xmlNode(n, doInfer) {
  const o = {};
  if (n.attributes) for (const a of n.attributes) o['@' + a.name] = a.value;
  let text = '';
  for (const k of n.childNodes) {
    if (k.nodeType === 1) {
      const v = xmlNode(k, doInfer);
      if (k.nodeName in o) { if (!Array.isArray(o[k.nodeName])) o[k.nodeName] = [o[k.nodeName]]; o[k.nodeName].push(v); } else o[k.nodeName] = v;
    } else if (k.nodeType === 3 || k.nodeType === 4) text += k.nodeValue;
  }
  text = text.trim();
  if (!Object.keys(o).length) return text === '' ? null : (doInfer ? infer(text) : text);
  if (text) o['#text'] = doInfer ? infer(text) : text;
  return o;
}
function xmlEsc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function toXml(name, v, ind, pad) {
  const tag = String(name).replace(/[^A-Za-z0-9_.\-]/g, '_').replace(/^([^A-Za-z_])/, '_$1');
  const sp = ind ? pad : '', nl = ind ? '\n' : '';
  if (Array.isArray(v)) return v.map(x => toXml(name, x, ind, pad)).join('');
  if (v === null || v === undefined) return `${sp}<${tag}/>${nl}`;
  if (typeof v !== 'object') return `${sp}<${tag}>${xmlEsc(v)}</${tag}>${nl}`;
  let attrs = '', inner = '', text = '';
  for (const k of Object.keys(v)) {
    if (k[0] === '@') attrs += ` ${k.slice(1)}="${xmlEsc(v[k])}"`;
    else if (k === '#text') text = xmlEsc(v[k]);
    else inner += toXml(k, v[k], ind, pad + (ind ? '  ' : ''));
  }
  if (!inner && !text) return `${sp}<${tag}${attrs}/>${nl}`;
  if (!inner) return `${sp}<${tag}${attrs}>${text}</${tag}>${nl}`;
  return `${sp}<${tag}${attrs}>${text}${nl}${inner}${sp}</${tag}>${nl}`;
}


/* ---------- JPEG size / DPI utilities (exact-size tools) ---------- */
function jpegSetDpi(u8, dpi) {
  if (!dpi) return u8;
  if (u8[2] === 0xFF && u8[3] === 0xE0 && u8[6] === 0x4A && u8[7] === 0x46) {
    const o = new Uint8Array(u8);
    o[13] = 1; o[14] = dpi >> 8; o[15] = dpi & 255; o[16] = dpi >> 8; o[17] = dpi & 255;
    return o;
  }
  const hdr = [0xFF, 0xE0, 0x00, 0x10, 0x4A, 0x46, 0x49, 0x46, 0x00, 0x01, 0x01, 0x01, dpi >> 8, dpi & 255, dpi >> 8, dpi & 255, 0, 0];
  const o = new Uint8Array(u8.length + 18);
  o[0] = 0xFF; o[1] = 0xD8; o.set(hdr, 2); o.set(u8.subarray(2), 20);
  return o;
}
function jpegPad(u8, minBytes) {
  if (!minBytes || u8.length >= minBytes) return { data: u8, padded: false };
  let at = 2;
  if (u8[2] === 0xFF && u8[3] === 0xE0) at = 4 + ((u8[4] << 8) | u8[5]);
  let need = minBytes - u8.length; const parts = [];
  while (need > 0) {
    const data = Math.min(65533, Math.max(0, need - 4));
    const seg = new Uint8Array(4 + data); seg[0] = 0xFF; seg[1] = 0xFE; seg[2] = (data + 2) >> 8; seg[3] = (data + 2) & 255;
    parts.push(seg); need -= seg.length;
  }
  const total = u8.length + parts.reduce((a, b) => a + b.length, 0);
  const o = new Uint8Array(total); o.set(u8.subarray(0, at), 0);
  let k = at; parts.forEach(p => { o.set(p, k); k += p.length; });
  o.set(u8.subarray(at), k);
  return { data: o, padded: true };
}
/* Best-quality JPEG that fits under maxB; pads up to minB; sets DPI. Returns {data, padded} or null if it cannot fit. */
async function jpegFit(canvas, { maxB, minB, dpi }) {
  const enc = async q => new Uint8Array(await (await encodeCanvas(canvas, 'image/jpeg', q)).arrayBuffer());
  const lim = maxB ? maxB - 24 : Infinity;
  let u = await enc(0.95);
  if (u.length > lim) {
    let lo = 0.01, hi = 0.95, best = null;
    for (let i = 0; i < 10; i++) { const q = (lo + hi) / 2; const t = await enc(q); if (t.length <= lim) { best = t; lo = q; } else hi = q; }
    if (!best) { const t = await enc(0.01); if (t.length <= lim) best = t; }
    u = best;
  }
  if (!u) return null;
  return jpegPad(jpegSetDpi(u, dpi), minB);
}

/* ================= HANDLERS ================= */
const H = {};

/* --- images --- */
H.img = async (it, o, ctx) => {
  const L = await loadImage(it.file);
  try {
    let [W, H2] = [L.w, L.h];
    if (L.svg) { const target = +o.width || Math.max(L.w, 1024); const s = target / L.w; W = L.w * s; H2 = L.h * s; }
    else { [W, H2] = fit(W, H2, +o.maxw || 0, 0); }
    const jpeg = o.mime === 'image/jpeg';
    const c = drawCanvas(L.img, W, H2, jpeg ? (o.bg || '#ffffff') : null);
    const blob = await encodeCanvas(c, o.mime, (+o.quality || 92) / 100);
    if (L.w * L.h > 4e6 && o.mime === 'image/png') ctx.note('PNG is lossless, so large photos can produce big files. Choose WebP or JPG if you need a smaller file.');
    if (/\.gif$/i.test(it.name)) ctx.note('Animated GIFs are converted using their first frame.');
    return [{ blob, name: baseName(it.name) + '.' + o.extn }];
  } finally { URL.revokeObjectURL(L.url); }
};
H.imgcompress = async (it, o) => {
  const L = await loadImage(it.file);
  try {
    const type = (o.format && o.format !== 'same') ? o.format : (/png/i.test(it.file.type) ? 'image/webp' : (/webp/i.test(it.file.type) ? 'image/webp' : 'image/jpeg'));
    const extn = type === 'image/webp' ? 'webp' : (type === 'image/png' ? 'png' : 'jpg');
    let [W, Hh] = fit(L.w, L.h, +o.maxw || 0, 0);
    const bg = type === 'image/jpeg' ? '#fff' : null;
    let c = drawCanvas(L.img, W, Hh, bg), blob;
    const target = (+o.targetKB || 0) * 1024;
    if (target) {
      let lo = 0.05, hi = 0.95, best = null;
      for (let i = 0; i < 8; i++) {
        const q = (lo + hi) / 2; const b = await encodeCanvas(c, type, q);
        if (b.size <= target) { best = b; lo = q; } else hi = q;
      }
      let guard = 0;
      while (!best && guard++ < 12) { W *= 0.85; Hh *= 0.85; c = drawCanvas(L.img, W, Hh, bg); const b = await encodeCanvas(c, type, 0.5); if (b.size <= target) best = b; }
      blob = best || await encodeCanvas(c, type, 0.3);
    } else blob = await encodeCanvas(c, type, (+o.quality || 75) / 100);
    const out = { blob, name: baseName(it.name) + '-compressed.' + extn };
    if (blob.size >= it.file.size) { return [{ blob: it.file, name: it.name, note: 'This image was already well compressed, so the original was kept.' }]; }
    return out ? [out] : [];
  } finally { URL.revokeObjectURL(L.url); }
};
H.imgresize = async (it, o) => {
  const L = await loadImage(it.file);
  try {
    let w = +o.width || 0, h = +o.height || 0;
    if (o.mode === 'percent') { const p = (+o.percent || 50) / 100; w = L.w * p; h = L.h * p; }
    else if (w && !h) h = L.h * (w / L.w);
    else if (h && !w) w = L.w * (h / L.h);
    else if (w && h && o.keep !== false && o.keep !== 'false') { const s = Math.min(w / L.w, h / L.h); w = L.w * s; h = L.h * s; }
    else if (!w && !h) throw new Error('Enter a width, a height, or a percentage first.');
    const type = /png/i.test(it.file.type) ? 'image/png' : (/webp/i.test(it.file.type) ? 'image/webp' : 'image/jpeg');
    const c = drawCanvas(L.img, w, h, type === 'image/jpeg' ? '#fff' : null);
    const blob = await encodeCanvas(c, type, 0.92);
    return [{ blob, name: `${baseName(it.name)}-${Math.round(w)}x${Math.round(h)}.${type === 'image/png' ? 'png' : type === 'image/webp' ? 'webp' : 'jpg'}` }];
  } finally { URL.revokeObjectURL(L.url); }
};
H.imgstrip = async (it, o, ctx) => {
  const L = await loadImage(it.file);
  try {
    const type = /png/i.test(it.file.type) ? 'image/png' : (/webp/i.test(it.file.type) ? 'image/webp' : 'image/jpeg');
    const c = drawCanvas(L.img, L.w, L.h, type === 'image/jpeg' ? '#fff' : null);
    const blob = await encodeCanvas(c, type, 0.95);
    ctx.note('GPS location, camera model, timestamps and other hidden metadata were removed. Image orientation is applied to the pixels.');
    return [{ blob, name: baseName(it.name) + '-clean.' + (type === 'image/png' ? 'png' : type === 'image/webp' ? 'webp' : 'jpg') }];
  } finally { URL.revokeObjectURL(L.url); }
};
H.img2ico = async (it, o) => {
  const L = await loadImage(it.file);
  try {
    const sizes = (o.sizes || '16,32,48,64,128,256').split(',').map(Number).filter(Boolean);
    const pngs = [];
    for (const s of sizes) {
      const c = D.createElement('canvas'); c.width = c.height = s;
      const x = c.getContext('2d'); x.imageSmoothingQuality = 'high';
      const sc = Math.min(s / L.w, s / L.h), dw = L.w * sc, dh = L.h * sc;
      x.drawImage(L.img, (s - dw) / 2, (s - dh) / 2, dw, dh);
      pngs.push(new Uint8Array(await (await toBlob(c, 'image/png')).arrayBuffer()));
    }
    const head = new DataView(new ArrayBuffer(6 + 16 * sizes.length));
    head.setUint16(0, 0, true); head.setUint16(2, 1, true); head.setUint16(4, sizes.length, true);
    let off = 6 + 16 * sizes.length;
    sizes.forEach((s, i) => {
      const p = 6 + i * 16;
      head.setUint8(p, s >= 256 ? 0 : s); head.setUint8(p + 1, s >= 256 ? 0 : s); head.setUint8(p + 2, 0); head.setUint8(p + 3, 0);
      head.setUint16(p + 4, 1, true); head.setUint16(p + 6, 32, true); head.setUint32(p + 8, pngs[i].length, true); head.setUint32(p + 12, off, true);
      off += pngs[i].length;
    });
    return [{ blob: new Blob([head, ...pngs], { type: 'image/x-icon' }), name: baseName(it.name) + '.ico' }];
  } finally { URL.revokeObjectURL(L.url); }
};
H.img2b64 = async (it) => {
  const dataUrl = await new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(r.result); r.onerror = rej; r.readAsDataURL(it.file); });
  return [mk(dataUrl, baseName(it.name) + '-base64.txt', 'text/plain')];
};
H.b642img = async (it) => {
  let s = (await txt(it)).trim();
  if (!s) throw new Error('Paste a Base64 string or data URI first.');
  let mime = '';
  const m = s.match(/^data:([^;,]+)?(;base64)?,/i);
  if (m) { mime = m[1] || ''; s = s.slice(m[0].length); }
  s = s.replace(/\s+/g, '').replace(/-/g, '+').replace(/_/g, '/');
  let bin; try { bin = atob(s); } catch (e) { throw new Error('That does not look like valid Base64. Check for missing or extra characters.'); }
  const u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
  const sig = (...b) => b.every((v, i) => u[i] === v);
  let ext = 'bin';
  if (sig(0x89, 0x50, 0x4E, 0x47)) { ext = 'png'; mime = 'image/png'; }
  else if (sig(0xFF, 0xD8, 0xFF)) { ext = 'jpg'; mime = 'image/jpeg'; }
  else if (sig(0x47, 0x49, 0x46)) { ext = 'gif'; mime = 'image/gif'; }
  else if (sig(0x52, 0x49, 0x46, 0x46) && u[8] === 0x57) { ext = 'webp'; mime = 'image/webp'; }
  else if (sig(0x25, 0x50, 0x44, 0x46)) { ext = 'pdf'; mime = 'application/pdf'; }
  else if (bin.trimStart().startsWith('<svg') || bin.trimStart().startsWith('<?xml')) { ext = 'svg'; mime = 'image/svg+xml'; }
  else if (mime) ext = mime.split('/')[1].split('+')[0];
  return [{ blob: new Blob([u], { type: mime || 'application/octet-stream' }), name: 'decoded.' + ext }];
};
H.img2pdf = async (items, o, ctx) => {
  await lib('pdflib');
  const { PDFDocument } = window.PDFLib;
  const doc = await PDFDocument.create();
  const sizes = { a4: [595.28, 841.89], letter: [612, 792] };
  let i = 0;
  for (const it of items) {
    ctx.progress(i++ / items.length);
    const L = await loadImage(it.file);
    try {
      const isPng = /png|gif|webp|svg/i.test(it.file.type) || /^(png|gif|svg|webp|avif|heic|heif)$/.test(extOf(it.name));
      const c = drawCanvas(L.img, L.w, L.h, '#ffffff');
      const blob = await encodeCanvas(c, 'image/jpeg', (+o.quality || 90) / 100);
      const img = await doc.embedJpg(new Uint8Array(await blob.arrayBuffer()));
      let pw, ph;
      if (o.size === 'fit' || !sizes[o.size]) { pw = L.w * 0.75; ph = L.h * 0.75; }
      else { [pw, ph] = sizes[o.size]; if (o.orient === 'landscape' || (o.orient !== 'portrait' && L.w > L.h)) [pw, ph] = [ph, pw]; }
      const m = o.size === 'fit' ? 0 : (+o.margin || 0) * 2.835;
      const page = doc.addPage([pw, ph]);
      const s = Math.min((pw - 2 * m) / L.w, (ph - 2 * m) / L.h);
      const dw = L.w * s, dh = L.h * s;
      page.drawImage(img, { x: (pw - dw) / 2, y: (ph - dh) / 2, width: dw, height: dh });
      void isPng;
    } finally { URL.revokeObjectURL(L.url); }
    await tick();
  }
  const bytes = await doc.save();
  return [{ blob: new Blob([bytes], { type: 'application/pdf' }), name: (items.length === 1 ? baseName(items[0].name) : 'images') + '.pdf' }];
};


H.imgtarget = async (it, o, ctx) => {
  const L = await loadImage(it.file);
  try {
    const maxB = Math.round((+o.targetKB || 0) * 1024), minB = Math.round((+o.minKB || 0) * 1024);
    if (!maxB) throw new Error('Enter the maximum file size in KB first.');
    if (minB && minB > maxB) throw new Error('The minimum size cannot be larger than the maximum size.');
    let [W, Hh] = fit(L.w, L.h, +o.maxw || 0, 0);
    let c = drawCanvas(L.img, W, Hh, '#ffffff'), r = null, tries = 0;
    while (!(r = await jpegFit(c, { maxB, minB, dpi: +o.dpi || 0 })) && tries < 16) {
      tries++; W *= 0.85; Hh *= 0.85; c = drawCanvas(L.img, W, Hh, '#ffffff'); ctx.progress(Math.min(0.9, tries / 16));
    }
    if (!r) throw new Error(`This image cannot be made smaller than ${fmtBytes(maxB)} without becoming unreadable.`);
    if (tries) ctx.note(`To fit under the limit the image had to be scaled down to ${c.width} × ${c.height} px.`);
    if (r.padded) ctx.note(`The file was smaller than your ${fmtBytes(minB)} minimum, so harmless invisible padding was added to reach it. The picture is unchanged.`);
    ctx.note(`Result: ${fmtBytes(r.data.length)} (limit ${fmtBytes(maxB)}${minB ? ', minimum ' + fmtBytes(minB) : ''}).`);
    return [{ blob: new Blob([r.data], { type: 'image/jpeg' }), name: `${baseName(it.name)}-${o.targetKB}kb.jpg` }];
  } finally { URL.revokeObjectURL(L.url); }
};
H.pdfsize = async (it, o, ctx) => {
  const kb = (+o.size || 0) * (o.unit === 'MB' ? 1024 : 1);
  if (!kb) throw new Error('Enter the maximum size first.');
  return H.pdfcompress(it, { ...o, targetKB: kb }, ctx);
};

/* --- PDF --- */
H.pdfmerge = async (items, o, ctx) => {
  await lib('pdflib');
  const out = await window.PDFLib.PDFDocument.create();
  let i = 0;
  for (const it of items) {
    ctx.progress(i++ / items.length);
    const src = await loadPdfLib(it.file);
    const pages = await out.copyPages(src, src.getPageIndices());
    pages.forEach(p => out.addPage(p));
    await tick();
  }
  const bytes = await out.save();
  return [{ blob: new Blob([bytes], { type: 'application/pdf' }), name: 'merged.pdf' }];
};
H.pdfsplit = async (it, o, ctx) => {
  const src = await loadPdfLib(it.file); const n = src.getPageCount();
  const { PDFDocument } = window.PDFLib;
  const groups = o.mode === 'each' || !o.pages ? src.getPageIndices().map(i => [i]) : parseRanges(o.pages, n);
  if (!groups.length) throw new Error('Enter the pages you want, for example 1-3, 5, 8-');
  const results = [];
  for (let g = 0; g < groups.length; g++) {
    ctx.progress(g / groups.length);
    const d = await PDFDocument.create();
    (await d.copyPages(src, groups[g])).forEach(p => d.addPage(p));
    const label = groups[g].length === 1 ? `page-${groups[g][0] + 1}` : `pages-${groups[g][0] + 1}-${groups[g][groups[g].length - 1] + 1}`;
    results.push({ blob: new Blob([await d.save()], { type: 'application/pdf' }), name: `${baseName(it.name)}-${label}.pdf` });
    if (g % 5 === 0) await tick();
  }
  return results;
};
H.pdfextract = async (it, o) => {
  const src = await loadPdfLib(it.file); const n = src.getPageCount();
  const idx = parseRanges(o.pages, n).flat();
  if (!idx.length) throw new Error('Enter the pages you want to keep, for example 1-3, 5');
  const d = await window.PDFLib.PDFDocument.create();
  (await d.copyPages(src, idx)).forEach(p => d.addPage(p));
  return [{ blob: new Blob([await d.save()], { type: 'application/pdf' }), name: baseName(it.name) + '-extracted.pdf' }];
};
H.pdfdelete = async (it, o) => {
  const src = await loadPdfLib(it.file); const n = src.getPageCount();
  const del = new Set(parseRanges(o.pages, n).flat());
  if (!del.size) throw new Error('Enter the pages you want to delete, for example 2, 4-6');
  if (del.size >= n) throw new Error('That would delete every page. Leave at least one page in the PDF.');
  const keep = src.getPageIndices().filter(i => !del.has(i));
  const d = await window.PDFLib.PDFDocument.create();
  (await d.copyPages(src, keep)).forEach(p => d.addPage(p));
  return [{ blob: new Blob([await d.save()], { type: 'application/pdf' }), name: baseName(it.name) + '-edited.pdf' }];
};
H.pdfrotate = async (it, o) => {
  const src = await loadPdfLib(it.file); const n = src.getPageCount();
  const { degrees } = window.PDFLib;
  const idx = (!o.pages || /^all$/i.test(o.pages.trim())) ? src.getPageIndices() : parseRanges(o.pages, n).flat();
  idx.forEach(i => { const p = src.getPage(i); p.setRotation(degrees(((p.getRotation().angle + (+o.angle || 90)) % 360 + 360) % 360)); });
  return [{ blob: new Blob([await src.save()], { type: 'application/pdf' }), name: baseName(it.name) + '-rotated.pdf' }];
};
H.pdfnumbers = async (it, o) => {
  const src = await loadPdfLib(it.file);
  const { StandardFonts, rgb } = window.PDFLib;
  const font = await src.embedFont(StandardFonts.Helvetica);
  const n = src.getPageCount(), start = +o.start || 1, size = +o.size || 11;
  src.getPages().forEach((p, i) => {
    const num = start + i;
    const t = o.format === 'of' ? `${num} / ${n + start - 1}` : o.format === 'page' ? `Page ${num}` : `${num}`;
    const w = font.widthOfTextAtSize(t, size), { width, height } = p.getSize();
    const y = o.vpos === 'top' ? height - 28 : 22;
    const x = o.pos === 'left' ? 36 : o.pos === 'right' ? width - 36 - w : (width - w) / 2;
    p.drawText(t, { x, y, size, font, color: rgb(0.2, 0.2, 0.2) });
  });
  return [{ blob: new Blob([await src.save()], { type: 'application/pdf' }), name: baseName(it.name) + '-numbered.pdf' }];
};
H.pdf2img = async (it, o, ctx) => {
  const pdf = await openPdf(it.file); const n = pdf.numPages;
  const idx = (!o.pages || /^all$/i.test(o.pages.trim())) ? Array.from({ length: n }, (_, i) => i) : parseRanges(o.pages, n).flat();
  const scale = (+o.dpi || 150) / 72, jpeg = o.mime === 'image/jpeg';
  const out = [];
  for (let k = 0; k < idx.length; k++) {
    ctx.progress(k / idx.length);
    const c = await renderPage(pdf, idx[k] + 1, scale, jpeg ? '#fff' : (o.transparent ? null : '#fff'));
    const blob = await encodeCanvas(c, o.mime, (+o.quality || 92) / 100);
    out.push({ blob, name: `${baseName(it.name)}-page-${String(idx[k] + 1).padStart(n > 99 ? 3 : n > 9 ? 2 : 1, '0')}.${o.extn}` });
    c.width = c.height = 0;
    await tick();
  }
  return out;
};
/* Quality-preserving PDF compression: text and vector graphics are never touched; only embedded
   bitmap images are re-encoded (and only when that makes them clearly smaller). */
async function inflateBytes(u8) {
  const ds = new DecompressionStream('deflate');
  const w = ds.writable.getWriter(); w.write(u8); w.close();
  return new Uint8Array(await new Response(ds.readable).arrayBuffer());
}
function unPredict(d, rowLen, bpp, pred) {
  if (pred < 10) return d;
  const rows = Math.floor(d.length / (rowLen + 1));
  const out = new Uint8Array(rows * rowLen);
  for (let r = 0; r < rows; r++) {
    const f = d[r * (rowLen + 1)], si = r * (rowLen + 1) + 1, di = r * rowLen;
    for (let i = 0; i < rowLen; i++) {
      const x = d[si + i];
      const a = i >= bpp ? out[di + i - bpp] : 0;
      const b = r ? out[di - rowLen + i] : 0;
      const c = r && i >= bpp ? out[di - rowLen + i - bpp] : 0;
      let v;
      if (f === 0) v = x; else if (f === 1) v = x + a; else if (f === 2) v = x + b; else if (f === 3) v = x + ((a + b) >> 1);
      else { const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c); v = x + (pa <= pb && pa <= pc ? a : pb <= pc ? b : c); }
      out[di + i] = v & 255;
    }
  }
  return out;
}
function a85(u8) {
  const out = []; let t = [], s = new TextDecoder('latin1').decode(u8).replace(/^\s*<~/, '');
  for (const ch of s) {
    if (ch === '~') break;
    if (/\s/.test(ch)) continue;
    if (ch === 'z' && !t.length) { out.push(0, 0, 0, 0); continue; }
    t.push(ch.charCodeAt(0) - 33);
    if (t.length === 5) { let v = 0; for (const x of t) v = v * 85 + x; out.push((v >>> 24) & 255, (v >>> 16) & 255, (v >>> 8) & 255, v & 255); t = []; }
  }
  if (t.length > 1) { const n = t.length; while (t.length < 5) t.push(84); let v = 0; for (const x of t) v = v * 85 + x; const b = [(v >>> 24) & 255, (v >>> 16) & 255, (v >>> 8) & 255, v & 255]; out.push(...b.slice(0, n - 1)); }
  return Uint8Array.from(out);
}
function ahx(u8) {
  const s = new TextDecoder('latin1').decode(u8).replace(/>.*$/s, '').replace(/\s+/g, '');
  const out = new Uint8Array(Math.ceil(s.length / 2));
  for (let i = 0; i < out.length; i++) out[i] = parseInt(s.substr(i * 2, 2).padEnd(2, '0'), 16);
  return out;
}
/* Decode one PDF image stream to an ImageBitmap, or return null if it is a kind we leave alone. */
async function deflateBytes(u8) {
  const cs = new CompressionStream('deflate');
  const w = cs.writable.getWriter(); w.write(u8); w.close();
  return new Uint8Array(await new Response(cs.readable).arrayBuffer());
}
async function pdfImageBitmap(o, cx, W) {
  const { PDFName, PDFDict, PDFArray, PDFRef, PDFBool } = W;
  const N = s => PDFName.of(s), R = v => (v instanceof PDFRef ? cx.lookup(v) : v);
  const nm = v => (v && v.toString) ? v.toString() : '';
  const d = o.dict, g = n => d.get(N(n));
  if (g('ImageMask') instanceof PDFBool && g('ImageMask').asBoolean()) return { skip: 'bw' };
  const mk = R(g('Mask'));
  let dropMask = false, invert = false, key = null;
  const pal0 = (() => { const c0 = R(g('ColorSpace')); return c0 instanceof PDFArray && nm(R(c0.get(0))) === '/Indexed'; })();
  if (mk && !(mk.dict && mk.getContents)) { // colour-key mask: only safe to drop when it just hides near-white paper
    const kv = mk instanceof PDFArray ? mk.asArray().map(x => x.asNumber()) : [];
    if (R(g('SMask'))) dropMask = true; // a soft mask takes precedence over a colour key
    else if (kv.length && kv.every((x, i) => i % 2 === 1 || x >= 225)) dropMask = true;
    else if (kv.length && !pal0) key = kv; else return { skip: 'maskkey' };
  }
  const dc = R(g('Decode'));
  if (dc instanceof PDFArray) {
    const v = dc.asArray().map(x => x.asNumber()), idx = !!(R(g('ColorSpace')) instanceof PDFArray && nm(R(R(g('ColorSpace')).get(0))) === '/Indexed');
    const ok = v.every((x, i) => i % 2 === 0 ? x === 0 : (idx ? x === (1 << (g('BitsPerComponent') ? g('BitsPerComponent').asNumber() : 8)) - 1 : x === 1));
    if (!ok) {
      if (!idx && !key && v.length && v.every((x, i) => i % 2 === 0 ? x === 1 : x === 0)) invert = true; // negative image: we flip the pixels instead
      else return { skip: 'decode' };
    }
  }
  const w = g('Width') && g('Width').asNumber(), h = g('Height') && g('Height').asNumber();
  if (!w || !h) return { skip: 'other' };
  let bpc = g('BitsPerComponent') ? g('BitsPerComponent').asNumber() : 8;
  const cs = R(g('ColorSpace'));
  const baseN = c => {
    c = R(c);
    if (c instanceof PDFName) return nm(c) === '/DeviceRGB' ? 3 : nm(c) === '/DeviceGray' ? 1 : 0;
    if (c instanceof PDFArray) {
      const t = nm(R(c.get(0)));
      if (t === '/ICCBased') { const icc = R(c.get(1)); const n = icc && icc.dict && icc.dict.get(N('N')); const k = n ? n.asNumber() : 0; return k === 1 || k === 3 ? k : 0; }
      if (t === '/CalRGB') return 3; if (t === '/CalGray') return 1;
    }
    return 0;
  };
  let colors = 0, pal = null, pn = 0;
  if (cs instanceof PDFArray && nm(R(cs.get(0))) === '/Indexed') {
    pn = baseN(cs.get(1)); const lk = R(cs.get(3));
    pal = lk && (lk.asBytes ? lk.asBytes() : (lk.dict && !lk.dict.get(N('Filter')) ? lk.getContents() : null));
    if (!pn || !pal || ![1, 2, 4, 8].includes(bpc)) return { skip: 'colour' };
    colors = 1;
  } else { colors = baseN(cs); if (!colors || bpc !== 8) return { skip: bpc === 1 ? 'bw' : 'colour' }; }
  let f = R(g('Filter'));
  const fl = f instanceof PDFArray ? f.asArray().map(x => nm(R(x))) : [nm(f)];
  const pa = R(g('DecodeParms')); const parms = pa instanceof PDFArray ? pa.asArray().map(R) : [pa];
  let data = o.getContents(), kind = null, pr = null;
  for (let k = 0; k < fl.length; k++) {
    const x = fl[k];
    if (x === '/ASCII85Decode' || x === '/A85') data = a85(data);
    else if (x === '/ASCIIHexDecode' || x === '/AHx') data = ahx(data);
    else if (x === '/FlateDecode' || x === '/Fl') { data = await inflateBytes(data); if (k === fl.length - 1) { kind = 'raw'; pr = parms[k]; } }
    else if ((x === '/DCTDecode' || x === '/DCT') && k === fl.length - 1) kind = 'dct';
    else return { skip: /CCITT|JBIG2|CCF/.test(x) ? 'bw' : /JPX/.test(x) ? 'jpx' : 'other' };
  }
  if (kind === 'dct') {
    if (pal) return { skip: 'colour' };
    return { bmp: await createImageBitmap(new Blob([data], { type: 'image/jpeg' })), w, h, dropMask, invert, key, colors };
  }
  if (kind !== 'raw') return { skip: 'other' };
  const pv = (k, dflt) => (pr instanceof PDFDict && pr.get(N(k)) ? pr.get(N(k)).asNumber() : dflt);
  const pred = pv('Predictor', 1);
  if (pred !== 1 && pred < 10) return { skip: 'other' };
  const rowLen = Math.ceil(w * colors * bpc / 8), bpp = Math.max(1, Math.ceil(colors * bpc / 8));
  if (pred >= 10 && (pv('Columns', w) !== w || pv('Colors', colors) !== colors || pv('BitsPerComponent', bpc) !== bpc)) return { skip: 'other' };
  let px = unPredict(data, rowLen, bpp, pred);
  if (px.length < rowLen * h) return { skip: 'other' };
  const id = new ImageData(w, h), out = id.data;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const j = (y * w + x) * 4; let r, gg, b;
      if (pal) {
        let idx; const bit = x * bpc, byte = y * rowLen + (bit >> 3);
        idx = bpc === 8 ? px[byte] : (px[byte] >> (8 - bpc - (bit & 7))) & ((1 << bpc) - 1);
        if (pn === 3) { r = pal[idx * 3]; gg = pal[idx * 3 + 1]; b = pal[idx * 3 + 2]; } else r = gg = b = pal[idx];
      } else if (colors === 3) { const k = y * rowLen + x * 3; r = px[k]; gg = px[k + 1]; b = px[k + 2]; }
      else r = gg = b = px[y * rowLen + x];
      out[j] = r || 0; out[j + 1] = gg || 0; out[j + 2] = b || 0; out[j + 3] = 255;
    }
  }
  return { bmp: await createImageBitmap(id), w, h, dropMask, invert, key, colors };
}
async function pdfRecompressImages(file, prof, ctx, pctBase, pctSpan) {
  const { PDFName, PDFDict, PDFArray, PDFRef, PDFRawStream, PDFNumber, PDFBool } = window.PDFLib;
  const doc = await loadPdfLib(file), cx = doc.context;
  const N = s => PDFName.of(s);
  const nm = v => (v && v.toString) ? v.toString() : '';
  const limits = new Map(), seen = new Set();
  const walk = (res, longPts) => {
    if (!res) return;
    const xo = res.lookupMaybe(N('XObject'), PDFDict);
    if (!xo) return;
    for (const [, v] of xo.entries()) {
      if (!(v instanceof PDFRef)) continue;
      const o = cx.lookup(v);
      if (!o || !o.dict) continue;
      const st = nm(o.dict.get(N('Subtype')));
      const key = v.toString();
      if (st === '/Image') limits.set(key, Math.max(limits.get(key) || 0, longPts));
      else if (st === '/Form' && !seen.has(key + ':' + Math.round(longPts))) {
        seen.add(key + ':' + Math.round(longPts));
        walk(o.dict.lookupMaybe(N('Resources'), PDFDict), longPts);
      }
    }
  };
  for (const pg of doc.getPages()) { const { width, height } = pg.getSize(); walk(pg.node.Resources(), Math.max(width, height)); }
  const refs = [];
  cx.enumerateIndirectObjects().forEach(([ref, o]) => { if (o && o.dict && nm(o.dict.get(N('Subtype'))) === '/Image') refs.push([ref, o]); });
  let done = 0, changed = 0, saved = 0; const skips = {};
  const sk = k => { skips[k] = (skips[k] || 0) + 1; };
  for (const [ref, o] of refs) {
    ctx.progress(pctBase + pctSpan * (done++ / Math.max(1, refs.length)));
    try {
      const d = o.dict, g = n => d.get(N(n));
      if (!(o instanceof PDFRawStream)) { console.warn('not raw stream', o && o.constructor && o.constructor.name); continue; }
      const raw = o.getContents();
      if (raw.length < 12 * 1024) { sk('small'); continue; } // tiny images are not worth touching
      const dec = await pdfImageBitmap(o, cx, window.PDFLib);
      if (dec.skip) { sk(dec.skip); continue; }
      const src = dec.bmp, w = dec.w, h = dec.h;
      const longPts = limits.get(ref.toString());
      const cap = longPts ? (longPts / 72) * prof.dpi : Infinity;
      const sc = Math.min(1, cap / Math.max(w, h));
      const nw = Math.max(1, Math.round(w * sc)), nh = Math.max(1, Math.round(h * sc));
      let alphaBytes = null;
      if (dec.key && !dec.invert) {
        const fc = document.createElement('canvas'); fc.width = w; fc.height = h;
        const fx = fc.getContext('2d', { willReadFrequently: true }); fx.drawImage(src, 0, 0);
        const fd = fx.getImageData(0, 0, w, h), p = fd.data, kv = dec.key, nc = dec.colors, q = new Uint8ClampedArray(p.length);
        for (let i = 0; i < p.length; i += 4) {
          let hit = true;
          for (let k = 0; k < nc; k++) { const v = p[i + k]; if (v < kv[2 * k] || v > kv[2 * k + 1]) { hit = false; break; } }
          const A = hit ? 0 : 255; q[i] = q[i + 1] = q[i + 2] = A; q[i + 3] = 255;
        }
        fx.putImageData(new ImageData(q, w, h), 0, 0);
        const mc = document.createElement('canvas'); mc.width = nw; mc.height = nh;
        const mx = mc.getContext('2d', { willReadFrequently: true }); mx.imageSmoothingQuality = 'high'; mx.drawImage(fc, 0, 0, nw, nh);
        const md = mx.getImageData(0, 0, nw, nh).data; alphaBytes = new Uint8Array(nw * nh);
        for (let i = 0; i < alphaBytes.length; i++) alphaBytes[i] = md[i * 4];
        fc.width = fc.height = mc.width = mc.height = 0;
      }
      const c = document.createElement('canvas'); c.width = nw; c.height = nh;
      const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, nw, nh); x.imageSmoothingQuality = 'high'; x.drawImage(src, 0, 0, nw, nh);
      if (src.close) src.close();
      if (dec.invert) { const im = x.getImageData(0, 0, nw, nh), p = im.data; for (let i = 0; i < p.length; i += 4) { p[i] = 255 - p[i]; p[i + 1] = 255 - p[i + 1]; p[i + 2] = 255 - p[i + 2]; } x.putImageData(im, 0, 0); }
      let q = prof.q, bytes;
      for (let tries = 0; tries < 3; tries++) {
        const blob = await toBlob(c, 'image/jpeg', q);
        bytes = new Uint8Array(await blob.arrayBuffer());
        if (bytes.length <= raw.length * 0.85 || q <= 0.5) break;
        q = Math.max(0.5, q - 0.14);
      }
      c.width = c.height = 0;
      if (bytes.length > raw.length * 0.85) { sk('bigger'); continue; } // not clearly smaller: keep the original untouched
      const nd = cx.obj({ Type: 'XObject', Subtype: 'Image', Width: nw, Height: nh, ColorSpace: 'DeviceRGB', BitsPerComponent: 8, Filter: 'DCTDecode', Length: bytes.length });
      const sm = g('SMask'); if (sm) nd.set(N('SMask'), sm);
      if (alphaBytes) {
        const ab = await deflateBytes(alphaBytes);
        const mref = cx.register(PDFRawStream.of(cx.obj({ Type: 'XObject', Subtype: 'Image', Width: nw, Height: nh, ColorSpace: 'DeviceGray', BitsPerComponent: 8, Filter: 'FlateDecode', Length: ab.length }), ab));
        nd.set(N('SMask'), mref);
      }
      const mkk = g('Mask'); if (mkk && !dec.dropMask && !dec.key) nd.set(N('Mask'), mkk);
      cx.assign(ref, PDFRawStream.of(nd, bytes));
      changed++; saved += raw.length - bytes.length;
      await tick();
    } catch (err) { sk('error'); console.warn('PDF image skipped:', err && err.message); }
  }
  const out = await doc.save({ useObjectStreams: true, updateFieldAppearances: false });
  return { bytes: out, changed, total: refs.length, saved, skips };
}
const PDF_PROFILES = {
  quality: { dpi: 220, q: .86 }, balanced: { dpi: 150, q: .76 }, small: { dpi: 120, q: .66 }, extreme: { dpi: 96, q: .52 }, tiny: { dpi: 84, q: .45 }
};
/* The compressor never turns pages into pictures: text, fonts and vector graphics are kept exactly as they are. */
H.pdfcompress = async (it, o, ctx) => {
  await lib('pdflib');
  const orig = it.file.size;
  const target = o.targetKB ? Math.round(+o.targetKB * 1024) : (+o.targetMB || 0) * 1048576;
  if (target && orig <= target) return [{ blob: it.file, name: it.name, note: `Already ${fmtBytes(orig)}, which is under your limit, so no compression was needed.` }];
  const out = bytes => ({ blob: new Blob([bytes], { type: 'application/pdf' }), name: baseName(it.name) + '-compressed.pdf' });
  const level = o.level === 'light' ? 'lossless' : (o.level || 'quality');
  if (level === 'lossless') {
    const src = await loadPdfLib(it.file);
    const bytes = await src.save({ useObjectStreams: true });
    if (bytes.length >= orig * 0.98) return [{ blob: it.file, name: it.name, note: 'This PDF is already tidy. Pick “Recommended” to also optimise the images inside it.' }];
    ctx.note('Lossless: nothing about how the document looks was changed.');
    return [out(bytes)];
  }
  const need = target ? target / orig : 1;
  const order = target ? ['quality', 'balanced', 'small', 'extreme', 'tiny'].slice(need < 0.03 ? 2 : 0) : (level === 'quality' ? ['quality', 'balanced', 'small'] : [level]);
  let best = null, info = null;
  for (let i = 0; i < order.length; i++) {
    const r = await pdfRecompressImages(it.file, PDF_PROFILES[order[i]] || PDF_PROFILES.quality, ctx, i / order.length, 1 / order.length);
    if (!info) info = r;
    if (!best || r.bytes.length < best.length) { best = r.bytes; info = r; }
    if (!r.changed && !Object.keys(r.skips).some(k => k === 'bigger')) break; // nothing optimisable at any strength
    if (target ? r.bytes.length <= target : r.bytes.length <= orig * 0.85) break;
  }
  if (!info.total) return [{ blob: it.file, name: it.name, note: 'This PDF has no embedded pictures, only text and vector graphics, so it is already as small as it can be without changing how it looks.' }];
  if (!info.changed || !best || best.length >= orig * 0.97) {
    const s = info.skips || {}, why = [];
    if (s.bw) why.push(`${s.bw} black-and-white scan images (already tiny, cannot be re-compressed here)`);
    if (s.jpx) why.push(`${s.jpx} JPEG 2000 images`);
    if (s.colour) why.push(`${s.colour} images in a colour format (e.g. CMYK) this tool leaves alone`);
    if (s.maskkey) why.push(`${s.maskkey} images with a colour-key transparency mask`);
    if (s.decode) why.push(`${s.decode} images with an unusual colour-range setting`);
    if (s.masked) why.push(`${s.masked} images with other masks`);
    if (s.bigger) why.push(`${s.bigger} images that were already compressed harder than the target`);
    if (s.small) why.push(`${s.small} very small images`);
    if (s.error || s.other) why.push(`${(s.error || 0) + (s.other || 0)} images in other formats`);
    return [{ blob: it.file, name: it.name, note: `Nothing could be reduced without hurting quality, so the original was kept. Found ${info.total} images: ${why.join('; ') || 'none could be optimised'}. [engine 2026-12-21e]` }];
  }
  const res = out(best);
  ctx.note(`Pages were not converted to pictures: text, fonts and vector graphics are untouched. ${info.changed} of ${info.total} images were optimised.`);
  if (target && best.length > target) res.note = `Reached ${fmtBytes(best.length)}, but not your ${fmtBytes(target)} limit. Going lower would make the pages unreadable, so we stopped here. Try splitting the PDF into two files.`;
  else if (target) ctx.note(`Result: ${fmtBytes(best.length)} (limit ${fmtBytes(target)}).`);
  return [res];
};
H.pdf2txt = async (it, o, ctx) => {
  const pdf = await openPdf(it.file);
  const pages = await pdfParagraphs(pdf, ctx);
  const all = pages.map((paras, i) => (o.markers ? `--- Page ${i + 1} ---\n` : '') + paras.map(p => p.join('\n')).join('\n\n')).join('\n\n');
  if (!all.replace(/---.*---/g, '').trim()) throw new Error('No selectable text was found. This PDF is probably a scan or photo — it needs OCR, which this tool does not do.');
  return [mk(all, baseName(it.name) + '.txt', 'text/plain')];
};
H.pdf2docx = async (it, o, ctx) => {
  const pdf = await openPdf(it.file);
  const pages = await pdfParagraphs(pdf, ctx);
  const blocks = [];
  pages.forEach((paras, i) => { if (i) blocks.push('\f'); paras.forEach(p => blocks.push(p.join(' ').replace(/\s+/g, ' ').trim())); });
  if (!blocks.some(b => b.trim() && b !== '\f')) throw new Error('No selectable text was found. This PDF is probably a scan or photo — it needs OCR, which this tool does not do.');
  ctx.note('Text and paragraphs are converted. Images, tables and exact layout are not carried over — use this for editing the wording.');
  return [{ blob: await buildDocx(blocks), name: baseName(it.name) + '.docx' }];
};
H.txt2pdf = async (it, o) => {
  await lib('pdflib');
  const { PDFDocument, StandardFonts, rgb } = window.PDFLib;
  const text = await txt(it);
  if (!text.trim()) throw new Error('Type or paste some text first.');
  const doc = await PDFDocument.create();
  const font = await doc.embedFont(o.font === 'courier' ? StandardFonts.Courier : o.font === 'times' ? StandardFonts.TimesRoman : StandardFonts.Helvetica);
  const size = +o.size || 12, lh = size * 1.4, [pw, ph] = [595.28, 841.89], m = 56, maxW = pw - 2 * m;
  const safe = s => [...s.replace(/\t/g, '    ')].map(ch => { try { font.encodeText(ch); return ch; } catch (e) { return '?'; } }).join('');
  let page = doc.addPage([pw, ph]), y = ph - m;
  const put = line => { if (y < m) { page = doc.addPage([pw, ph]); y = ph - m; } page.drawText(line, { x: m, y, size, font, color: rgb(0.1, 0.1, 0.1) }); y -= lh; };
  for (const raw of text.split(/\r?\n/)) {
    const line = safe(raw);
    if (!line.trim()) { y -= lh; if (y < m) { page = doc.addPage([pw, ph]); y = ph - m; } continue; }
    let cur = '';
    for (const word of line.split(/(\s+)/)) {
      const t = cur + word;
      if (font.widthOfTextAtSize(t, size) <= maxW) cur = t;
      else {
        if (cur.trim()) put(cur.replace(/\s+$/, ''));
        cur = word.trimStart();
        while (font.widthOfTextAtSize(cur, size) > maxW) {
          let k = cur.length; while (k > 1 && font.widthOfTextAtSize(cur.slice(0, k), size) > maxW) k--;
          put(cur.slice(0, k)); cur = cur.slice(k);
        }
      }
    }
    if (cur.trim()) put(cur.replace(/\s+$/, ''));
  }
  return [{ blob: new Blob([await doc.save()], { type: 'application/pdf' }), name: (it.file ? baseName(it.name) : 'document') + '.pdf' }];
};

/* --- documents --- */
H.docx2html = async (it, o) => {
  await lib('mammoth');
  const r = await window.mammoth.convertToHtml({ arrayBuffer: await buf(it) });
  const body = r.value;
  const html = o.fragment ? body : `<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>${esc(baseName(it.name))}</title>\n<style>body{font:16px/1.65 system-ui,sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem;color:#1b1b1f}table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:.4rem .6rem}img{max-width:100%}</style>\n</head>\n<body>\n${body}\n</body>\n</html>\n`;
  return [mk(html, baseName(it.name) + '.html', 'text/html')];
};
H.docx2txt = async (it) => {
  await lib('mammoth');
  const r = await window.mammoth.extractRawText({ arrayBuffer: await buf(it) });
  return [mk(r.value, baseName(it.name) + '.txt', 'text/plain')];
};
H.md2html = async (it, o) => {
  await lib('marked');
  const src = await txt(it);
  if (!src.trim()) throw new Error('Paste some Markdown first.');
  const body = window.marked.parse(src, { gfm: true, breaks: !!o.breaks });
  const title = (src.match(/^#\s+(.+)$/m) || [, 'Document'])[1];
  const html = o.fragment ? body : `<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>${esc(title)}</title>\n<style>body{font:16px/1.7 system-ui,sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem;color:#1b1b1f}pre{background:#f4f4f6;padding:1rem;overflow:auto;border-radius:8px}code{background:#f4f4f6;padding:.1em .35em;border-radius:4px}pre code{padding:0;background:none}blockquote{border-left:4px solid #ddd;margin-left:0;padding-left:1rem;color:#555}table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:.4rem .6rem}img{max-width:100%}</style>\n</head>\n<body>\n${body}\n</body>\n</html>\n`;
  return [mk(html, (it.file ? baseName(it.name) : 'document') + '.html', 'text/html')];
};
H.html2md = async (it) => {
  await lib('turndown');
  const src = await txt(it);
  if (!src.trim()) throw new Error('Paste some HTML first.');
  const td = new window.TurndownService({ headingStyle: 'atx', codeBlockStyle: 'fenced', bulletListMarker: '-' });
  td.remove(['script', 'style']);
  return [mk(td.turndown(src), (it.file ? baseName(it.name) : 'document') + '.md', 'text/markdown')];
};

/* --- data --- */
const readWb = async (it) => { await lib('xlsx'); try { return window.XLSX.read(await buf(it), { type: 'array', cellDates: true }); } catch (e) { throw new Error(`“${it.name}” could not be read as a spreadsheet.`); } };
H.csv2json = async (it, o) => {
  const rows = parseCSV(await txt(it), o.delim);
  if (!rows.length) throw new Error('This CSV is empty.');
  let data;
  if (o.headers === false || o.headers === 'false') data = rows.map(r => r.map(v => o.infer ? infer(v) : v));
  else data = rowsToObjects(rows, o.infer !== false);
  const out = JSON.stringify(data, null, o.indent === 'min' ? 0 : (+o.indent || 2));
  return [mk(out, (it.file ? baseName(it.name) : 'data') + '.json', 'application/json')];
};
H.json2csv = async (it, o) => {
  const rows = jsonToRows(parseJSON(await txt(it)), o.flatten !== false);
  return [mk(toCSV(rows, o.delim, o.bom !== false), (it.file ? baseName(it.name) : 'data') + '.csv', 'text/csv')];
};
H.csv2xlsx = async (it, o) => {
  await lib('xlsx');
  const rows = parseCSV(await txt(it), o.delim).map(r => r.map(v => o.infer === false ? v : infer(v)));
  if (!rows.length) throw new Error('This CSV is empty.');
  const ws = window.XLSX.utils.aoa_to_sheet(rows);
  const wb = window.XLSX.utils.book_new(); window.XLSX.utils.book_append_sheet(wb, ws, 'Sheet1');
  const out = window.XLSX.write(wb, { type: 'array', bookType: 'xlsx' });
  return [{ blob: new Blob([out], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }), name: (it.file ? baseName(it.name) : 'data') + '.xlsx' }];
};
H.xlsx2csv = async (it, o) => {
  const wb = await readWb(it);
  const names = o.all ? wb.SheetNames : [wb.SheetNames[0]];
  return names.map(n => {
    const csv = window.XLSX.utils.sheet_to_csv(wb.Sheets[n], { FS: o.delim === 'tab' ? '\t' : (o.delim || ','), blankrows: false });
    return mk((o.bom !== false ? '﻿' : '') + csv, baseName(it.name) + (o.all && wb.SheetNames.length > 1 ? '-' + n.replace(/[^\w\- ]/g, '_') : '') + '.csv', 'text/csv');
  });
};
H.xlsx2json = async (it, o) => {
  const wb = await readWb(it);
  const conv = n => window.XLSX.utils.sheet_to_json(wb.Sheets[n], { defval: '', raw: true });
  const data = o.all && wb.SheetNames.length > 1 ? Object.fromEntries(wb.SheetNames.map(n => [n, conv(n)])) : conv(wb.SheetNames[0]);
  return [mk(JSON.stringify(data, null, 2), baseName(it.name) + '.json', 'application/json')];
};
H.json2xlsx = async (it) => {
  await lib('xlsx');
  const data = parseJSON(await txt(it));
  const wb = window.XLSX.utils.book_new();
  const isSheets = data && typeof data === 'object' && !Array.isArray(data) && Object.values(data).length && Object.values(data).every(v => Array.isArray(v));
  const add = (name, d) => {
    const rows = jsonToRows(d, true);
    window.XLSX.utils.book_append_sheet(wb, window.XLSX.utils.aoa_to_sheet(rows), name.slice(0, 31) || 'Sheet1');
  };
  if (isSheets) Object.entries(data).forEach(([k, v]) => add(k, v)); else add('Sheet1', data);
  const out = window.XLSX.write(wb, { type: 'array', bookType: 'xlsx' });
  return [{ blob: new Blob([out], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }), name: (it.file ? baseName(it.name) : 'data') + '.xlsx' }];
};
H.xls2xlsx = async (it) => {
  const wb = await readWb(it);
  const out = window.XLSX.write(wb, { type: 'array', bookType: 'xlsx' });
  return [{ blob: new Blob([out], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }), name: baseName(it.name) + '.xlsx' }];
};
H.json2yaml = async (it) => { await lib('yaml'); return [mk(window.jsyaml.dump(parseJSON(await txt(it)), { indent: 2, lineWidth: 120 }), (it.file ? baseName(it.name) : 'data') + '.yaml', 'text/yaml')]; };
H.yaml2json = async (it, o) => {
  await lib('yaml');
  let d; try { d = window.jsyaml.load(await txt(it)); } catch (e) { throw new Error('Invalid YAML: ' + e.message.split('\n')[0]); }
  return [mk(JSON.stringify(d, null, +o.indent || 2), (it.file ? baseName(it.name) : 'data') + '.json', 'application/json')];
};
H.jsonfmt = async (it, o) => {
  const d = parseJSON(await txt(it));
  const sortKeys = v => Array.isArray(v) ? v.map(sortKeys) : (v && typeof v === 'object') ? Object.fromEntries(Object.keys(v).sort().map(k => [k, sortKeys(v[k])])) : v;
  const data = o.sort ? sortKeys(d) : d;
  const out = o.indent === 'min' ? JSON.stringify(data) : JSON.stringify(data, null, o.indent === 'tab' ? '\t' : (+o.indent || 2));
  return [mk(out, (it.file ? baseName(it.name) + '-formatted' : 'formatted') + '.json', 'application/json')];
};
H.xml2json = async (it, o) => {
  const doc = new DOMParser().parseFromString(await txt(it), 'application/xml');
  const err = doc.querySelector('parsererror');
  if (err) throw new Error('Invalid XML: ' + err.textContent.split('\n')[0].slice(0, 160));
  const r = doc.documentElement;
  return [mk(JSON.stringify({ [r.nodeName]: xmlNode(r, o.infer !== false) }, null, 2), (it.file ? baseName(it.name) : 'data') + '.json', 'application/json')];
};
H.json2xml = async (it, o) => {
  let d = parseJSON(await txt(it));
  const rootName = (o.root || 'root').trim() || 'root';
  let body;
  if (d && typeof d === 'object' && !Array.isArray(d) && Object.keys(d).length === 1 && !o.forceRoot) { const k = Object.keys(d)[0]; body = toXml(k, d[k], true, ''); }
  else body = toXml(rootName, Array.isArray(d) ? { item: d } : d, true, '');
  return [mk('<?xml version="1.0" encoding="UTF-8"?>\n' + body, (it.file ? baseName(it.name) : 'data') + '.xml', 'application/xml')];
};
H.csv2html = async (it, o) => {
  const rows = parseCSV(await txt(it), o.delim);
  if (!rows.length) throw new Error('This CSV is empty.');
  const [h, ...b] = rows;
  const t = `<table>\n  <thead>\n    <tr>${h.map(c => `<th>${esc(c)}</th>`).join('')}</tr>\n  </thead>\n  <tbody>\n${b.map(r => `    <tr>${r.map(c => `<td>${esc(c)}</td>`).join('')}</tr>`).join('\n')}\n  </tbody>\n</table>\n`;
  const html = o.fragment ? t : `<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>Table</title>\n<style>body{font:15px system-ui,sans-serif;margin:2rem}table{border-collapse:collapse;width:100%}th,td{border:1px solid #d6d6dc;padding:.5rem .75rem;text-align:left}th{background:#f4f4f6}tr:nth-child(even) td{background:#fafafb}</style>\n</head>\n<body>\n${t}</body>\n</html>\n`;
  return [mk(html, (it.file ? baseName(it.name) : 'table') + '.html', 'text/html')];
};
H.b64 = async (it, o) => {
  const s = await txt(it);
  if (!s.length) throw new Error('Type or paste something first.');
  if (o.dir === 'decode') {
    let t = s.trim().replace(/^data:[^,]*,/, '').replace(/\s+/g, '').replace(/-/g, '+').replace(/_/g, '/');
    let bin; try { bin = atob(t); } catch (e) { throw new Error('That is not valid Base64. Check for missing or extra characters.'); }
    const u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
    return [mk(new TextDecoder().decode(u), 'decoded.txt', 'text/plain')];
  }
  const u = new TextEncoder().encode(s); let bin = ''; u.forEach(b => bin += String.fromCharCode(b));
  let out = btoa(bin); if (o.urlsafe) out = out.replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  return [mk(out, 'encoded.txt', 'text/plain')];
};

/* --- audio / video --- */
H.audio2mp3 = async (it, o, ctx) => {
  const ab = await decodeAudio(it.file);
  const blob = await encodeMp3(ab, +o.kbps || 192, !!o.mono, ctx);
  return [{ blob, name: baseName(it.name) + '.mp3' }];
};
H.audio2wav = async (it) => {
  const ab = await decodeAudio(it.file);
  return [{ blob: encodeWav(ab), name: baseName(it.name) + '.wav' }];
};

/* --- archives & utilities --- */
H.zip = async (items, o, ctx) => {
  await lib('jszip');
  const z = new window.JSZip(); const used = {};
  items.forEach(it => { let n = it.name; if (used[n]) { used[n]++; n = n.replace(/(\.[^.]*)?$/, `-${used[n]}$1`); } else used[n] = 1; z.file(n, it.file); });
  const blob = await z.generateAsync({ type: 'blob', compression: 'DEFLATE', compressionOptions: { level: +o.level || 6 } }, m => ctx.progress(m.percent / 100));
  return [{ blob, name: 'archive.zip' }];
};
H.unzip = async (it, o, ctx) => {
  await lib('jszip');
  let z; try { z = await window.JSZip.loadAsync(it.file); } catch (e) { throw new Error('This does not look like a valid ZIP file (or it is password-protected).'); }
  const files = Object.values(z.files).filter(f => !f.dir);
  if (!files.length) throw new Error('This ZIP file is empty.');
  const out = []; let i = 0;
  for (const f of files) { ctx.progress(i++ / files.length); out.push({ blob: await f.async('blob'), name: f.name.replace(/[\\/]+/g, '_') }); }
  return out;
};
H.qr = async (it, o) => {
  await lib('qr');
  const s = (await txt(it)).trim();
  if (!s) throw new Error('Type a link or some text to turn into a QR code.');
  const opts = { errorCorrectionLevel: o.ec || 'M', margin: +o.margin >= 0 ? +o.margin : 2, width: +o.size || 512, color: { dark: o.fg || '#000000', light: o.bg || '#ffffff' } };
  if (o.fmt === 'svg') { const svg = await window.QRCode.toString(s, { ...opts, type: 'svg' }); return [{ blob: new Blob([svg], { type: 'image/svg+xml' }), name: 'qr-code.svg' }]; }
  const url = await window.QRCode.toDataURL(s, opts);
  const b = await (await fetch(url)).blob();
  return [{ blob: b, name: 'qr-code.png' }];
};

/* ================= UI ================= */
function initConverter(root) {
  const cfg = JSON.parse($('#tool-config').textContent);
  const params = cfg.params || {};
  const mode = cfg.mode || 'file';
  const hasFile = mode !== 'text' && mode !== 'live';
  const hasText = mode === 'text' || mode === 'both' || mode === 'live';
  let queue = [], results = [], busy = false;
  const accept = (cfg.accept || '').split(',').map(s => s.trim().toLowerCase()).filter(Boolean);

  const optHtml = (cfg.opts || []).map(op => {
    const id = 'o_' + op.id, val = op.default;
    let field = '';
    if (op.type === 'range') field = `<input type="range" id="${id}" min="${op.min}" max="${op.max}" step="${op.step || 1}" value="${val}"><output for="${id}">${val}${op.unit || ''}</output>`;
    else if (op.type === 'select') field = `<select id="${id}">${op.choices.map(c => `<option value="${esc(c[0])}"${String(c[0]) === String(val) ? ' selected' : ''}>${esc(c[1])}</option>`).join('')}</select>`;
    else if (op.type === 'checkbox') field = `<label class="chk"><input type="checkbox" id="${id}"${val ? ' checked' : ''}><span>${esc(op.label)}</span></label>`;
    else if (op.type === 'color') field = `<input type="color" id="${id}" value="${val}">`;
    else field = `<input type="${op.type === 'number' ? 'number' : 'text'}" id="${id}" value="${esc(val == null ? '' : val)}" placeholder="${esc(op.placeholder || '')}"${op.min != null ? ` min="${op.min}"` : ''}${op.max != null ? ` max="${op.max}"` : ''} autocomplete="off" inputmode="${op.type === 'number' ? 'numeric' : 'text'}">`;
    const lab = op.type === 'checkbox' ? '' : `<label for="${id}">${esc(op.label)}</label>`;
    return `<div class="opt" data-opt="${op.id}">${lab}${field}${op.hint ? `<small>${esc(op.hint)}</small>` : ''}</div>`;
  }).join('');

  root.innerHTML = `
  <div class="conv-card">
    ${hasFile ? `<div class="drop" tabindex="0" role="button" aria-label="Choose ${esc(cfg.fromLabel)} files">
      <div class="drop-ic" aria-hidden="true"><svg viewBox="0 0 48 48" width="44" height="44" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M24 31V8m0 0-9 9m9-9 9 9"/><path d="M8 29v7a4 4 0 0 0 4 4h24a4 4 0 0 0 4-4v-7"/></svg></div>
      <p class="drop-t"><strong>Drop ${esc(cfg.fromLabel)} ${cfg.multi ? 'files' : 'file'} here</strong></p>
      <p class="drop-s"><button type="button" class="btn primary pick">Choose ${cfg.multi ? 'files' : 'file'}</button><span>or drag &amp; drop${cfg.paste ? ' · paste with Ctrl+V' : ''}</span></p>
      <p class="drop-p"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg> Private: files never leave your device</p>
      <input type="file" class="fi" hidden ${cfg.multi ? 'multiple' : ''} accept="${esc(cfg.accept || '')}">
    </div>` : ''}
    ${hasText ? `<div class="textin"><label for="tin">${esc((cfg.textLabel) || 'Paste your content')}</label><textarea id="tin" spellcheck="false" placeholder="${esc(cfg.placeholder || '')}" rows="${mode === 'live' ? 3 : 9}"></textarea>${cfg.sample ? '<button type="button" class="link sample">Try an example</button>' : ''}</div>` : ''}
    <ul class="queue" aria-live="polite"></ul>
    ${optHtml ? `<fieldset class="opts"><legend>Options</legend>${optHtml}</fieldset>` : ''}
    <div class="actions"><button type="button" class="btn primary big go" disabled>${esc(cfg.cta || 'Convert')}</button><button type="button" class="btn ghost clear" hidden>Start over</button></div>
    <div class="status" role="status" aria-live="polite"></div>
    <div class="results" hidden></div>
  </div>
  <noscript><p class="ns">This converter needs JavaScript. Everything runs in your browser — nothing is uploaded.</p></noscript>`;

  const $q = s => $(s, root);
  const drop = $q('.drop'), fi = $q('.fi'), qEl = $q('.queue'), go = $q('.go'), clearB = $q('.clear'), stat = $q('.status'), resEl = $q('.results'), tin = $q('#tin');

  const getOpts = () => {
    const o = { ...params };
    (cfg.opts || []).forEach(op => {
      const el = $('#o_' + op.id, root); if (!el) return;
      o[op.id] = op.type === 'checkbox' ? el.checked : el.value;
    });
    return o;
  };
  $$('input[type=range]', root).forEach(r => r.addEventListener('input', () => { r.nextElementSibling.textContent = r.value + ((cfg.opts.find(x => 'o_' + x.id === r.id) || {}).unit || ''); }));
  // conditional options
  const applyShow = () => {
    const o = getOpts();
    (cfg.opts || []).forEach(op => { if (!op.showIf) return; const [k, v] = op.showIf; const vis = Array.isArray(v) ? v.includes(String(o[k])) : String(o[k]) === String(v); $(`[data-opt="${op.id}"]`, root).hidden = !vis; });
  };
  root.addEventListener('change', applyShow); applyShow();

  function setStatus(msg, kind) { stat.textContent = msg || ''; stat.dataset.kind = kind || ''; }

  function renderQueue() {
    qEl.innerHTML = queue.map((q, i) => `<li class="qi" data-i="${i}"><span class="qn" title="${esc(q.name)}">${esc(q.name)}</span><span class="qs">${fmtBytes(q.file.size)}</span><span class="qst" data-st="${q.state || ''}">${q.msg || ''}</span><button type="button" class="x" aria-label="Remove ${esc(q.name)}">×</button><i class="bar"><b style="width:${Math.round((q.p || 0) * 100)}%"></b></i></li>`).join('');
    go.disabled = busy || !(queue.length || (hasText && tin && tin.value.trim()));
    drop && drop.classList.toggle('has', queue.length > 0);
  }
  function addFiles(list) {
    const added = []; const bad = [];
    for (const f of list) {
      const e = '.' + extOf(f.name);
      const okExt = !accept.length || accept.includes(e) || (accept.some(a => a.includes('/')) && accept.some(a => a.endsWith('/*') ? f.type.startsWith(a.slice(0, -1)) : a === f.type));
      if (!okExt) { bad.push(f.name); continue; }
      added.push({ file: f, name: f.name });
    }
    if (!cfg.multi) queue = added.slice(0, 1); else queue.push(...added);
    if (bad.length) setStatus(`Skipped ${bad.length} file${bad.length > 1 ? 's' : ''} that ${bad.length > 1 ? 'are' : 'is'} not ${cfg.fromLabel}: ${bad.slice(0, 3).join(', ')}${bad.length > 3 ? '…' : ''}`, 'warn');
    else if (added.length) setStatus('');
    if (added.length) { resEl.hidden = true; results = []; }
    renderQueue();
    if (cfg.autorun && added.length) run();
  }

  if (drop) {
    const pick = () => fi.click();
    $q('.pick').addEventListener('click', e => { e.stopPropagation(); pick(); });
    drop.addEventListener('click', pick);
    drop.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(); } });
    ['dragenter', 'dragover'].forEach(ev => drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.add('over'); }));
    ['dragleave', 'drop'].forEach(ev => drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.remove('over'); }));
    drop.addEventListener('drop', e => addFiles([...e.dataTransfer.files]));
    fi.addEventListener('change', () => { addFiles([...fi.files]); fi.value = ''; });
    D.addEventListener('paste', e => { if (D.activeElement && /TEXTAREA|INPUT/.test(D.activeElement.tagName)) return; const fs = [...(e.clipboardData ? e.clipboardData.files : [])]; if (fs.length) addFiles(fs); });
    qEl.addEventListener('click', e => { const b = e.target.closest('.x'); if (!b || busy) return; queue.splice(+b.closest('.qi').dataset.i, 1); renderQueue(); });
  }
  const sm = $q('.sample'); if (sm) sm.addEventListener('click', () => { tin.value = cfg.sample; tin.dispatchEvent(new Event('input')); if (mode !== 'live') tin.focus(); });
  if (tin && mode !== 'live') tin.addEventListener('input', renderQueue);
  if (mode === 'live') { let t; const live = () => { clearTimeout(t); t = setTimeout(() => { if (tin.value.trim()) run(); else { resEl.hidden = true; setStatus(''); } }, 350); }; tin.addEventListener('input', live); root.addEventListener('change', live); }

  async function run() {
    if (busy) return;
    const o = getOpts();
    let items;
    const pasted = hasText && tin.value.trim() ? [{ text: tin.value, name: 'pasted', file: null }] : [];
    if (hasFile && queue.length) items = queue.map(q => ({ ...q })); else if (pasted.length) items = pasted;
    else { setStatus(hasFile ? 'Choose a file first.' : 'Type or paste something first.', 'warn'); return; }
    busy = true; go.disabled = true; results = []; resEl.hidden = true; clearB.hidden = true;
    const notes = new Set(); const errors = [];
    const t0 = performance.now();
    const hf = H[cfg.handler];
    if (!hf) { setStatus('This tool is not available right now.', 'err'); busy = false; return; }
    try {
      if (cfg.combine) {
        setStatus(`Working… 0%`, 'busy');
        const ctx = { progress: p => setStatus(`Working… ${Math.round(p * 100)}%`, 'busy'), note: m => notes.add(m) };
        const r = await hf(items, o, ctx);
        results.push(...r);
        queue.forEach(q => q.state = 'ok');
      } else {
        for (let i = 0; i < items.length; i++) {
          const it = items[i], qi = queue[i];
          const ctx = {
            progress: p => { if (qi) { qi.p = p; const b = $(`.qi[data-i="${i}"] .bar b`, root); if (b) b.style.width = Math.round(p * 100) + '%'; } setStatus(`Converting ${items.length > 1 ? `file ${i + 1} of ${items.length}` : ''}… ${Math.round(p * 100)}%`, 'busy'); },
            note: m => notes.add(m)
          };
          if (qi) { qi.state = 'work'; qi.msg = 'Working…'; qi.p = 0.02; renderQueue(); }
          setStatus(`Converting ${items.length > 1 ? `file ${i + 1} of ${items.length}` : ''}…`, 'busy');
          try {
            await tick();
            const r = await hf(it, o, ctx);
            r.forEach(x => { x.src = it.name; });
            results.push(...r);
            if (qi) { qi.state = 'ok'; qi.msg = 'Done'; qi.p = 1; }
          } catch (e) {
            console.error(e);
            errors.push(e.message || String(e));
            if (qi) { qi.state = 'err'; qi.msg = 'Failed'; qi.p = 0; }
          }
          renderQueue();
        }
      }
    } catch (e) { console.error(e); errors.push(e.message || String(e)); }
    busy = false;
    renderQueue();
    const secs = ((performance.now() - t0) / 1000).toFixed(1);
    if (results.length) setStatus(`Done in ${secs}s${errors.length ? ` — ${errors.length} file${errors.length > 1 ? 's' : ''} could not be converted` : ''}.`, errors.length ? 'warn' : 'ok');
    else setStatus('', '');
    renderResults(notes, errors);
    clearB.hidden = false;
    if (results.length && window.chTrack) window.chTrack('tool_used', { tool: cfg.slug });
  }

  function renderResults(notes, errors) {
    const urls = [];
    const origTotal = queue.reduce((a, q) => a + q.file.size, 0);
    const outTotal = results.reduce((a, r) => a + r.blob.size, 0);
    let h = '';
    errors.forEach(m => { h += `<div class="msg err" role="alert">${esc(m)}</div>`; });
    notes.forEach(m => { h += `<div class="msg note">${esc(m)}</div>`; });
    if (results.length) {
      h += `<div class="rhead"><h3>Your ${results.length > 1 ? results.length + ' files are' : 'file is'} ready</h3>${hasFile && origTotal && cfg.showDelta ? `<span class="delta">${fmtBytes(origTotal)} → ${fmtBytes(outTotal)} (${outTotal <= origTotal ? '−' : '+'}${Math.abs(Math.round((1 - outTotal / origTotal) * 100))}%)</span>` : ''}</div>`;
      h += '<ul class="rlist">' + results.map((r, i) => {
        const isImg = /^image\//.test(r.blob.type) && !/icon/.test(r.blob.type);
        const u = isImg ? URL.createObjectURL(r.blob) : ''; if (u) urls.push(u);
        return `<li class="ri"><span class="th">${isImg ? `<img src="${u}" alt="" loading="lazy">` : `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/></svg>`}</span><span class="rn" title="${esc(r.name)}">${esc(r.name)}<small>${fmtBytes(r.blob.size)}${r.note ? ' · ' + esc(r.note) : ''}</small></span><button type="button" class="btn primary dl" data-i="${i}">Download</button></li>`;
      }).join('') + '</ul>';
      const tr = results.find(r => r.text != null && r.text.length < 400000);
      if (tr && results.length === 1) h += `<div class="preview"><div class="ph"><span>Preview</span><button type="button" class="link copy">Copy to clipboard</button></div><textarea readonly spellcheck="false" rows="10">${esc(tr.text)}</textarea></div>`;
      if (results.length > 1) h += `<button type="button" class="btn ghost zipall">Download all as ZIP</button>`;
      const rel = (cfg.related || []).slice(0, 4);
      if (rel.length) h += `<div class="next"><span>What next?</span>${rel.map(r => `<a href="${BASE}/${r[0]}/">${esc(r[1])}</a>`).join('')}</div>`;
    }
    resEl.innerHTML = h; resEl.hidden = !h;
    resEl._urls = urls;
    if (results.length && mode !== 'live') resEl.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }
  function download(blob, name) {
    const a = D.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; D.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }
  resEl.addEventListener('click', async e => {
    const dl = e.target.closest('.dl'); if (dl) { const r = results[+dl.dataset.i]; download(r.blob, r.name); return; }
    if (e.target.closest('.zipall')) {
      await lib('jszip'); const z = new window.JSZip(); const used = {};
      results.forEach(r => { let n = r.name; if (used[n]) { used[n]++; n = n.replace(/(\.[^.]*)?$/, `-${used[n]}$1`); } else used[n] = 1; z.file(n, r.blob); });
      download(await z.generateAsync({ type: 'blob' }), 'converthive-files.zip'); return;
    }
    const cp = e.target.closest('.copy');
    if (cp) { const t = $('.preview textarea', resEl).value; try { await navigator.clipboard.writeText(t); cp.textContent = 'Copied ✓'; } catch (_) { $('.preview textarea', resEl).select(); D.execCommand('copy'); cp.textContent = 'Copied ✓'; } setTimeout(() => cp.textContent = 'Copy to clipboard', 1800); }
  });
  go.addEventListener('click', run);
  clearB.addEventListener('click', () => { queue = []; results = []; (resEl._urls || []).forEach(URL.revokeObjectURL); resEl.hidden = true; resEl.innerHTML = ''; setStatus(''); if (tin) tin.value = ''; clearB.hidden = true; renderQueue(); });
  renderQueue();
  window.__converthive = { run, addFiles, results: () => results };
}

/* ---------- site chrome ---------- */
function initChrome() {
  const tb = $('#theme');
  const SUN = '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M18.7 5.3l-1.6 1.6M6.9 17.1l-1.6 1.6"/>';
  const MOON = '<path d="M21 13A9 9 0 1 1 11 3a7 7 0 0 0 10 10z"/>';
  const effTheme = () => D.documentElement.dataset.theme || (window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  const paintTheme = () => {
    if (!tb) return;
    const dark = effTheme() === 'dark', svg = $('svg', tb);
    if (svg) svg.innerHTML = dark ? SUN : MOON;
    tb.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
    tb.title = dark ? 'Switch to light mode' : 'Switch to dark mode';
  };
  paintTheme();
  if (window.matchMedia) { try { matchMedia('(prefers-color-scheme: dark)').addEventListener('change', paintTheme); } catch (_) { /* old browser */ } }
  if (tb) tb.addEventListener('click', () => {
    const cur = effTheme() === 'dark' ? 'light' : 'dark';
    D.documentElement.dataset.theme = cur;
    try { localStorage.setItem('ch-theme', cur); } catch (_) { /* ignore */ }
    paintTheme();
  });
  const menu = $('#menu-btn'), nav = $('#site-nav');
  if (menu) menu.addEventListener('click', () => { const o = nav.classList.toggle('open'); menu.setAttribute('aria-expanded', o); });
  // tool finder (home + hub pages + header search)
  $$('[data-finder]').forEach(box => {
    const input = $('input', box), cards = $$('[data-card]');
    const empty = $('#no-results');
    const apply = () => {
      const q = input.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      let shown = 0;
      cards.forEach(c => { const hay = c.dataset.card; const ok = q.every(t => hay.includes(t)); c.hidden = !ok; if (ok) shown++; });
      $$('[data-group]').forEach(g => { g.hidden = !$$('[data-card]', g).some(c => !c.hidden); });
      if (empty) empty.hidden = shown > 0;
    };
    input.addEventListener('input', apply);
    try { const q0 = new URLSearchParams(location.search).get('q'); if (q0) { input.value = q0; apply(); } } catch (_) { /* ignore */ }
    D.addEventListener('keydown', e => { if (e.key === '/' && !/INPUT|TEXTAREA|SELECT/.test((D.activeElement || {}).tagName || '')) { e.preventDefault(); input.focus(); } });
  });
  $$('[data-tab]').forEach(b => b.addEventListener('click', () => {
    $$('[data-tab]').forEach(x => x.setAttribute('aria-pressed', x === b));
    const t = b.dataset.tab;
    $$('[data-group]').forEach(g => { g.hidden = !(t === 'all' || g.dataset.group === t); });
    const i = $('[data-finder] input'); if (i) { i.value = ''; $$('[data-card]').forEach(c => c.hidden = false); }
  }));
}

window.CH = { loadImage, drawCanvas, fmtBytes, esc, jpegFit, jpegSetDpi, jpegPad, baseName, toBlob, encodeCanvas, extOf };
D.addEventListener('DOMContentLoaded', () => {
  initChrome();
  const root = $('#converter');
  if (root && $('#tool-config') && JSON.parse($('#tool-config').textContent).engine !== 'studio') initConverter(root);
});
})();

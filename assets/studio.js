/* ConvertHive Studio: crop/resize photos and clean up signatures to exact application requirements.
   Runs entirely in the browser. Requires app.js (window.CH). */
(() => {
'use strict';
const D = document;
const $ = (s, r = D) => r.querySelector(s);
const $$ = (s, r = D) => [...r.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const IN = { mm: 25.4, cm: 2.54, in: 1 };
const toPx = (v, unit, dpi) => unit === 'px' ? Math.max(1, Math.round(v)) : Math.max(1, Math.round(v / IN[unit] * dpi));
const kbText = kb => kb >= 1024 ? (+(kb / 1024).toFixed(2)) + ' MB' : (+(+kb).toFixed(1)) + ' KB';
const fmtB = b => b >= 1048576 ? (b / 1048576).toFixed(2) + ' MB' : (b / 1024).toFixed(b < 102400 ? 1 : 0) + ' KB';
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const cvs = (w, h) => { const c = D.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); return c; };

const PHOTO_PRESETS = [
  { id: 'custom', label: 'Custom size' },
  { id: 'p1', label: 'Passport 35 × 45 mm (UK, EU, India, Australia print)', w: 35, h: 45, unit: 'mm', dpi: 300 },
  { id: 'p2', label: 'US passport / visa 2 × 2 in (600 × 600 px)', w: 600, h: 600, unit: 'px', dpi: 300 },
  { id: 'p3', label: 'Canada passport 50 × 70 mm', w: 50, h: 70, unit: 'mm', dpi: 300 },
  { id: 'p4', label: 'China visa 33 × 48 mm', w: 33, h: 48, unit: 'mm', dpi: 300 },
  { id: 'p5', label: 'Exam photo 3.5 × 4.5 cm', w: 3.5, h: 4.5, unit: 'cm', dpi: 300 },
  { id: 'p6', label: 'Stamp size 2 × 2.5 cm', w: 2, h: 2.5, unit: 'cm', dpi: 300 },
  { id: 'p7', label: 'Postcard 4 × 6 in', w: 4, h: 6, unit: 'in', dpi: 300 },
];
const SIG_PRESETS = [
  { id: 'custom', label: 'Custom size' },
  { id: 's1', label: 'IBPS signature 140 × 60 px', w: 140, h: 60, unit: 'px', dpi: 200, copies: 1 },
  { id: 's2', label: 'SSC signature 6 × 2 cm', w: 6, h: 2, unit: 'cm', dpi: 300, copies: 1 },
  { id: 's3', label: 'UPSC signature 400 × 400 px (3 signatures)', w: 400, h: 400, unit: 'px', dpi: 200, copies: 3 },
  { id: 's4', label: 'Standard 300 × 100 px', w: 300, h: 100, unit: 'px', dpi: 200, copies: 1 },
  { id: 's5', label: 'Wide 600 × 200 px', w: 600, h: 200, unit: 'px', dpi: 200, copies: 1 },
];

function rotateCanvas(c, deg) {
  const d = ((deg % 360) + 360) % 360; if (!d) return c;
  const o = cvs(d === 180 ? c.width : c.height, d === 180 ? c.height : c.width), x = o.getContext('2d');
  x.translate(o.width / 2, o.height / 2); x.rotate(d * Math.PI / 180); x.drawImage(c, -c.width / 2, -c.height / 2);
  return o;
}

/* ---------------- signature cleanup ---------------- */
function prepSignature(src) {
  const s = Math.min(1, 1600 / Math.max(src.width, src.height));
  const w = Math.max(2, Math.round(src.width * s)), h = Math.max(2, Math.round(src.height * s));
  const c = cvs(w, h), x = c.getContext('2d', { willReadFrequently: true });
  x.fillStyle = '#fff'; x.fillRect(0, 0, w, h); x.drawImage(src, 0, 0, w, h);
  const d = x.getImageData(0, 0, w, h).data, n = w * h, lum = new Float32Array(n);
  for (let i = 0, j = 0; i < n; i++, j += 4) lum[i] = 0.299 * d[j] + 0.587 * d[j + 1] + 0.114 * d[j + 2];
  // paper brightness map: shrink, take local max (ignores ink), then smooth-scale back up
  const bw = Math.max(6, Math.round(w / 24)), bh = Math.max(6, Math.round(h / 24));
  const sc = cvs(bw, bh), sx = sc.getContext('2d', { willReadFrequently: true });
  sx.imageSmoothingQuality = 'high'; sx.drawImage(c, 0, 0, bw, bh);
  const sd = sx.getImageData(0, 0, bw, bh).data, small = new Float32Array(bw * bh);
  for (let i = 0, j = 0; i < small.length; i++, j += 4) small[i] = 0.299 * sd[j] + 0.587 * sd[j + 1] + 0.114 * sd[j + 2];
  const dil = new Float32Array(small.length);
  for (let y = 0; y < bh; y++) for (let xx = 0; xx < bw; xx++) {
    let m = 0;
    for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) { const yy = y + dy, x2 = xx + dx; if (yy >= 0 && yy < bh && x2 >= 0 && x2 < bw) m = Math.max(m, small[yy * bw + x2]); }
    dil[y * bw + xx] = m;
  }
  const norm = new Float32Array(n);
  for (let y = 0; y < h; y++) {
    const fy = clamp((y + 0.5) * bh / h - 0.5, 0, bh - 1), y0 = Math.floor(fy), y1 = Math.min(bh - 1, y0 + 1), ty = fy - y0;
    for (let xx = 0; xx < w; xx++) {
      const fx = clamp((xx + 0.5) * bw / w - 0.5, 0, bw - 1), x0 = Math.floor(fx), x1 = Math.min(bw - 1, x0 + 1), tx = fx - x0;
      const b = (dil[y0 * bw + x0] * (1 - tx) + dil[y0 * bw + x1] * tx) * (1 - ty) + (dil[y1 * bw + x0] * (1 - tx) + dil[y1 * bw + x1] * tx) * ty;
      norm[y * w + xx] = lum[y * w + xx] / Math.max(b, 40);
    }
  }
  return { w, h, norm };
}
function inkFrom(prep, sens, bold, rgb) {
  const { w, h, norm } = prep, n = w * h;
  const t1 = 0.62 + (sens / 100) * 0.33, t0 = Math.max(0.15, t1 - 0.28), k = 1 + bold * 0.5;
  const c = cvs(w, h), x = c.getContext('2d'), id = x.createImageData(w, h), d = id.data;
  const rows = new Uint32Array(h), cols = new Uint32Array(w);
  for (let i = 0; i < n; i++) {
    let a = clamp((t1 - norm[i]) / (t1 - t0), 0, 1); a = Math.min(1, a * k);
    const j = i * 4; d[j] = rgb[0]; d[j + 1] = rgb[1]; d[j + 2] = rgb[2]; d[j + 3] = a * 255;
    if (a > 0.5) { rows[(i / w) | 0]++; cols[i % w]++; }
  }
  x.putImageData(id, 0, 0);
  let top = 0, bot = h - 1, left = 0, right = w - 1;
  while (top < h && rows[top] < 2) top++;
  while (bot > top && rows[bot] < 2) bot--;
  while (left < w && cols[left] < 2) left++;
  while (right > left && cols[right] < 2) right--;
  if (top >= bot || left >= right) return null;
  const bw = right - left + 1, bh = bot - top + 1, o = cvs(bw, bh);
  o.getContext('2d').drawImage(c, left, top, bw, bh, 0, 0, bw, bh);
  return o;
}
function composeSignature(ink, W, H, o) {
  const c = cvs(W, H), x = c.getContext('2d');
  if (!o.transparent) { x.fillStyle = '#ffffff'; x.fillRect(0, 0, W, H); }
  x.imageSmoothingQuality = 'high';
  const pad = Math.round(Math.min(W, H) * o.pad / 100), copies = Math.max(1, o.copies | 0);
  const slotH = (H - 2 * pad) / copies, gap = copies > 1 ? slotH * 0.12 : 0;
  const sc = Math.min((W - 2 * pad) / ink.width, (slotH - gap) / ink.height);
  const dw = ink.width * sc, dh = ink.height * sc;
  for (let k = 0; k < copies; k++) x.drawImage(ink, (W - dw) / 2, pad + k * slotH + (slotH - dh) / 2, dw, dh);
  return c;
}

/* ---------------- rule checks ---------------- */
function reqDims(r) {
  const p = [];
  if (r.exactW) p.push(`${r.exactW} × ${r.exactH} px`);
  else if (r.minW && r.maxW) p.push(`${r.minW}${r.minH ? '×' + r.minH : ''} to ${r.maxW}${r.maxH ? '×' + r.maxH : ''} px`);
  else if (r.minW) p.push(`at least ${r.minW} × ${r.minH || '?'} px`);
  else if (r.maxW) p.push(`at most ${r.maxW} × ${r.maxH || '?'} px`);
  if (r.square) p.push('square');
  if (r.ratio) p.push(`${r.ratio[0]}:${r.ratio[1]} ratio`);
  return p.join(', ');
}
function runChecks(r, out) {
  const list = [];
  if (r.exactW || r.minW || r.maxW || r.square || r.ratio) {
    let ok = true;
    if (r.exactW) ok = out.w === r.exactW && out.h === r.exactH;
    if (r.minW && out.w < r.minW) ok = false;
    if (r.minH && out.h < r.minH) ok = false;
    if (r.maxW && out.w > r.maxW) ok = false;
    if (r.maxH && out.h > r.maxH) ok = false;
    if (r.square && out.w !== out.h) ok = false;
    if (r.ratio && Math.abs(out.w / out.h - r.ratio[0] / r.ratio[1]) > 0.01) ok = false;
    list.push({ ok, soft: !!r.soft, label: 'Dimensions', yours: `${out.w} × ${out.h} px`, req: (r.soft ? 'preferred ' : '') + reqDims(r) });
  }
  if (r.minKB || r.maxKB) {
    const kb = out.bytes / 1024; let ok = true;
    if (r.minKB && kb < r.minKB) ok = false;
    if (r.maxKB && kb > r.maxKB) ok = false;
    const req = r.minKB && r.maxKB ? `${kbText(r.minKB)} to ${kbText(r.maxKB)}` : r.maxKB ? `${kbText(r.maxKB)} or less` : `${kbText(r.minKB)} or more`;
    list.push({ ok, label: 'File size', yours: fmtB(out.bytes), req });
  }
  if (r.formats) list.push({ ok: r.formats.includes(out.type), label: 'File type', yours: out.type.toUpperCase().replace('JPEG', 'JPG'), req: r.formats.map(f => f.toUpperCase().replace('JPEG', 'JPG')).join(' or ') });
  if (r.dpi) list.push({ ok: out.type === 'jpeg' && out.dpi === r.dpi, label: 'Resolution', yours: out.type === 'jpeg' ? `${out.dpi || '—'} DPI` : 'n/a', req: `${r.dpi} DPI` });
  return list;
}

/* ---------------- UI ---------------- */
function build(el, cfg) {
  const sig = cfg.kind === 'signature';
  const presets = cfg.editable ? (sig ? SIG_PRESETS : PHOTO_PRESETS) : [];
  const fmts = cfg.formats && cfg.formats.length ? cfg.formats : ['jpeg', 'png'];
  el.innerHTML = `
  <div class="st-head"><strong>${esc(cfg.label)}</strong>${cfg.specLine ? `<span class="st-spec">${esc(cfg.specLine)}</span>` : ''}</div>
  ${cfg.note ? `<p class="st-note">${esc(cfg.note)}</p>` : ''}
  <details class="st-adv"${cfg.editable ? ' open' : ''}><summary>Size &amp; limits ${cfg.editable ? '' : '(already set from the official rules)'}</summary>
    <div class="st-grid">
      ${presets.length ? `<label class="wide">Preset<select data-f="preset">${presets.map(p => `<option value="${p.id}">${esc(p.label)}</option>`).join('')}</select></label>` : ''}
      <label>Width<input data-f="w" type="number" step="any" min="1"></label>
      <label>Height<input data-f="h" type="number" step="any" min="1"></label>
      <label>Unit<select data-f="unit"><option>px</option><option>mm</option><option>cm</option><option>in</option></select></label>
      <label>DPI<input data-f="dpi" type="number" min="50" max="1200"></label>
      <label>Max size (KB)<input data-f="maxKB" type="number" min="1" placeholder="No limit"></label>
      <label>Min size (KB)<input data-f="minKB" type="number" min="0" placeholder="None"></label>
      <label>File type<select data-f="fmt">${fmts.map(f => `<option value="${f}">${f === 'jpeg' ? 'JPG' : 'PNG'}</option>`).join('')}</select></label>
      ${sig ? '' : '<label>Background<input data-f="bg" type="color" value="#ffffff"></label>'}
    </div>
    <p class="st-px" data-f="pxinfo"></p>
  </details>
  <div class="st-body">
    <div class="st-left">
      <div class="drop st-drop" tabindex="0" role="button" aria-label="Choose ${sig ? 'signature' : 'photo'} image">
        <div class="drop-ic" aria-hidden="true"><svg viewBox="0 0 48 48" width="40" height="40" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M24 31V8m0 0-9 9m9-9 9 9"/><path d="M8 29v7a4 4 0 0 0 4 4h24a4 4 0 0 0 4-4v-7"/></svg></div>
        <p class="drop-t"><strong>${sig ? 'Add a photo or scan of your signature' : 'Add your photo'}</strong></p>
        <p class="drop-s"><button type="button" class="btn primary pick">Choose image</button><span>or drag &amp; drop (JPG, PNG, WebP, HEIC)</span></p>
        <p class="drop-p">Private: nothing leaves your device</p>
        <input type="file" class="fi" hidden accept="image/*,.heic,.heif">
      </div>
      <div class="st-stage" hidden>
        <div class="st-cvwrap"><canvas class="st-cv" aria-label="${sig ? 'Signature preview' : 'Crop preview: drag to move, scroll or pinch to zoom'}"></canvas></div>
        ${sig ? `
        <div class="st-tools">
          <label>Sensitivity<input type="range" data-f="sens" min="0" max="100" value="50"></label>
          <label>Boldness<input type="range" data-f="bold" min="0" max="4" step="0.1" value="1"></label>
          <label>Padding<input type="range" data-f="pad" min="0" max="25" value="6"></label>
          <label>Copies<input type="number" data-f="copies" min="1" max="5" value="1"></label>
          <label>Ink<select data-f="ink"><option value="0,0,0">Black</option><option value="10,20,90">Dark blue</option><option value="20,20,60">Blue-black</option></select></label>
          ${fmts.includes('png') ? '<label class="chk2"><input type="checkbox" data-f="transp"> Transparent background (PNG)</label>' : ''}
          <div class="st-btns"><button type="button" class="btn" data-a="rl">↺ Rotate</button><button type="button" class="btn" data-a="rr">Rotate ↻</button></div>
        </div>` : `
        <div class="st-tools">
          <label>Zoom<input type="range" data-f="zoom" min="1" max="5" step="0.01" value="1"></label>
          <div class="st-btns"><button type="button" class="btn" data-a="rl">↺</button><button type="button" class="btn" data-a="rr">↻</button><button type="button" class="btn" data-a="reset">Reset</button></div>
          <label>Mode<select data-f="mode"><option value="fill">Fill frame (crop)</option><option value="fit">Fit whole image</option></select></label>
          ${cfg.head ? '<label class="chk2"><input type="checkbox" data-f="guide" checked> Show head-size guide</label>' : ''}
        </div>
        <p class="st-hint">Drag the picture to position it. Scroll, pinch or use the slider to zoom.</p>`}
        <button type="button" class="link" data-a="change">Choose a different image</button>
      </div>
    </div>
    <div class="st-right">
      <button type="button" class="btn primary big st-go" disabled>Create ${sig ? 'signature' : 'photo'} file</button>
      <div class="st-status" role="status" aria-live="polite"></div>
      <div class="st-out" hidden></div>
    </div>
  </div>
  ${cfg.manual && cfg.manual.length ? `<div class="st-manual"><h4>Check these yourself (a tool cannot judge them)</h4><ul>${cfg.manual.map(m => `<li><label><input type="checkbox"> ${esc(m)}</label></li>`).join('')}</ul></div>` : ''}`;
}

function init(el) {
  const cfg = JSON.parse(el.dataset.studio);
  const C = window.CH;
  build(el, cfg);
  const f = n => $(`[data-f="${n}"]`, el);
  const sig = cfg.kind === 'signature';
  const S = { src: null, srcRot: null, rot: 0, z: 1, ox: 0, oy: 0, name: 'image', prep: null, ink: null, k: 1 };
  const out = $('.st-out', el), status = $('.st-status', el), go = $('.st-go', el), cv = $('.st-cv', el), stage = $('.st-stage', el), drop = $('.st-drop', el);

  // ---- initial values
  f('w').value = cfg.w; f('h').value = cfg.h; f('unit').value = cfg.unit || 'px'; f('dpi').value = cfg.dpi || (cfg.unit === 'px' ? '' : 300);
  if (cfg.maxKB) f('maxKB').value = cfg.maxKB; if (cfg.minKB) f('minKB').value = cfg.minKB;
  f('fmt').value = (cfg.formats && cfg.formats[0]) || 'jpeg';
  if (f('bg') && cfg.bg) f('bg').value = cfg.bg;
  if (f('mode') && cfg.mode) f('mode').value = cfg.mode;
  if (sig && cfg.copies) f('copies').value = cfg.copies;

  const spec = () => {
    const unit = f('unit').value, dpi = +f('dpi').value || 300;
    const W = toPx(+f('w').value || 1, unit, dpi), H = toPx(+f('h').value || 1, unit, dpi);
    return { W, H, unit, dpi, maxB: Math.round((+f('maxKB').value || 0) * 1024), minB: Math.round((+f('minKB').value || 0) * 1024), fmt: f('fmt').value, bg: f('bg') ? f('bg').value : '#ffffff' };
  };
  const pxinfo = () => { const s = spec(); f('pxinfo').textContent = `Output: ${s.W} × ${s.H} px${s.unit !== 'px' ? ` (${f('w').value} × ${f('h').value} ${s.unit} at ${s.dpi} DPI)` : ''}`; };

  // ---- load
  async function load(file) {
    if (!file) return;
    status.textContent = 'Loading…'; out.hidden = true;
    try {
      const L = await C.loadImage(file);
      const k = Math.min(1, 3600 / Math.max(L.w, L.h));
      const c = cvs(L.w * k, L.h * k); const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(L.img, 0, 0, c.width, c.height);
      URL.revokeObjectURL(L.url);
      S.src = c; S.rot = 0; S.z = 1; S.ox = 0; S.oy = 0; S.name = C.baseName(file.name);
      drop.hidden = true; stage.hidden = false; go.disabled = false; status.textContent = '';
      refreshSource(true);
    } catch (e) { status.textContent = e.message; status.dataset.kind = 'err'; }
  }
  function refreshSource(resetView) {
    S.srcRot = rotateCanvas(S.src, S.rot);
    if (sig) { S.prep = prepSignature(S.srcRot); drawSig(); }
    else { if (resetView) { S.z = 1; S.ox = 0; S.oy = 0; if (f('zoom')) f('zoom').value = 1; } drawPhoto(); }
  }

  // ---- photo stage
  function geom() {
    const s = spec(); const k = Math.min(460 / s.W, 440 / s.H); S.k = k;
    return { s, k, dw: Math.max(40, s.W * k), dh: Math.max(40, s.H * k) };
  }
  function layout(s) {
    const iw = S.srcRot.width, ih = S.srcRot.height;
    const base = f('mode').value === 'fit' ? Math.min(s.W / iw, s.H / ih) : Math.max(s.W / iw, s.H / ih);
    const w = iw * base * S.z, h = ih * base * S.z;
    const mx = Math.max(0, (w - s.W) / 2), my = Math.max(0, (h - s.H) / 2);
    if (f('mode').value === 'fill') { S.ox = clamp(S.ox, -mx, mx); S.oy = clamp(S.oy, -my, my); }
    else { S.ox = clamp(S.ox, -s.W, s.W); S.oy = clamp(S.oy, -s.H, s.H); }
    return { x: (s.W - w) / 2 + S.ox, y: (s.H - h) / 2 + S.oy, w, h };
  }
  function drawPhoto() {
    if (!S.srcRot) return;
    const { s, k, dw, dh } = geom();
    cv.width = Math.round(dw); cv.height = Math.round(dh);
    const x = cv.getContext('2d'); x.fillStyle = s.bg; x.fillRect(0, 0, cv.width, cv.height);
    const L = layout(s); x.imageSmoothingQuality = 'high';
    x.drawImage(S.srcRot, L.x * k * (cv.width / (s.W * k)), L.y * k * (cv.height / (s.H * k)), L.w * k * (cv.width / (s.W * k)), L.h * k * (cv.height / (s.H * k)));
    if (cfg.head && f('guide') && f('guide').checked) {
      const [a, b] = cfg.head, hh = cv.height * (a + b) / 2, cy = cv.height * 0.46;
      x.save(); x.strokeStyle = 'rgba(255,255,255,.95)'; x.lineWidth = 2; x.setLineDash([7, 5]); x.shadowColor = 'rgba(0,0,0,.6)'; x.shadowBlur = 3;
      x.beginPath(); x.ellipse(cv.width / 2, cy, hh * 0.38, hh / 2, 0, 0, Math.PI * 2); x.stroke();
      x.setLineDash([]); x.globalAlpha = .55; x.beginPath(); x.moveTo(0, cv.height * 0.46 - cv.height * b / 2); x.lineTo(cv.width, cv.height * 0.46 - cv.height * b / 2); x.moveTo(0, cv.height * 0.46 + cv.height * b / 2); x.lineTo(cv.width, cv.height * 0.46 + cv.height * b / 2); x.stroke(); x.restore();
    }
    x.strokeStyle = 'rgba(0,0,0,.25)'; x.strokeRect(.5, .5, cv.width - 1, cv.height - 1);
    pxinfo();
  }
  function renderPhoto(s) {
    const c = cvs(s.W, s.H), x = c.getContext('2d'); x.fillStyle = s.bg; x.fillRect(0, 0, s.W, s.H); x.imageSmoothingQuality = 'high';
    const L = layout(s);
    // step-down scaling for sharper results on big downsizes
    let srcC = S.srcRot; const ratio = L.w / srcC.width;
    while (ratio < 0.5 && srcC.width * 0.5 > L.w) { const t = cvs(srcC.width / 2, srcC.height / 2); const tx = t.getContext('2d'); tx.imageSmoothingQuality = 'high'; tx.drawImage(srcC, 0, 0, t.width, t.height); srcC = t; }
    x.drawImage(srcC, L.x, L.y, L.w, L.h);
    return c;
  }
  // ---- signature
  function sigOpts() { return { sens: +f('sens').value, bold: +f('bold').value, pad: +f('pad').value, copies: +f('copies').value || 1, transparent: !!(f('transp') && f('transp').checked), rgb: f('ink').value.split(',').map(Number) }; }
  function renderSig() {
    const s = spec(), o = sigOpts();
    const ink = inkFrom(S.prep, o.sens, o.bold, o.rgb);
    if (!ink) return null;
    return composeSignature(ink, s.W, s.H, { ...o, transparent: o.transparent });
  }
  let sigT = 0;
  function drawSig() {
    cancelAnimationFrame(sigT);
    sigT = requestAnimationFrame(() => {
      const c = renderSig(); const s = spec();
      cv.classList.toggle('chk', sigOpts().transparent);
      if (!c) { cv.width = 300; cv.height = 80; const x = cv.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, 300, 80); x.fillStyle = '#a05a00'; x.font = '14px sans-serif'; x.fillText('No signature found. Try higher sensitivity.', 12, 44); pxinfo(); return; }
      const k = Math.min(460 / s.W, 300 / s.H); cv.width = Math.round(s.W * k); cv.height = Math.round(s.H * k);
      const x = cv.getContext('2d'); x.imageSmoothingQuality = 'high'; x.clearRect(0, 0, cv.width, cv.height); x.drawImage(c, 0, 0, cv.width, cv.height);
      x.strokeStyle = 'rgba(0,0,0,.25)'; x.strokeRect(.5, .5, cv.width - 1, cv.height - 1);
      pxinfo();
    });
  }
  const redraw = () => sig ? drawSig() : drawPhoto();

  // ---- interactions
  drop.addEventListener('click', e => { if (!e.target.closest('input')) $('.fi', el).click(); });
  drop.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); $('.fi', el).click(); } });
  $('.fi', el).addEventListener('change', e => { load(e.target.files[0]); e.target.value = ''; });
  ['dragenter', 'dragover'].forEach(ev => drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(ev => drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.remove('over'); }));
  drop.addEventListener('drop', e => load(e.dataTransfer.files[0]));
  $('[data-a="change"]', el).addEventListener('click', () => { stage.hidden = true; drop.hidden = false; go.disabled = true; out.hidden = true; });
  $$('[data-a]', el).forEach(b => b.addEventListener('click', () => {
    const a = b.dataset.a;
    if (a === 'rl' || a === 'rr') { S.rot += a === 'rl' ? -90 : 90; refreshSource(true); }
    if (a === 'reset') { S.z = 1; S.ox = S.oy = 0; f('zoom').value = 1; drawPhoto(); }
  }));
  $$('input,select', el).forEach(i => { if (i.dataset.f && !['preset', 'fmt'].includes(i.dataset.f)) i.addEventListener('input', () => { if (i.dataset.f === 'zoom') S.z = +i.value; redraw(); if (['w', 'h', 'unit', 'dpi'].includes(i.dataset.f)) pxinfo(); }); });
  const pre = f('preset');
  if (pre) pre.addEventListener('change', () => {
    const p = (sig ? SIG_PRESETS : PHOTO_PRESETS).find(x => x.id === pre.value); if (!p || !p.w) return;
    f('w').value = p.w; f('h').value = p.h; f('unit').value = p.unit; f('dpi').value = p.dpi; if (sig && p.copies) f('copies').value = p.copies; redraw();
  });
  if (!sig) {
    const pts = new Map(); let pinch = 0;
    cv.style.touchAction = 'none';
    cv.addEventListener('pointerdown', e => { cv.setPointerCapture(e.pointerId); pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); pinch = 0; });
    cv.addEventListener('pointermove', e => {
      if (!pts.has(e.pointerId)) return;
      const prev = pts.get(e.pointerId); const cur = { x: e.clientX, y: e.clientY };
      if (pts.size === 2) {
        pts.set(e.pointerId, cur); const [a, b] = [...pts.values()]; const d = Math.hypot(a.x - b.x, a.y - b.y);
        if (pinch) { S.z = clamp(S.z * d / pinch, 1, 5); f('zoom').value = S.z; } pinch = d; drawPhoto(); return;
      }
      const rect = cv.getBoundingClientRect(), sc = cv.width / rect.width / S.k;
      S.ox += (cur.x - prev.x) * sc; S.oy += (cur.y - prev.y) * sc; pts.set(e.pointerId, cur); drawPhoto();
    });
    ['pointerup', 'pointercancel'].forEach(ev => cv.addEventListener(ev, e => { pts.delete(e.pointerId); pinch = 0; }));
    cv.addEventListener('wheel', e => { e.preventDefault(); S.z = clamp(S.z * (e.deltaY < 0 ? 1.08 : 1 / 1.08), 1, 5); f('zoom').value = S.z; drawPhoto(); }, { passive: false });
  }
  ['w', 'h', 'unit', 'dpi'].forEach(n => f(n).addEventListener('input', pxinfo));
  pxinfo();
  const fmtSel = f('fmt'); fmtSel.addEventListener('change', () => { const t = f('transp'); if (t) { if (fmtSel.value === 'png') { /* ok */ } else { t.checked = false; } redraw(); } });
  if (f('transp')) f('transp').addEventListener('change', () => { if (f('transp').checked) { if ([...fmtSel.options].some(o => o.value === 'png')) fmtSel.value = 'png'; } redraw(); });

  // ---- create file
  go.addEventListener('click', async () => {
    if (!S.srcRot) return;
    go.disabled = true; status.textContent = 'Creating…'; status.dataset.kind = 'busy'; out.hidden = true;
    await new Promise(r => setTimeout(r, 20));
    try {
      const s = spec(); let c;
      if (sig) { c = renderSig(); if (!c) throw new Error('No signature found in this image. Increase Sensitivity or use a clearer photo.'); }
      else c = renderPhoto(s);
      let blob, type = s.fmt, padded = false, scaledNote = '';
      if (s.fmt === 'png') blob = await C.encodeCanvas(c, 'image/png');
      else {
        const r = await C.jpegFit(c, { maxB: s.maxB, minB: s.minB, dpi: s.dpi });
        if (!r) throw new Error(`Cannot get this image under ${fmtB(s.maxB)} at ${s.W} × ${s.H} px. If the official rules allow it, reduce the dimensions; otherwise use a simpler photo with a plain background.`);
        blob = new Blob([r.data], { type: 'image/jpeg' }); padded = r.padded;
      }
      show(blob, { w: c.width, h: c.height, bytes: blob.size, type: type === 'jpeg' ? 'jpeg' : 'png', dpi: s.dpi }, padded);
      status.textContent = ''; status.dataset.kind = '';
    } catch (e) { status.textContent = e.message; status.dataset.kind = 'err'; console.error(e); }
    go.disabled = false;
  });

  function show(blob, o, padded) {
    const url = URL.createObjectURL(blob), checks = cfg.rules ? runChecks(cfg.rules, o) : [];
    const allOk = checks.every(c => c.ok || c.soft);
    const ext = o.type === 'jpeg' ? 'jpg' : 'png';
    const name = `${cfg.fileName || S.name}.${ext}`;
    out.innerHTML = `
      <div class="st-prev"><img src="${url}" alt="Your finished file" class="${sigOpts_t()}"></div>
      <p class="st-meta"><strong>${o.w} × ${o.h} px</strong> · ${fmtB(o.bytes)} · ${ext.toUpperCase()}${o.type === 'jpeg' ? ` · ${o.dpi} DPI` : ''}</p>
      ${checks.length ? `<ul class="st-checks">${checks.map(c => `<li class="${c.ok || c.soft ? 'ok' : 'bad'}"><span class="ic">${c.ok ? '✓' : c.soft ? '!' : '✗'}</span><span><strong>${esc(c.label)}</strong>: ${esc(c.yours)} <em>(required: ${esc(c.req)})</em></span></li>`).join('')}</ul>
      <p class="st-verdict ${allOk ? 'ok' : 'bad'}">${allOk ? 'Meets every rule the tool can measure.' : 'One or more rules are not met yet. Adjust the size/limits above or try another image.'}</p>` : ''}
      ${padded ? '<p class="st-padnote">The file was smaller than the minimum size, so invisible padding was added. The picture itself is unchanged.</p>' : ''}
      <a class="btn primary big st-dl" href="${url}" download="${esc(name)}">Download ${ext.toUpperCase()}</a>`;
    out.hidden = false;
    out.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }
  function sigOpts_t() { return sig && sigOpts().transparent ? 'chk' : ''; }
}

D.addEventListener('DOMContentLoaded', () => { $$('.studio').forEach(init); });
})();

/* Feedback form: posts to Web3Forms, which emails the message to the site owner.
   The owner's email address is not stored anywhere on this website. */
(function () {
  'use strict';
  var form = document.getElementById('fb-form'); if (!form) return;
  var C = window.CH_CFG || {}, status = document.getElementById('fb-status'), btn = form.querySelector('button[type=submit]');
  var q = new URLSearchParams(location.search);
  if (q.get('tool') && form.elements.tool) form.elements.tool.value = q.get('tool');
  if (!C.fb) { form.querySelectorAll('input,select,textarea,button').forEach(function (x) { x.disabled = true; }); status.className = 'fb-status warn'; status.textContent = 'The feedback form is not available right now. Please try again later.'; return; }
  function msg(t, c) { status.className = 'fb-status ' + (c || ''); status.textContent = t; }
  var stars = form.querySelectorAll('.fb-stars button'), rating = form.elements.rating;
  stars.forEach(function (s, i) {
    s.addEventListener('click', function () { rating.value = String(i + 1); paint(); });
  });
  function paint() { var r = +rating.value || 0; stars.forEach(function (s, i) { s.classList.toggle('on', i < r); s.setAttribute('aria-pressed', i < r ? 'true' : 'false'); }); }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var f = form.elements;
    if (f.botcheck.checked) return;
    if (!f.message.value.trim() || f.message.value.trim().length < 10) { msg('Please write at least a sentence or two so we can understand.', 'err'); f.message.focus(); return; }
    if (!f.name.value.trim()) { msg('Please enter your name.', 'err'); f.name.focus(); return; }
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.email.value.trim())) { msg('Please enter a valid email address so we can reply.', 'err'); f.email.focus(); return; }
    if (!f.agree.checked) { msg('Please tick the box to confirm you agree to us using your details to respond.', 'err'); return; }
    btn.disabled = true; msg('Sending…');
    var body = {
      access_key: C.fb,
      subject: 'ConvertHive feedback: ' + f.type.value + (f.tool.value ? ' (' + f.tool.value.trim() + ')' : ''),
      from_name: 'ConvertHive feedback form',
      name: f.name.value.trim(), email: f.email.value.trim(),
      type: f.type.value, rating: f.rating.value ? f.rating.value + ' / 5' : 'not given',
      tool: f.tool.value.trim() || 'not given',
      message: f.message.value.trim(),
      page: location.href, language: navigator.language || '', screen: (screen.width + 'x' + screen.height),
      botcheck: ''
    };
    fetch('https://api.web3forms.com/submit', { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().catch(function () { return { success: false }; }); })
      .then(function (j) {
        if (j && j.success) {
          form.reset(); paint(); form.hidden = true;
          var ok = document.getElementById('fb-done'); if (ok) { ok.hidden = false; ok.focus(); }
          if (window.chTrack) window.chTrack('feedback_sent', { type: body.type });
        } else { msg('Sorry, that did not go through. Please try again in a moment.', 'err'); btn.disabled = false; }
      })
      .catch(function () { msg('Could not reach the server. Check your connection and try again.', 'err'); btn.disabled = false; });
  });
})();

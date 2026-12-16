/* The Eleven — site forms post to the Eleven Go High Level inbound-webhook workflow.
   Sent form-encoded (no CORS preflight; the reply is opaque by design). Spam guard: a hidden
   trap field and a minimum fill time. If sending fails, the note offers an email to John. */
(function(){
  var GHL = 'https://services.leadconnectorhq.com/hooks/K81CPxVZPuSjjTsPnmcO/webhook-trigger/44465675-bbc4-44b1-bc95-dacfa4d63d57'; // Congaree and Penn sub-account: The Eleven Website Leads workflow
  var EMAIL = 'john@cabanalane.com';
  // Text alert to John's cell: relay workflow in the Crane Island sub-account (uses its phone number; saves no contacts)
  var TEXT_RELAY = 'https://services.leadconnectorhq.com/hooks/f1Lpo6jS4WzRAIKu3vt3/webhook-trigger/9e38728c-be40-4264-bb62-5eddcd670173';
  function finish(f, btn, ok, mail){
    var done = f.querySelector('.done');
    if (done && done.dataset.ok === undefined) done.dataset.ok = done.innerHTML;
    f.classList.add('sent'); f.classList.toggle('failed', !ok);
    if (ok){ btn.disabled = true; btn.innerHTML = 'Sent <span aria-hidden="true">&#10003;</span>'; done.innerHTML = done.dataset.ok; }
    else {
      btn.disabled = false; btn.textContent = 'Try again';
      done.textContent = '';
      var sp = document.createElement('span'); sp.textContent = 'Your message didn’t go through. ';
      var a = document.createElement('a'); a.href = mail; a.textContent = 'Email John directly';
      sp.appendChild(a); sp.appendChild(document.createTextNode(', or call or text 843.475.6686.'));
      done.appendChild(sp);
    }
    try { done.scrollIntoView({block:'nearest', behavior:'smooth'}); } catch(e){}
  }
  document.querySelectorAll('form.eleven-form').forEach(function(f){
    var trap = document.createElement('input');
    trap.type = 'text'; trap.name = 'website_url'; trap.tabIndex = -1; trap.autocomplete = 'off';
    trap.setAttribute('aria-hidden','true'); trap.style.cssText = 'position:absolute;left:-9999px;width:1px;height:1px;opacity:0';
    f.appendChild(trap);
    var opened = Date.now();
    f.addEventListener('submit', function(e){
      e.preventDefault();
      f.querySelectorAll('[required]').forEach(function(i){ i.setAttribute('aria-invalid', i.checkValidity() ? 'false' : 'true'); });
      if (!f.checkValidity()){ f.reportValidity(); return; }
      var btn = f.querySelector('button[type=submit]');
      var data = {}, fd = new FormData(f);
      fd.forEach(function(v,k){ if (k === 'website_url') return; v = String(v).trim(); data[k] = data[k] ? data[k] + ', ' + v : v; });
      var parts = (data.name || '').split(/\s+/); data.first_name = parts.shift() || ''; data.last_name = parts.join(' ');
      data.form = f.dataset.form; data.page = location.href.split('#')[0]; data.page_title = document.title;
      data.source = 'elevenjacksonville.com website'; data.submitted_at = new Date().toISOString();
      var mail = 'mailto:' + EMAIL + '?subject=' + encodeURIComponent('The Eleven: ' + data.form) +
        '&body=' + encodeURIComponent(Object.keys(data).map(function(k){ return k + ': ' + data[k]; }).join('\n'));
      if (trap.value || Date.now() - opened < 2500){ finish(f, btn, true, mail); return; }
      if (typeof gtag === 'function') gtag('event', 'generate_lead', {form_type: data.form});
      if (!GHL){ finish(f, btn, false, mail); return; }
      btn.disabled = true; btn.textContent = 'Sending…';
      try { fetch(TEXT_RELAY, {method:'POST', mode:'no-cors', keepalive:true, body:new URLSearchParams(data)}).catch(function(){}); } catch(e){}
      fetch(GHL, {method:'POST', mode:'no-cors', body:new URLSearchParams(data)})
        .then(function(){ finish(f, btn, true, mail); })
        .catch(function(){ finish(f, btn, false, mail); });
    });
  });
})();

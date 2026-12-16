/* The Eleven — Google Analytics lead events (GA4 G-8GHDRP9964) */
(function(){
  function send(name, params){ if (typeof gtag === 'function') gtag('event', name, params || {}); }
  document.addEventListener('click', function(e){
    var a = e.target.closest && e.target.closest('a,button');
    if (!a) return;
    var href = a.getAttribute('href') || '';
    var label = (a.textContent || '').trim().replace(/\s+/g,' ').slice(0,80);
    var where = (a.closest('section[id],header,footer') || {}).id || (a.closest('footer') ? 'footer' : a.closest('header') ? 'header' : '');
    if (href.indexOf('tel:') === 0) send('call_click', {link_text: label, section: where});
    else if (href.indexOf('sms:') === 0) send('text_click', {link_text: label, section: where});
    else if (href.indexOf('mailto:') === 0) send('email_click', {link_text: label, section: where});
    else if (/google\.[a-z.]+\/maps|maps\.app\.goo\.gl|maps\.apple/.test(href)) send('directions_click', {link_text: label, section: where});
    else if (/schedule a tour|walk the land|book a tour/i.test(label)) send('tour_click', {link_text: label, section: where});
    else if (a.closest('.loc-bar,.loc-viewer')) send('location_map_view', {control: a.id || label});
  }, true);
  document.addEventListener('play', function(e){
    if (e.target && e.target.tagName === 'VIDEO') send('film_play', {video_title: 'The Eleven film'});
    if (e.target && e.target.tagName === 'AUDIO') send('audio_play', {});
  }, true);
})();

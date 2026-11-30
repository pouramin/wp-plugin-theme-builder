// browser_checks.js - behaviour checks for the motion module, run in a real browser.
//
// Serve a theme built with `scaffold.py ... --motion` from WordPress (Playground recipe: references/qa-and-delivery.md),
// put assets/motion/demo.html in a page, open it with the browser tab VISIBLE (a hidden tab throttles animation
// frames and gives false results), paste this file into the console, read the JSON. Every check is a boolean named
// for what must be true; `all_pass` is the AND of them. Nothing is stored or sent anywhere.
//
// Scrolling is forced to 'instant' so a theme with smooth anchors enabled (scroll-behavior: smooth) is measured fairly.
//
// What it does not cover: how the effects look (screenshots), Elementor's own editor, touch devices, and a real
// OS-level reduced-motion setting (it is emulated: matchMedia is overridden and the CSS media query is forced on).
(async () => {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const $ = (id) => document.getElementById(id);
  const cs = (e) => getComputedStyle(e);
  const checks = {};
  const note = {};
  const ok = (name, v) => { checks[name] = !!v; };
  const hidden = (e, w = window) => {
    const c = w.getComputedStyle(e);
    return +c.opacity === 0 || (c.translate !== 'none' && Math.abs(parseFloat(c.translate.split(' ').pop())) > 0.5) || /inset\(0px (100%|0px 0px 100%)/.test(c.clipPath) || /inset\(0px 100%/.test(c.clipPath);
  };
  const fetchPage = async () => (await fetch(location.pathname + location.search)).text();
  const iframeFrom = (html, sandbox) => new Promise((res) => {
    const f = document.createElement('iframe');
    f.style.cssText = 'position:fixed;inset:0;width:1000px;height:700px;opacity:0;pointer-events:none';
    if (sandbox) f.setAttribute('sandbox', 'allow-same-origin');
    f.onload = () => res(f);
    f.srcdoc = html.replace('<head>', '<head><base href="' + location.origin + '/">');
    document.body.appendChild(f);
  });
  const motionCssUrl = [...document.querySelectorAll('link[rel=stylesheet]')].map((l) => l.href).find((h) => /motion\.css/.test(h));

  // 0. the module is loaded and ready
  ok('module_loaded_and_ready', document.documentElement.classList.contains('has-motion') && document.documentElement.classList.contains('mo-ready') && !!motionCssUrl);

  // 1. initial hidden states, in both directions (the demo has an LTR and an RTL section)
  ok('reveal_hidden_before_scroll', hidden($('r-up')) && hidden($('r-start')));
  ok('slide_start_is_mirrored_in_rtl', cs($('r-start')).translate.startsWith('-') && !cs($('fa-start')).translate.startsWith('-'));
  ok('image_wipe_origin_is_mirrored_in_rtl', /inset\(0px 100% 0px 0px\)/.test(cs($('img-wipe')).clipPath) && /inset\(0px 0px 0px 100%\)/.test(cs($('fa-img')).clipPath));

  // 2. text splitting: Latin letters split with a screen-reader copy; Persian only into words, never letters
  ok('latin_chars_split_with_sr_copy', $('t-chars').querySelectorAll('.mo-c').length > 5 && !!$('t-chars').querySelector('.mo-sr'));
  ok('persian_chars_falls_back_to_words', $('fa-chars').querySelectorAll('.mo-c').length === 0 && $('fa-chars').querySelectorAll('.mo-w').length >= 3);
  ok('persian_words_keep_zwnj_inside_one_word', [...$('fa-words').querySelectorAll('.mo-w')].some((w) => w.textContent.includes('‌')));
  ok('lines_get_line_indexes', new Set([...$('t-lines').querySelectorAll('.mo-w')].map((w) => w.style.getPropertyValue('--mo-i'))).size >= 2);

  // 3. scrolling reveals
  for (const id of ['r-up', 'r-start', 'fa-start', 'img-wipe', 'fa-img']) { $(id).scrollIntoView({ block: 'center', behavior: 'instant' }); await sleep(1600); }
  ok('reveals_play_on_scroll', !hidden($('r-up')) && !hidden($('r-start')) && !hidden($('fa-start')));
  ok('image_wipe_completes', cs($('img-wipe')).clipPath === 'inset(0px)' && cs($('fa-img')).clipPath === 'inset(0px)');

  // 4. counters: animate, end on the value, follow the element's language
  const frames = []; $('c-plain').scrollIntoView({ block: 'center', behavior: 'instant' });
  for (let i = 0; i < 9; i++) { await sleep(220); frames.push($('c-plain').textContent); }
  note.counter_frames = frames;
  ok('counter_animates_then_ends_on_value', new Set(frames).size > 3 && frames[frames.length - 1] === '1200');
  $('fa-count').scrollIntoView({ block: 'center', behavior: 'instant' }); await sleep(2000);
  ok('persian_counter_uses_persian_digits', /^[۰-۹٬]+$/.test($('fa-count').textContent));
  ok('counter_keeps_suffix_and_grouping', $('c-group').textContent === '12,500+' && $('c-dec').textContent === '4.8');

  // 5. typed text (graphemes; Persian too)
  $('typed').scrollIntoView({ block: 'center', behavior: 'instant' }); const seen = new Set(); for (let i = 0; i < 14; i++) { await sleep(150); seen.add($('typed').textContent); }
  $('fa-typed').scrollIntoView({ block: 'center', behavior: 'instant' }); const seenFa = new Set(); for (let i = 0; i < 14; i++) { await sleep(150); seenFa.add($('fa-typed').textContent); }
  ok('typed_text_changes', seen.size > 3 && seenFa.size > 3);

  // 6. marquee: clones are hidden from assistive tech, and the direction mirrors
  const dirOf = async (id) => { const t = $(id).querySelector('.mo-marquee__track'); $(id).scrollIntoView({ block: 'center', behavior: 'instant' }); await sleep(200); const xs = []; for (let i = 0; i < 4; i++) { xs.push(new DOMMatrix(cs(t).transform).m41); await sleep(100); } return xs[3] - xs[0]; };
  const dEn = await dirOf('marquee'); const dFa = await dirOf('fa-marquee');
  note.marquee_deltas = [Math.round(dEn), Math.round(dFa)];
  ok('marquee_ltr_moves_left_rtl_moves_right', dEn < 0 && dFa > 0);
  ok('marquee_clones_are_aria_hidden_and_inert', [...$('marquee').querySelectorAll('[data-mo-clone]')].every((c) => c.getAttribute('aria-hidden') === 'true' && c.hasAttribute('inert')) && $('marquee').querySelectorAll('[data-mo-clone]').length >= 1);

  // 7. parallax follows the scroll
  const py = () => parseFloat(($('par').style.translate || '0').split(' ').pop()) || 0; // "0px" or "0 12px": the vertical part is last
  $('par').scrollIntoView({ block: 'center', behavior: 'instant' }); await sleep(300); const p0 = py();
  window.scrollBy({ top: 150, behavior: 'instant' }); await sleep(300); const p1 = py();
  note.parallax = [p0, p1]; ok('parallax_moves_with_scroll', Math.abs(p1 - p0) > 5);

  // 8. pointer effects (only on fine pointers)
  if (matchMedia('(pointer: fine)').matches) {
    const m = $('mag'); m.scrollIntoView({ block: 'center', behavior: 'instant' }); await sleep(200); const b = m.getBoundingClientRect();
    m.dispatchEvent(new PointerEvent('pointermove', { clientX: b.left + b.width / 2 + 40, clientY: b.top + b.height / 2, pointerType: 'mouse', bubbles: true }));
    const moved = m.style.transform; m.dispatchEvent(new PointerEvent('pointerleave'));
    ok('magnetic_button_follows_pointer_then_resets', /translate\(/.test(moved) && m.style.transform === '');
  } else note.pointer = 'coarse pointer: magnetic/cursor checks skipped';

  // 9. failure modes, in throw-away iframes
  const html = await fetchPage();
  const css = await (await fetch(motionCssUrl)).text();
  let f = await iframeFrom(html.replace(/<script[^>]*motion\.js[^>]*><\/script>/, ''));
  const target = (fr) => fr.contentDocument.getElementById('r-up');
  ok('failsafe_precondition_content_hidden', hidden(target(f), f.contentWindow));
  await sleep(3200);
  const e1 = target(f); ok('failsafe_reveals_everything_when_script_never_runs', +f.contentWindow.getComputedStyle(e1).opacity === 1 && Math.abs(parseFloat(f.contentWindow.getComputedStyle(e1).translate.split(' ').pop()) || 0) < 0.5);
  f.remove();
  f = await iframeFrom(html.replace(/<link[^>]*motion\.css[^>]*>/, '<style>' + css.replace(/\(prefers-reduced-motion: reduce\)/g, 'all') + '</style>').replace('<head>', '<head><script>var _m=window.matchMedia;window.matchMedia=function(q){return /reduced-motion: reduce/.test(q)?{matches:true,addListener(){},addEventListener(){}}:_m.call(window,q)}</script>'));
  await sleep(700);
  ok('reduced_motion_shows_everything_and_adds_no_class', !f.contentDocument.documentElement.classList.contains('has-motion') && !hidden(target(f), f.contentWindow) && !hidden(f.contentDocument.getElementById('fa-words'), f.contentWindow));
  f.remove();
  f = await iframeFrom(html, true); await sleep(300);
  ok('no_javascript_shows_everything', !hidden(target(f), f.contentWindow) && !f.contentDocument.documentElement.classList.contains('has-motion'));
  f.remove();
  const prev = await (await fetch(location.pathname + '?elementor-preview=1')).text();
  ok('elementor_preview_gets_no_motion', !/has-motion/.test(prev) && !/motion\.(js|css)/.test(prev));

  return JSON.stringify({ all_pass: Object.values(checks).every(Boolean), failed: Object.keys(checks).filter((k) => !checks[k]), checks, note }, null, 1);
})();

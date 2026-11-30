// effects.js - read-only "which motion effects does this front end use, and how" fingerprint.
//
// Run unchanged on every demo, in the page's own context. Like fingerprint.js it stores no page text, markup or code:
// it returns counts, library names and flags. It fetches only the public scripts and stylesheets the page already
// loads (first 16 of each, 1.5 MB each) and scans them for effect keywords.
//
// Question it answers (docs/MOTION-STUDY.md): which entrance effects, scroll effects, pointer effects and loaders do
// marketplace themes ship, with which libraries, and do they respect reduced motion?
(async () => {
  const q = (s) => document.querySelectorAll(s).length;
  const uniq = (a) => [...new Set(a)];
  const same = (u) => { try { return new URL(u).host === location.host; } catch (e) { return false; } };
  const scripts = uniq([...document.scripts].map((s) => s.src).filter(Boolean));
  const sheets = uniq([...document.querySelectorAll('link[rel=stylesheet]')].map((l) => l.href));
  const g = window;

  // ---- libraries present as globals
  const libs = {
    gsap: g.gsap ? g.gsap.version : null,
    ScrollTrigger: !!g.ScrollTrigger, SplitText: !!g.SplitText, ScrollSmoother: !!g.ScrollSmoother, ScrollToPlugin: !!g.ScrollToPlugin,
    lenis: !!g.Lenis || q('.lenis') > 0, locomotive: !!g.LocomotiveScroll || q('[data-scroll-container]') > 0,
    swiper: !!g.Swiper, slick: !!(g.jQuery && g.jQuery.fn && g.jQuery.fn.slick), owl: !!(g.jQuery && g.jQuery.fn && g.jQuery.fn.owlCarousel),
    wow: !!g.WOW, aos: !!g.AOS, scrollreveal: !!g.ScrollReveal, animejs: !!g.anime, three: !!g.THREE, lottie: !!g.lottie,
    barba: !!g.barba, swup: !!g.Swup, typed: !!g.Typed, splitting: !!g.Splitting, vanillatilt: !!g.VanillaTilt,
    jquery: g.jQuery ? g.jQuery.fn.jquery : null, elementorFrontend: !!g.elementorFrontend,
  };

  // ---- effects visible in the DOM (classes and attributes only)
  const cls = (re) => q('[class]') ? [...document.querySelectorAll('[class]')].filter((e) => re.test(String(e.className))).length : 0;
  const dom = {
    elementor_entrance: q('.elementor-invisible, [data-settings*="_animation"]'),
    elementor_motion_fx: q('[data-settings*="motion_fx"]'),
    elementor_marquee_or_ticker: q('.elementor-widget-marquee, .elementor-widget-ticker, [class*="marquee"], [class*="ticker"]'),
    wow_classes: q('.wow'), aos_attrs: q('[data-aos]'),
    animate_css_classes: cls(/(^|\s)animate__|(^|\s)animated(\s|$)/),
    fade_or_reveal_classes: cls(/(fade|reveal)[-_]?(in|up|anim|text|img)?|(^|\s)(tp|has)_fade/i),
    split_text_nodes: q('.char, .word, .line, [class*="split-"], [class*="splitting"], [data-splitting]'),
    parallax_nodes: q('[class*="parallax"], [data-parallax], [data-speed], [data-lag], [data-rellax]'),
    marquee_nodes: q('[class*="marquee"], [class*="ticker"], [class*="text-scroll"], [class*="infinite-scroll"]'),
    counter_nodes: q('[class*="counter"], [class*="odometer"], [data-count], [data-to], [data-purecounter-end]'),
    typed_nodes: q('[class*="typed"], [class*="typewriter"], [class*="typing"]'),
    tilt_or_magnetic: q('[data-tilt], [class*="tilt"], [class*="magnet"]'),
    cursor_follower: q('[class*="cursor"]:not(html):not(body):not(.fa)') ,
    hover_image_reveal: q('[class*="hover-img"], [class*="hover-image"], [class*="hover_reveal"], [class*="img-reveal"], [class*="image-reveal"]'),
    horizontal_scroll: q('[class*="horizontal-scroll"], [class*="hscroll"], [class*="h-scroll"]'),
    pinned_or_sticky_stack: q('[class*="pin-"], [class*="pinned"], [class*="sticky-stack"], [class*="stack-card"]'),
    video_background: q('video[autoplay], .elementor-background-video-container'),
    lottie_or_canvas: q('canvas, lottie-player, dotlottie-player, [class*="lottie"]'),
    preloader: q('[class*="preloader" i], [id*="preloader" i], [class*="page-loader" i], [class*="pageloader" i]'),
    smooth_scroll_wrapper: q('#smooth-wrapper, #smooth-content, .lenis, [data-scroll-container], .smooth-scroll'),
  };

  // ---- keyword scan of the page's own scripts and stylesheets (counts only)
  const jsKw = {
    gsap_calls: /gsap\.(?:to|from|fromTo|set|timeline)\(/g, scrolltrigger_use: /ScrollTrigger\.(?:create|batch|matchMedia)|scrollTrigger\s*:/g,
    scrub: /scrub\s*:/g, pin: /pin\s*:\s*(?:true|["'])/g, splittext_use: /new\s+SplitText|SplitText\.create/g,
    clip_path_anim: /clipPath|clip-path/g, intersection_observer: /IntersectionObserver/g,
    mousemove_handlers: /(?:mousemove|pointermove)/g, magnetic: /magnet/gi, tilt: /tilt/gi, cursor_follow: /cursor(?:Follow|-follower|Dot|Ring|Inner|Outer)|custom-?cursor/gi,
    lerp_or_raf: /requestAnimationFrame/g, counters: /countUp|counterUp|purecounter|odometer/gi, typed: /Typed\(|typewriter/gi,
    marquee: /marquee/gi, horizontal_scroll: /xPercent|horizontal-?scroll/gi, matchMedia_reduced: /prefers-reduced-motion/g,
    preloader: /preloader|page-?loader/gi, window_load_wait: /(?:window|\$\(window\))\.(?:on\(\s*["']load|load\()|addEventListener\(\s*["']load/g,
    resize_handlers: /addEventListener\(\s*["']resize|\.on\(\s*["']resize/g, scroll_handlers: /addEventListener\(\s*["']scroll|\.on\(\s*["']scroll|\.scroll\(/g,
  };
  const cssKw = {
    keyframes: /@keyframes\s/g, transitions: /transition\s*:/g, clip_path: /clip-path/g, mix_blend: /mix-blend-mode/g,
    sticky: /position\s*:\s*sticky/g, scroll_timeline: /animation-timeline|scroll-timeline|view-timeline/g, view_transition: /view-transition/g,
    reduced_motion_query: /prefers-reduced-motion/g, will_change: /will-change/g, backdrop: /backdrop-filter/g, scroll_snap: /scroll-snap/g,
    marquee_keyframes: /@keyframes\s+[\w-]*(?:marquee|ticker|scroll-x|slide-x)[\w-]*/gi, hover_pointer_media: /@media[^{]*hover\s*:\s*hover|pointer\s*:\s*fine/g,
  };
  const tally = (o, t, kw) => { for (const [k, re] of Object.entries(kw)) { const c = (t.match(re) || []).length; if (c) o[k] = (o[k] || 0) + c; } };
  const js = {}, css = {}; let js_files = 0, js_kb = 0, css_files = 0, css_kb = 0;
  for (const u of scripts.filter(same).slice(0, 16)) { try { const t = (await (await fetch(u, { credentials: 'omit' })).text()).slice(0, 1500000); js_files++; js_kb += t.length / 1024; tally(js, t, jsKw); } catch (e) {} }
  for (const u of sheets.filter(same).slice(0, 16)) { try { const t = (await (await fetch(u, { credentials: 'omit' })).text()).slice(0, 1500000); css_files++; css_kb += t.length / 1024; tally(css, t, cssKw); } catch (e) {} }

  // ---- behaviour right now
  const pre = [...document.querySelectorAll('[class*="preloader" i],[id*="preloader" i]')].filter((e) => { const s = getComputedStyle(e); return s.display !== 'none' && s.visibility !== 'hidden' && +s.opacity > 0.05; }).length;
  const nav = performance.getEntriesByType('navigation')[0] || {};
  const paint = Object.fromEntries(performance.getEntriesByType('paint').map((p) => [p.name, Math.round(p.startTime)]));
  const inline_hidden = [...document.querySelectorAll('body *')].filter((e) => { const s = getComputedStyle(e); return +s.opacity === 0 && s.visibility !== 'hidden' && e.getBoundingClientRect().height > 20; }).length;

  return JSON.stringify({
    url: location.origin + location.pathname, theme: uniq(scripts.concat(sheets).map((u) => (u.match(/\/themes\/([^/?#]+)/) || [])[1]).filter(Boolean)),
    libs, dom, js, css, scanned: { js_files, js_kb: Math.round(js_kb), css_files, css_kb: Math.round(css_kb), js_total_listed: scripts.length, css_total_listed: sheets.length },
    now: { preloader_still_visible: pre, zero_opacity_blocks_in_view_or_not: inline_hidden, dcl_ms: Math.round(nav.domContentLoadedEventEnd || 0), load_ms: Math.round(nav.loadEventEnd || 0), paint },
    page_height: document.documentElement.scrollHeight,
  });
})();

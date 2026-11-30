// fingerprint.js - read-only fingerprint of a WordPress front end, run unchanged on every demo.
//
// Run it in the page's own context (browser dev console or an automation `evaluate`). It only inspects the loaded
// DOM and fetches the public stylesheets the page already loads (up to 14 files, 1.5 MB each). It logs in nowhere,
// submits nothing, and stores no page text, markup or CSS: it returns counts, slugs and flags only.
//
// Questions it answers (see docs/MARKET-STUDY.md): block theme or classic + builder? which theme / plugins?
// how is RTL done (dir, rtl stylesheet, physical vs logical CSS)? which fonts and from where? Persian digits and
// Jalali dates? a few cheap quality signals (skip link, landmarks, lang, request count, jQuery).
(async () => {
  const q = (s) => document.querySelectorAll(s).length;
  const html = document.documentElement;
  const res = performance.getEntriesByType('resource');
  const urls = res.map((r) => r.name).concat([...document.querySelectorAll('link[href],script[src],img[src]')].map((e) => e.href || e.src));
  const uniq = (a) => [...new Set(a)];
  const slugs = (re) => uniq(urls.map((u) => (u.match(re) || [])[1]).filter(Boolean));
  const themes = slugs(/\/wp-content\/themes\/([^/?#]+)/);
  const plugins = slugs(/\/wp-content\/plugins\/([^/?#]+)/);
  const body = document.body.className || '';
  const gen = document.querySelector('meta[name=generator]');

  // ---- architecture
  const arch = {
    block_theme: q('.wp-site-blocks') > 0 || q('header.wp-block-template-part,footer.wp-block-template-part') > 0,
    elementor: q('[class*="elementor-"]') > 0,
    elementor_location_header: q('.elementor-location-header') > 0,
    wpbakery: q('[class*="vc_row"],[class*="wpb_"]') > 0,
    divi: q('[class*="et_pb_"]') > 0,
    beaver: q('[class*="fl-builder"]') > 0,
    bricks_or_oxygen: q('[class*="brxe-"],[class*="ct-section"]') > 0,
    gutenberg_blocks_in_content: q('[class*="wp-block-"]') > 0,
    woocommerce: /woocommerce/.test(body) || q('.woocommerce') > 0,
  };

  // ---- RTL mechanics
  const links = [...document.querySelectorAll('link[rel=stylesheet]')].map((l) => l.href);
  const rtl = {
    html_dir: html.getAttribute('dir'),
    html_lang: html.getAttribute('lang'),
    body_has_rtl_class: /\brtl\b/.test(body),
    rtl_stylesheet_files: links.filter((h) => /(^|[-/.])rtl([-.]|\.css)/i.test(h.split('?')[0])).length,
  };
  const css = { files_fetched: 0, files_skipped: 0, physical: 0, logical: 0, rtl_selectors: 0, letter_spacing_nonzero: 0 };
  const fontFaces = [];
  const sameOrCors = [];
  for (const href of uniq(links).slice(0, 14)) {
    try {
      const r = await fetch(href, { credentials: 'omit' });
      if (!r.ok) throw new Error(r.status);
      const t = (await r.text()).slice(0, 1500000);
      css.files_fetched++;
      css.physical += (t.match(/(?:margin|padding|border)-(?:left|right)\s*:|(?:^|[;{\s])(?:left|right)\s*:\s*[-\d.]|float\s*:\s*(?:left|right)|text-align\s*:\s*(?:left|right)/g) || []).length;
      css.logical += (t.match(/(?:margin|padding|border)-inline|inset-inline|text-align\s*:\s*(?:start|end)|float\s*:\s*inline-(?:start|end)|margin-block|padding-block/g) || []).length;
      css.rtl_selectors += (t.match(/\.rtl\b|\[dir=["']?rtl|:dir\(rtl\)|html\[dir/g) || []).length;
      css.letter_spacing_nonzero += (t.match(/letter-spacing\s*:\s*(?!0[;}\s]|normal|inherit|initial|unset)[-\d.]/g) || []).length;
      for (const m of t.matchAll(/@font-face\s*\{[^}]*\}/g)) {
        const fam = (m[0].match(/font-family\s*:\s*["']?([^;"'}]+)/) || [])[1];
        const src = (m[0].match(/url\(["']?([^)"']+)/) || [])[1];
        if (fam) fontFaces.push({ family: fam.trim(), host: src ? new URL(src, href).host : null });
      }
    } catch (e) { css.files_skipped++; }
  }
  const loadedFonts = uniq([...document.fonts].filter((f) => f.status === 'loaded').map((f) => f.family.replace(/["']/g, '')));
  const fonts = {
    loaded_families: loadedFonts.slice(0, 12),
    body_font_stack: getComputedStyle(document.body).fontFamily.slice(0, 120),
    face_hosts: uniq(fontFaces.map((f) => f.host).filter(Boolean)).slice(0, 8),
    google_fonts_used: urls.some((u) => /fonts\.(googleapis|gstatic)\.com/.test(u)),
    font_files: res.filter((r) => /\.(woff2?|ttf|otf)(\?|$)/i.test(r.name)).length,
  };

  // ---- Persian features (visible text only; nothing is stored)
  const text = document.body.innerText || '';
  const persian = {
    persian_digits: (text.match(/[۰-۹]/g) || []).length,
    latin_digits: (text.match(/[0-9]/g) || []).length,
    jalali_month_names: (text.match(/فروردین|اردیبهشت|خرداد|مرداد|شهریور|آبان|آذر|بهمن|اسفند/g) || []).length,
    price_samples_persian_digits: [...document.querySelectorAll('.price,.woocommerce-Price-amount,[class*=price]')].slice(0, 6).filter((e) => /[۰-۹]/.test(e.innerText)).length,
    price_nodes: q('.price,.woocommerce-Price-amount,[class*=price]'),
  };

  // ---- libraries (globals only)
  const w = window;
  const libs = {
    jquery: w.jQuery ? w.jQuery.fn.jquery : null,
    swiper: !!w.Swiper, slick: !!(w.jQuery && w.jQuery.fn && w.jQuery.fn.slick), owl: !!(w.jQuery && w.jQuery.fn && w.jQuery.fn.owlCarousel),
    aos: !!w.AOS, gsap: !!w.gsap, isotope: !!w.Isotope, elementorFrontend: !!w.elementorFrontend,
    react: !!w.React || q('[data-reactroot]') > 0, alpine: !!w.Alpine, fontawesome: q('.fa,.fas,.far,.fab,[class*="fa-"]') > 0,
  };

  // ---- cheap quality signals
  const first = [...document.querySelectorAll('a[href^="#"]')].slice(0, 5).map((a) => a.textContent.trim());
  const imgs = [...document.images];
  const hosts = uniq(res.map((r) => { try { return new URL(r.name).host; } catch (e) { return null; } }).filter(Boolean));
  const quality = {
    skip_link: first.some((t) => /skip|پرش|رفتن به محتوا/i.test(t)),
    landmarks: { header: q('header,[role=banner]'), nav: q('nav,[role=navigation]'), main: q('main,[role=main]'), footer: q('footer,[role=contentinfo]') },
    h1_count: q('h1'),
    images: imgs.length, images_without_alt_attr: imgs.filter((i) => !i.hasAttribute('alt')).length, images_lazy: imgs.filter((i) => i.loading === 'lazy' || i.hasAttribute('data-lazy-src') || i.hasAttribute('data-src')).length,
    viewport_meta: !!document.querySelector('meta[name=viewport]'),
    json_ld_blocks: q('script[type="application/ld+json"]'),
    dom_nodes: document.getElementsByTagName('*').length,
    requests: res.length,
    scripts: res.filter((r) => r.initiatorType === 'script' || /\.js(\?|$)/.test(r.name)).length,
    stylesheets: res.filter((r) => /\.css(\?|$)/.test(r.name)).length,
    transfer_kb_visible: Math.round(res.reduce((s, r) => s + (r.transferSize || 0), 0) / 1024),
    third_party_hosts: hosts.filter((h) => h !== location.host && !h.endsWith(location.host.split('.').slice(-2).join('.'))).slice(0, 12),
  };

  return JSON.stringify({
    url: location.origin + location.pathname,
    generator: gen ? gen.content.slice(0, 40) : null,
    themes, plugins: plugins.slice(0, 40), plugin_count: plugins.length,
    architecture: arch, rtl, css, fonts, persian, libs, quality,
  });
})();

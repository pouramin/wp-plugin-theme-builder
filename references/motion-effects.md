# Motion effects (scroll, reveal, counters, marquee, ...)

Contents: 1 When · 2 Turn it on · 3 The classes · 4 Options · 5 Rules that keep it safe · 6 Persian and RTL · 7 Elementor · 8 What is not included · 9 Verifying

## 1. When

Marketplace creative and portfolio themes sell on motion: a loader, text that rises word by word, images that wipe in, counters, marquees, a cursor follower, smooth scrolling. A 2026 look at demos found these as GSAP (+ ScrollTrigger, SplitText, ScrollSmoother), WOW.js, Typed.js, anime.js and Elementor's own entrance animations (study: `docs/MOTION-STUDY.md` in the project repository). Offer motion when the request is a portfolio, agency, landing or "modern / animated" site. Do not add it to an admin tool, a documentation site or a shop whose conversion matters more than polish, and never make it the only way content becomes visible.

## 2. Turn it on

```bash
python3 $SKILL/scripts/scaffold.py classic-theme --name "Acme" --slug acme --out ./build --motion      # or block-theme
```
This copies `assets/motion/motion.css`, `assets/motion/motion.js` and `inc/motion.php` into the theme and loads `inc/motion.php` from `functions.php`. Nothing moves until an element carries a class below. About 6 KB of CSS and 11 KB of JavaScript (unminified), no library, no jQuery, loaded in the footer with `defer`.

For an existing theme: copy the three files from `$SKILL/assets/motion/` (replace `__PREFIX__`, `__SLUG__`, `__NS__` in `motion.php`) and `require_once` it.

## 3. The classes

Every effect is a CSS class, so a client can type it into Elementor (Advanced > CSS Classes) or the block editor (Advanced > Additional CSS class(es)). Try them all with `assets/motion/demo.html`.

| Effect | Classes | Notes |
|---|---|---|
| Scroll reveal | `mo-reveal` + `mo-up` / `mo-down` / `mo-start` / `mo-end` / `mo-zoom` | `mo-start`/`mo-end` mean the inline start/end edge, so they mirror in RTL. `mo-d1`...`mo-d5` add a delay |
| Stagger | `mo-stagger` on a parent | its children reveal in sequence |
| Image wipe | `mo-image` on the figure (or the image) | a `clip-path` wipe from the inline-start edge, with a slight zoom settle |
| Text reveal | `mo-words`, `mo-lines`, `mo-chars` | words/lines work in every script; `mo-chars` falls back to words for Persian/Arabic and any non-Latin script |
| Counter | `mo-count` | the number in the text is the final value; prefix/suffix text is kept; counts in the page language (Persian digits on a `fa` page) |
| Marquee | `mo-marquee`, `mo-marquee-reverse` | put the items directly inside; `--mo-pps` pixels per second (default 60); pauses on hover; direction flips in RTL |
| Parallax | `mo-parallax`, `-slow`, `-fast` | put it on an inner image, not on an element that also uses `mo-reveal`/`mo-image` (both use `translate`) |
| Magnetic button | `mo-magnetic` | mouse pointers only; `--mo-magnet` strength (default 0.3) |
| Typed text | `<span class="mo-type" data-mo-type="One\|Two\|Three">One</span>` | the text inside is the no-JavaScript fallback; types by grapheme (Persian safe) |
| Custom cursor | option `cursor` | a follower ring; mouse pointers only; the real cursor is never hidden |
| Preloader | option `preloader` | off by default; see rules |
| Smooth anchors | option `smooth_anchors` | native `scroll-behavior` for in-page links |

## 4. Options

`inc/motion.php` reads one filter. Put it in the theme's `functions.php` or a child theme:

```php
add_filter( 'acme_motion', function ( $o ) { // 'acme' is the theme's prefix
	$o['cursor']    = true;   // follower ring
	$o['preloader'] = true;   // thin bar + curtain
	return $o;
} );
```
Keys: `enabled` (true), `preloader` (false), `cursor` (false), `smooth_anchors` (false).

## 5. Rules that keep it safe

These are what the marketplace demos get wrong most often and the reason this is a module and not a copy of them.

- **Content stays visible without JavaScript.** Hidden "before" states exist only under `html.has-motion`, a class a tiny inline script in `<head>` adds. If `motion.js` never starts, CSS reveals everything after 2.5 s; if it throws, it removes `has-motion`.
- **`prefers-reduced-motion: reduce` switches everything off** (the inline script does not add `has-motion`, `motion.js` exits, the CSS forces the final state).
- **A preloader never waits for the `load` event** (the Geroz demo does; its curtain was still up when `load` fired). Ours ends on its own: when the deferred script runs (about 450 ms minimum) and by CSS at 1.5 s, marked `aria-hidden`, skipped under reduced motion, hidden without `html.mo-preloading`.
- **No smooth-scroll hijacking.** Inertial smooth scrolling (ScrollSmoother, Lenis) replaces the browser's scrolling and tends to break keyboard, find-in-page and anchors. `smooth_anchors` only turns on native smooth anchor scrolling.
- **No motion in an editor.** The Customizer preview and Elementor's editor/preview (`?elementor-preview=`, `elementor-editor-active`) get none, otherwise elements stay invisible while the client edits.
- **One animator per element.** Elements Elementor already animates (`.elementor-invisible`, entrance animation in its settings) are skipped.
- **Only what is used is paid for.** No library; one `IntersectionObserver`; a scroll listener only when a `mo-parallax` exists; pointer code only for fine pointers.

## 6. Persian and RTL

- **Never split Persian text into letters.** Persian letters join; an `inline-block` span per letter with its own transform breaks the joins and the shaping. Word and line splitting is safe (words are separated by spaces; ZWNJ stays inside its word). `mo-chars` checks the text and falls back to words for anything that is not Latin/Cyrillic/Greek.
- **Every horizontal motion multiplies by `--mo-dir`** (1 in LTR, -1 under `[dir="rtl"]`): slides, marquee direction, image wipe origin. A raw `translateX(40px)` is the bug to avoid; the checker cannot see it.
- **Counters** use `Intl.NumberFormat(html lang)`: a `fa` page counts in Persian digits even without `--digits fa`. Typed text uses `Intl.Segmenter` for grapheme clusters.
- The cursor ring is positioned with viewport coordinates (always physical), so its box is `direction: ltr`.

## 7. Elementor

Works with Elementor free and Pro because it only reads classes. Elementor's own Motion Effects and entrance animations are separate: use one or the other on an element. In the editor nothing is hidden. For a client who edits visually, list the classes in the theme's readme or an admin notice; Elementor does not need a widget for this.

## 8. What is not included (and why)

- **Pinned sections, scrubbed timelines, horizontal scroll-jacking** (Geroz, Naturya, Darkyn use GSAP ScrollTrigger for these). They need a timeline engine and are the effects most likely to hurt keyboard users and mobile. CSS scroll-driven animation (`animation-timeline: view()`) is the library-free route; browser support is still partial, so it is not shipped yet.
- **Inertial smooth scrolling** (see rules).
- **GSAP.** Since April 2025 GSAP, including the former paid plugins (SplitText, ScrollSmoother), is free for commercial use under Webflow's own "No Charge" license (read at gsap.com/community/standard-license, 2026-11-30). That license is proprietary, not GPL, and it prohibits use in tools that let users build visual animations competing with Webflow, which a theme that exposes animation controls to editors could touch. So this module does not bundle it and a theme meant for wordpress.org should not either (the directory's GPL-compatibility rule; not checked with the directory). If a client insists, load it as a separate, documented dependency, and never copy a marketplace theme's scripts.
- **Page transitions** (Barba/Swup) and 3D/WebGL.

## 9. Verifying

`check_project.py` and PHP lint only prove the files are well formed. Motion needs a browser: open a page with `demo.html` (WordPress Playground serves a theme from Node, see `qa-and-delivery.md`), then check computed `opacity` before and after scrolling, with JavaScript off, with reduced motion emulated, and with `lang="fa" dir="rtl"` (slide direction, Persian words joined). Say which effects you watched move and which you only checked by structure.

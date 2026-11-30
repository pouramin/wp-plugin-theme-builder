# Motion study: which effects do marketplace themes ship, and what did we build from it?

Date: 2026-11-30. A follow-up to [`MARKET-STUDY.md`](MARKET-STUDY.md), prompted by a theme the owner of this repository
found in the Envato Elements WordPress catalogue and called slow to open, with loading effects for images and text.
Question: **which scroll, reveal and loading effects do such themes use, how, and how can the skill produce them
without their problems?**

Same rules as the first study: public demos, read-only, no login or download, nothing copied. The repository keeps
counts and library names under anonymous IDs (`M01`-`M03`, [`benchmarks/market/effects_summary.json`](../benchmarks/market/effects_summary.json));
no product names, URLs, code, markup, CSS or text. The script is
[`benchmarks/market/effects.js`](../benchmarks/market/effects.js), run unchanged on each demo.

## Sample and limits

3 Envato Elements theme demos, picked **because they are motion-heavy** (a creative portfolio, a creative agency, a
shop landing page), so this describes what the effect-heavy end of the market does, not the market. All three are
classic themes on Elementor (consistent with the first study). Script and stylesheet scans cover the first 16
same-origin files of each kind (the demos list 18 to 63 scripts), so keyword counts are lower bounds; DOM class counts
are the more reliable signal. Front end only. Load timings are **not reported**: the pane throttles pages, one demo
read 0.85 s to first paint warm and about 8 s cold, and the earlier claim in the session that preceded this document
("8 seconds") was the cold number, not a fair one.

## What they ship

| Effect family | Seen in | Usually built with |
|---|---|---|
| Entrance on scroll (fade, slide) | M01, M03 | WOW.js + Animate.css; Elementor's own entrance animation; custom classes driven by GSAP ScrollTrigger |
| Text split reveal (chars/words/lines) | M01 | GSAP SplitText |
| Image reveal (clip-path wipe, zoom settle) | M01, M03 | GSAP / CSS `clip-path` |
| Counters | M01, M03 | jQuery counterUp / waypoints |
| Marquee / ticker | M02 | a widget plus JS (38 keyword hits) |
| Custom cursor, magnetic buttons | M01, M02 | mousemove handlers + `requestAnimationFrame` |
| Preloader | M01 (in the page); M02, M03 mention one in their scripts only | overlay + animated letters/curtains; M01's was still up when `window.load` fired |
| Inertial smooth scrolling | M01 | GSAP ScrollSmoother (wrapper + content) |
| Pinned / horizontal scroll | M02, M03 (script keyword hits only, not seen in the DOM) | GSAP ScrollTrigger (`pin`, `xPercent`) |
| Hover image reveal, typed text | M01 | custom JS, Typed.js |
| Parallax | none found | (not seen by class or attribute) |
| CSS scroll-driven animation (`animation-timeline`) | none | not used anywhere |

Libraries on one page: up to 6 (GSAP + 4 plugins, WOW, Typed, Swiper, jQuery). Reduced motion: present in the CSS of
all three (mostly from bundled libraries), but in the themes' own JavaScript only 0 to 2 times, and the slow-opening
theme's preloader and smooth scroll are the kind of effect that most needs it.

## What goes wrong (and what we do about it)

1. **The page is hidden until JavaScript finishes** (preloader that waits for `load`, elements at `opacity:0` until a
   library starts). If the script is slow or blocked, the visitor sees nothing. -> Hidden states only under a class
   set by a tiny inline script, a CSS fail-safe that reveals everything after 2.5 s if the module never starts, and a
   preloader that is off by default, ends on its own and never waits for `load`.
2. **Reduced motion is an afterthought.** -> Off in three layers (inline script, JS, CSS).
3. **Letter-by-letter splitting breaks Persian.** None of the demos is Persian, and SplitText-style chars splitting
   is the default of the effect family. Measured in a browser: the same Persian word is 160 px wide whole and 220 px
   wide when each letter is its own `inline-block` span (joined forms lost). -> Persian is split by word or line only.
4. **Horizontal motion is hard-coded** (`x: -40`, `xPercent: -100`). -> Every horizontal offset multiplies by a
   direction variable; verified in both directions.
5. **Heavy and licence-encumbered.** 16 to 63 scripts and a proprietary animation license. -> No library: one small
   script and one stylesheet, nothing loaded unless a class is used.
6. **No editor awareness.** -> No motion in the Customizer preview or Elementor's editor/preview.

## What was built

`scaffold.py classic-theme|block-theme --motion` adds the module in [`assets/motion/`](../assets/motion); the effects
are CSS classes, so a client can switch them on from Elementor's CSS Classes field. Reference:
[`references/motion-effects.md`](../references/motion-effects.md). Effects shipped: scroll reveal (fade, rise, slide from
the inline start/end, zoom, stagger), image wipe, text reveal (words, lines, Latin letters), counters, marquee,
parallax, magnetic button, custom cursor (option), typed text, preloader (option), smooth anchors (option).

**Not built, on purpose:** pinned and scrubbed timelines, horizontal scroll-jacking and inertial smooth scrolling
(they need a timeline engine, and they are the effects most likely to hurt keyboard, find-in-page and mobile users;
CSS scroll-driven animation is the library-free route but support is not yet universal), page transitions, WebGL.
GSAP is free for commercial use under a proprietary license that is not GPL and restricts use in tools that build
visual animations competing with Webflow; it is not bundled.

## How it was checked

* Structure: 10 unit tests (`tests/test_themes.py::MotionModule`): hidden states only under `html.has-motion`, every
  horizontal offset goes through `--mo-dir`, no physical left/right in the CSS, reduced-motion handled in all three
  layers, Persian letter splitting guarded by a script allow-list, script deferred, heavy options off, demo classes
  exist. Both scaffolds pass `check_project.py` with 0 errors and 0 warnings; PHP 7.4 and 8.3 parse all 15 files.
* Behaviour in a browser: [`benchmarks/motion/browser_checks.js`](../benchmarks/motion/browser_checks.js), 23 checks,
  **23/23 on a classic theme and 23/23 on a block theme**, real WordPress 7.1.5 / PHP 7.4, visible pane
  ([`benchmarks/results/motion_browser.json`](../benchmarks/results/motion_browser.json)). It scrolls the demo page and
  reads computed styles: reveals, image wipe, text splitting (Latin letters, Persian words), counters (Persian digits
  on a `fa` element), typed text, marquee direction in LTR and RTL, parallax, the magnetic button, the fail-safe when
  `motion.js` never loads, reduced motion, no JavaScript, and the Elementor preview URL. The preloader's timeline and
  the cursor ring were watched separately in the same session.
* Two bugs found by running it: counters used the page language, not the element's (a Persian block in an English page
  counted in Western digits; fixed), and the harness itself mis-measured under smooth scrolling (fixed).

## Not verified

* **How it looks.** No visual review beyond one screenshot of the Persian heading. Timing, easing and distances are
  reasonable defaults, not designed.
* A real OS-level reduced-motion setting (emulated by overriding `matchMedia` and forcing the CSS media query on),
  touch devices, Safari and Firefox (run in a Chromium-based pane only), Elementor's editor and Elementor Pro.
* Performance on a long page with many effects. The module avoids per-frame work except parallax, the cursor ring and
  counters, but it was not profiled.
* Whether the effects match what a given marketplace theme "feels" like. The study reads libraries and classes, not
  motion design.

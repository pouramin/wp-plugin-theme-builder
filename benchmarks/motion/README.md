# benchmarks/motion

Behaviour checks for the opt-in motion module (`assets/motion/`, `scaffold.py ... --motion`).

| File | What |
|---|---|
| `browser_checks.js` | 23 checks, run in a real browser against a page that contains `assets/motion/demo.html`. Returns JSON (`all_pass`, `failed`, `checks`, `note`) |
| `../results/motion_browser.json` | The recorded run: 23/23 on a classic theme and 23/23 on a block theme (WordPress 7.1.5, PHP 7.4) |

## Run it

1. Scaffold a theme: `python scripts/scaffold.py classic-theme --name "Motion Demo" --slug motion-demo --out /tmp/mo --motion --no-font`
2. Serve it from WordPress (Playground recipe, `references/qa-and-delivery.md`) with a page whose content is `assets/motion/demo.html` (create it with `wp_set_current_user(1)` first, otherwise `data-mo-type` is stripped by kses).
3. Open the page in a **visible** browser tab and evaluate the contents of `browser_checks.js` in its console (it also works as an automation `evaluate`).

Scrolling is forced to `instant` inside the script, so a theme with the `smooth_anchors` option on is measured fairly.

## What it proves and does not

Proves, by reading computed styles while scrolling a real page: hidden states, reveals, image wipe, text splitting
(Latin letters, Persian words only), counters (Persian digits on a `fa` element), typed text, marquee direction in LTR
and RTL, parallax, the magnetic button, the CSS fail-safe when `motion.js` never loads, reduced motion, no JavaScript, and
the Elementor preview URL getting no motion.

Does not prove: how anything looks, a real OS reduced-motion setting (emulated), touch devices, Safari/Firefox,
Elementor's editor, performance.

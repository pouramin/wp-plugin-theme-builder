# benchmarks/market

Read-only fingerprints of live WordPress marketplace demos, used for `docs/MARKET-STUDY.md`.

| File | What |
|---|---|
| `fingerprint.js` | The script run, unchanged, on every demo (in the page's own context). Returns counts, slugs and flags only: no page text, markup or CSS is stored. |
| `summary.json` | Anonymised rows (P01-P13) plus the catalogue notes. No product names or URLs. |
| `aggregate.py` | Computes every number in the study from `summary.json`; writes `aggregate.json`. |
| `effects.js` | Second read-only script, for `docs/MOTION-STUDY.md`: which motion libraries, effect classes and loaders a demo uses (counts and names only) |
| `effects_summary.json` | Anonymised results of `effects.js` on three demos (M01-M03) |
| `sample.txt` | Which demo each row is. **Not committed** (it names commercial products). |

Re-run on any demo: open it, paste `fingerprint.js` into the console (or an automation `evaluate`), read the JSON.
It fetches the public stylesheets the page already loads and nothing else; it never logs in, submits or stores page content.

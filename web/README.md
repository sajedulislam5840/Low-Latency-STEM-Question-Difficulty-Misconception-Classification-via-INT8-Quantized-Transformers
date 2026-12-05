# Research dashboard (early preview)

Live at <https://sajedulislam5840.github.io/riscv-int8-benchmark/>. This is the **early preview** from P0.2. The final dashboard is scheduled for P7.

A static site: HTML, CSS and vanilla JavaScript (ES modules). No build step, no framework, no backend, no database, no API key, no third-party request. **Status: early preview, public.** This project has no results yet, so every result slot says so.

## Run locally

ES modules do not load from `file://`, so use any static server. From the repository root:

```bash
cd web
python3 -m http.server 8000      # then open http://localhost:8000/
```

To check it works under a GitHub Pages style prefix (`/riscv-int8-benchmark/`), `tests/web/browser_check.py` serves it that way. All URLs are relative and data is resolved against `document.baseURI`, so no path is hard-coded.

## Tests

```bash
node --test "tests/web/*.test.mjs"      # arithmetic, loader, reference figures, asset sync, dataset section and status (no dependencies)
python3 tests/web/test_contracts.py     # schemas and data files (needs: pip install jsonschema)
python3 tests/web/browser_check.py [screenshot_dir]   # Chromium via Playwright
```

## Layout and decisions

| Path | Purpose |
|---|---|
| `index.html` | All ten sections in one page, with the text of each section in plain HTML so it reads without JavaScript. A strict Content-Security-Policy (`script-src 'self'`, no inline script or style) is set in a `<meta>` tag. |
| `css/styles.css` | Dark navy and graphite theme, cyan and blue accents, green only for verified milestones, neutral for pending. Responsive, keyboard focus rings, reduced-motion respected. |
| `js/data-loader.js` | Reads `data/manifest.json`, fetches only entries marked `available: true`, reports failures instead of throwing, and turns a Quantity into display text without ever showing a missing value as zero. |
| `js/model-calc.js` | Pure arithmetic on layer widths (parameters, MACs, storage, accumulator headroom). No DOM, so Node tests it. |
| `js/app.js` | Rendering: navigation, status tiles, timeline, model explorer, reference tables, data table. Text is inserted with `textContent`, never `innerHTML`. |
| `assets/` | `circuit.svg` (hero motif). `pipeline.svg` and `scalar-vs-simd.svg` are **copies** of the README assets, because Pages publishes only `web/`. A test fails if the copies drift from `../assets/`. |
| `data/` | Committed data files and the manifest. See [data/README.md](data/README.md). |

Decisions worth knowing:

- **Why no build step:** a reviewer can read every file as shipped, and nothing can break at deploy time.
- **Why inline SVG instead of a chart library:** no dependency, and no chart is drawn from invented data.
- **Dataset facts** in the dataset explorer (UCI ID, DOI, licence, label mapping, the source-reported 11,000,000 samples and 28 features, the provisional partition and the storage figures) are static text in `index.html`, copied from `docs/DATASET.md`, `docs/FEATURE_SCHEMA.md` and `docs/DATA_PARTITION_AND_RESOURCES.md` (P1-A, Pushes 01 to 04). Counts are labelled *Source-reported*, storage figures *Derived* or *Estimate*, and the partition *Provisional*. None is read from a data file and none is measured. When P1-E produces `results/dataset-statistics.json`, measured values should come from a data binding (roadmap P7-A). `tests/web/dataset-section.test.mjs` checks this text against the documentation.
- **Links to repository documents** are absolute `https://github.com/.../blob/main/...` URLs, because Pages publishes only `web/` and a relative `../docs/` link would break under the repository prefix.
- **Empty chart frames** are labelled *No data yet* and say which file and phase will fill them. Nothing is drawn in them.

## Data contract in brief

Every number in a data file is a Quantity with a `kind`:

| kind | meaning | required |
|---|---|---|
| `planned` | intended, not yet produced | none |
| `derived` | arithmetic from stated inputs | `formula` |
| `reference` | quoted from another project, not re-run | `source` (repository, 40-hex commit, document) |
| `estimated` | computed, not directly measured | `basis` |
| `measured` | produced by this project's own experiment | `artifact` |
| `missing` | not available | `value: null` and a `reason` |

A missing value is `null` with a reason, never `0`. Verification `pass` needs a measured mismatch count of zero. A phase marked `complete` needs evidence. The schemas are in `../schemas/`.

## Integrating real results later

1. A producing phase writes `results/<name>.json` that validates against its schema, with environment versions and an artifact checksum.
2. In the same commit, set that entry's `available` to `true` in `data/manifest.json` (and make `path` point at the file).
3. Bind the section to the data in `js/app.js` and remove the empty-state frame. The report builds from the same results file, so the site and the report cannot disagree.

## Deployment

`.github/workflows/deploy-pages.yml` runs only when started by hand. By default it runs the tests and stops. It publishes only if "deploy" is ticked, and then only if the owner has set *Settings → Pages → Source: GitHub Actions*. The workflow does not change any setting. The early preview was deployed this way on 1 December 2026 (owner-run) from commit `1c56143`. As checked on 5 December 2026 it has not been redeployed since, so later source changes (the P0 closure and the P1-A dataset integration) are committed but not live until the owner runs the workflow again with "deploy" ticked. Final deployment sign-off is sub-phase P7-D, a manual owner step; the action pins should be re-resolved then.

## Known limitations

- Tested in headless Chromium only. Not tested in Firefox or Safari, with a real screen reader, on a physical phone, or on a deployed Pages URL.
- The SIMD playground and inference demo are layout only: inputs are disabled and no arithmetic runs. They arrive in P7-B and P7-C.
- Mermaid is not used on the site. (Its rendering on the GitHub README is a separate, unconfirmed item.)
- The Content-Security-Policy is a `<meta>` tag, because Pages cannot set headers. Meta CSP does not support every directive (for example `frame-ancestors`).
- Contrast was reasoned from the palette and the browser checks cover focus and layout. A formal contrast audit has not been run.
- The model panel is arithmetic on provisional layer widths. They are frozen in P2-A and may change.

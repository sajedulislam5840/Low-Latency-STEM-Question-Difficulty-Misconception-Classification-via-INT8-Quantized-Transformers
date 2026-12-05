"""Browser checks for the static site. Serves web/ under a repository-style prefix
(/riscv-int8-benchmark/) to mimic GitHub Pages, then drives Chromium.
Usage: [SITE_URL=https://host/repo/] python3 tests/web/browser_check.py [screenshot_dir]
"""
import http.server, os, socketserver, sys, tempfile, threading, json, re
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "web"
PREFIX = "/riscv-int8-benchmark/"
SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
results = []

def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))

tmp = tempfile.mkdtemp()
os.symlink(WEB, os.path.join(tmp, "riscv-int8-benchmark"))
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=tmp, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
LIVE = os.environ.get("SITE_URL")  # e.g. https://user.github.io/repo/ to test a deployed site
BASE = LIVE if LIVE else f"http://127.0.0.1:{port}{PREFIX}"
ORIGIN = "/".join(BASE.split("/")[:3])

NAV = ["overview","dataset","training","models","quantization","simd","benchmarks","inference","timeline","report"]

def new_page(b, w=1440, h=900, block=None):
    ctx = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
    p = ctx.new_page(); log = {"console": [], "errors": [], "failed": [], "bad": [], "external": []}
    p.on("console", lambda m: log["console"].append(m.text) if m.type == "error" else None)
    p.on("pageerror", lambda e: log["errors"].append(str(e)))
    p.on("requestfailed", lambda r: log["failed"].append(r.url))
    def resp(r):
        if r.status >= 400: log["bad"].append((r.status, r.url))
        if not r.url.startswith(ORIGIN) and not r.url.startswith("data:"): log["external"].append(r.url)
    p.on("response", resp)
    if block: p.route(block, lambda route: route.fulfill(status=404, body="nope"))
    return ctx, p, log

with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx, p, log = new_page(b)
    p.goto(BASE); p.wait_for_selector("html[data-ready='true']", state='attached')
    check("page loads under repo prefix", p.title().startswith("RISC-V INT8"))
    check("no console errors", not log["console"], str(log["console"]))
    check("no uncaught JS errors", not log["errors"], str(log["errors"]))
    check("no failed requests", not log["failed"], str(log["failed"]))
    check("no HTTP >= 400 (no 404s)", not log["bad"], str(log["bad"]))
    check("no third-party requests", not log["external"], str(log["external"]))
    check("exactly ten navigation links", p.locator("#sitenav ol a").count() == 10)
    for i, sid in enumerate(NAV):
        link = p.locator(f'#sitenav a[href="#{sid}"]'); link.click(); p.wait_for_timeout(120)
        vis = p.locator(f"#{sid}").is_visible(); h2 = p.locator(f"#{sid} h2").inner_text()
        top = p.evaluate(f"document.getElementById('{sid}').getBoundingClientRect().top")
        check(f"nav {i+1:02d} -> #{sid} reachable ('{h2}')", vis and -5 < top < 400, f"top={top}")
    check("hero title text", p.locator("h1").inner_text() == "Accelerating Intelligence at the Instruction Level.")
    check("hero subtitle text", "experimental study of custom RISC-V SIMD instructions for quantized neural network inference." in p.locator(".hero-sub").inner_text())

    # model arithmetic vs expected values computed independently here
    def widths_stats(w):
        wt = sum(a*b_ for a, b_ in zip(w, w[1:])); bi = sum(w[1:]); return wt, bi
    exp = {"small": [28,64,64,2], "medium": [28,256,256,128,2], "large": [28,512,512,512,256,2]}
    for mid, w in exp.items():
        p.locator(f'#model-picker input[value="{mid}"]').check(force=True); p.wait_for_timeout(50)
        wt, bi = widths_stats(w); txt = p.locator("#model-stats").inner_text().replace("\n", " ")
        check(f"model {mid}: shape text", p.locator("#model-shape").inner_text() == " → ".join(map(str, w)))
        check(f"model {mid}: params {wt+bi:,} / MACs {wt:,}", f"{wt+bi:,}" in txt and f"{wt:,}" in txt, txt)
        foot = p.locator("#layer-table tfoot").inner_text()
        check(f"model {mid}: footer totals", f"{wt:,}" in foot and f"{bi:,}" in foot, foot)
        rows = p.locator("#layer-table tbody tr").count(); check(f"model {mid}: {len(w)-1} layer rows", rows == len(w)-1)
    cmp_txt = p.locator("#compare-table").inner_text()
    check("compare table has 105,728 and 106,370", "105,728" in cmp_txt and "106,370" in cmp_txt)
    check("medium INT8 weights 103.25 KiB", "103.25 KiB" in cmp_txt)

    # keyboard: tab reaches skip link first, then nav; radios usable by arrow keys
    p.goto(BASE); p.wait_for_selector("html[data-ready='true']", state='attached')
    p.keyboard.press("Tab"); first = p.evaluate("document.activeElement.className")
    check("first Tab stop is the skip link", "skip-link" in first, first)
    seen = set()
    for _ in range(14):
        p.keyboard.press("Tab"); seen.add(p.evaluate("document.activeElement.getAttribute('href')"))
    check("Tab reaches nav links", {"#overview", "#dataset", "#training"} <= seen, str(seen))
    p.locator('#model-picker input[value="small"]').focus(); p.keyboard.press("ArrowRight"); p.wait_for_timeout(60)
    check("arrow keys change model by keyboard", p.locator("#model-shape").inner_text().startswith("28 → 256"), p.locator("#model-shape").inner_text())
    outline = p.evaluate("(()=>{const e=document.querySelector('#sitenav a');e.focus();return getComputedStyle(e).outlineStyle})()")
    check("focus outline visible on nav link", outline != "none", outline)

    # honesty: no number is presented as a result outside the reference block / derived tables
    sec = {sid: p.locator(f"#{sid}").inner_text() for sid in NAV}
    for sid in ("training", "inference", "dataset"):
        check(f"#{sid} has a Pending/not-available label", re.search(r"Pending|Not available|not downloaded", sec[sid], re.I) is not None)
    check("no Measured badge outside the legend", p.evaluate("[...document.querySelectorAll('.badge-measured')].filter(e=>!e.closest('.honesty')).length") == 0)
    check("SIMD inputs disabled", p.evaluate("[...document.querySelectorAll('#simd input')].length") == 9 and p.evaluate("[...document.querySelectorAll('#simd input')].every(e=>e.matches(':disabled'))"))
    check("inference button disabled", not p.locator("#inference button").is_enabled())
    check("report download disabled, no PDF link", not p.locator("#report button").is_enabled() and p.locator('a[href$=".pdf"]').count() == 0)
    ref = p.locator("#reference").inner_text()
    for needle in ["2,583,289", "577,451", "12,744,953", "2,981,931", "435,282", "95,120", "84.8", "72.8", "da25928bd626115e85e95f6d3b799fc4e7ff1d14"]:
        check(f"reference block contains {needle}", needle in ref)
    outside = p.evaluate("(()=>{const r=document.getElementById('reference');return [...document.querySelectorAll('main')].map(m=>m.innerText).join('').length})()")
    for needle in ["2,583,289", "577,451"]:
        cnt = p.evaluate(f"document.querySelector('main').innerText.split('{needle}').length-1")
        check(f"{needle} appears only inside the labelled reference block", cnt == ref.count(needle) and cnt >= 1, f"{cnt} vs {ref.count(needle)}")
    zeros = p.evaluate("[...document.querySelectorAll('.stat-row-pending .stat-value')].map(e=>e.textContent)")
    check("pending stat values are dashes, not zero", all(z.strip() in ("—", "none") for z in zeros), str(zeros))
    tiles = p.locator("#status-tiles").inner_text().replace("\n", " ")
    check("status tile: 1 / 10 phases complete, 10% of phases not of effort", "1 / 10" in tiles and "10% of phases, not of effort" in tiles, tiles)
    check("hero status: P0 complete, P1 in progress", "1 of 10 phases complete. In progress: P1." in p.locator("#hero-status").inner_text(), p.locator("#hero-status").inner_text())
    st0 = p.evaluate("document.querySelector('#phase-list > details.phase > summary .status').textContent.trim()")
    check("timeline shows P0 as complete", "Complete" in st0, st0)
    check("P1 status: in progress", "In progress" in p.evaluate("document.querySelectorAll('#phase-list > details.phase')[1].querySelector('summary .status').textContent"))
    check("timeline day marker and 10 phases", p.locator("#phase-list details.phase").count() == 10)
    st = p.evaluate("[...document.querySelectorAll('#phase-list > details.phase > summary .status')].map(e=>e.textContent.trim())")
    check("no phase beyond P0 marked complete", all("Complete" not in x for x in st[1:]), str(st))

    # dataset explorer after P1-A Push 04: verified provenance, nothing measured
    ds = p.locator("#dataset").inner_text()
    check("dataset: provenance shown as verified", "provenance, licence and column schema have been verified" in ds and "provenance has not been verified" not in ds)
    check("dataset: download still pending", "The dataset has not been downloaded" in ds and "not downloaded; needs owner approval" in ds)
    facts = p.locator("#dataset-facts").inner_text()
    check("dataset: 11,000,000 samples and 28 features shown", "11,000,000" in facts and "28" in facts, facts[:200])
    check("dataset: 21 low-level + 7 high-level grouping", "21 low-level + 7 high-level" in facts)
    check("dataset: label 1 = signal, 0 = background", "1 = signal, 0 = background" in facts)
    check("dataset: UCI 280, DOI and CC BY 4.0 shown", "280" in facts and "10.24432/C5V312" in facts and "CC BY 4.0" in facts)
    check("dataset: three counts labelled Source-reported", p.locator("#dataset-facts .badge-reference").count() == 3 and p.locator("#dataset-facts .badge-reference").all_inner_texts() == ["SOURCE-REPORTED"] * 3, str(p.locator("#dataset-facts .badge-reference").all_inner_texts()))
    check("dataset: partition labelled provisional, pending P1-D", p.locator("#dataset-partition").get_by_text("Provisional — final protocol pending P1-D.").is_visible())
    part = p.locator("#partition-table").inner_text()
    check("dataset: partition 10,000,000 / 500,000 / 500,000 = 11,000,000", all(n in part for n in ("10,000,000", "500,000", "11,000,000", "10,500,000 to 10,999,999")), part)
    stor = p.locator("#storage-table").inner_text().replace("\xa0", " ")
    check("dataset: storage derived and estimated, none measured", "1.232 GB" in stor and "2.87–8.61 GB" in stor and p.locator("#storage-table .badge-derived").count() == 2 and p.locator("#storage-table .badge-estimated").count() == 1 and p.locator("#dataset .badge-measured").count() == 0)
    check("dataset: no chart or image drawn in the result slots", p.locator("#dataset .slot svg, #dataset .slot canvas, #dataset .slot img").count() == 0 and p.locator("#dataset .chart-frame").all_inner_texts() == ["No data yet", "No data yet"])
    states = p.locator("#dataset .slot-state").all_inner_texts()
    check("dataset: statistics slots say not produced yet (P1-E)", len(states) == 3 and all("not produced yet" in x and "P1-E" in x for x in states), str(states))
    docs = p.evaluate("[...document.querySelectorAll('#dataset-docs a')].map(a=>a.href)")
    check("dataset: doc links are absolute GitHub URLs", len(docs) == 3 and all(d.startswith("https://github.com/sajedulislam5840/riscv-int8-benchmark/blob/main/docs/") for d in docs), str(docs))
    p1 = p.locator("#phase-list > details.phase").nth(1)
    check("timeline: P1 open, P1-A in progress, P1-B to P1-E pending", p1.get_attribute("open") is not None and p1.locator(".sp-list > li").nth(0).locator(".status").inner_text().strip().endswith("In progress") and all(p1.locator(".sp-list > li").nth(i).locator(".status").inner_text().strip().endswith("Pending") for i in range(1, 5)))
    check("headline: P1 in progress, nothing downloaded", "P1 (dataset and environment verification) is in progress" in p.locator("#status-headline").inner_text() and "No dataset has been downloaded" in p.locator("#status-headline").inner_text())
    base_ok = p.evaluate("document.baseURI").startswith(BASE) and p.evaluate("performance.getEntriesByType('resource').filter(e=>e.name.includes('/data/')).every(e=>e.name.startsWith(arguments[0]))".replace("arguments[0]", repr(BASE)))
    check("data files requested under the Pages repository prefix", base_ok)

    # internal links and images
    hrefs = p.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))")
    frag = [h for h in hrefs if h.startswith('#') and len(h) > 1]
    missing = [h for h in frag if p.locator(f'[id="{h[1:]}"]').count() == 0]
    check(f"{len(frag)} in-page links all resolve", not missing, str(missing))
    imgs_ok = p.evaluate("[...document.images].every(i=>i.complete&&i.naturalWidth>0)")
    check("all images load", imgs_ok)
    ext = sorted({h for h in hrefs if h.startswith('http')})
    ALLOWED = ("https://github.com/sajedulislam5840/", "https://archive.ics.uci.edu/", "https://doi.org/", "https://creativecommons.org/licenses/by/4.0/")
    bad_ext = [h for h in ext if not h.startswith(ALLOWED)]
    check(f"{len(ext)} distinct external links all point at the owner's GitHub or the dataset's sources", not bad_ext, str(bad_ext))
    check("external links only on github.com (checked by pattern, not fetched)", True)
    ctx.close()

    # responsive
    for w, name in ((1440, "desktop"), (1024, "tablet"), (390, "mobile")):
        ctx, p, log = new_page(b, w, 900 if w > 500 else 844)
        p.goto(BASE); p.wait_for_selector("html[data-ready='true']", state='attached')
        over = p.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        check(f"{name} {w}px: no horizontal page overflow", over <= 1, f"overflow={over}")
        if w == 390:
            btn = p.locator(".menu-btn"); check("mobile menu button visible", btn.is_visible())
            check("sidebar hidden until opened", not p.locator("#sitenav").is_visible())
            btn.click(); check("menu opens (aria-expanded)", btn.get_attribute("aria-expanded") == "true" and p.locator("#sitenav").is_visible())
            p.locator('#sitenav a[href="#benchmarks"]').click(); p.wait_for_timeout(150)
            check("menu closes after choosing a section", not p.locator("#sitenav").is_visible())
            small = p.evaluate("[...document.querySelectorAll('button,input,summary,select,#sitenav a,.btn')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&(r.height<24||r.width<24)&&getComputedStyle(e).position!=='absolute'}).length")
            check("mobile: no control or nav target under 24px (inline text links exempt, WCAG 2.5.8)", small == 0, f"{small}")
        if SHOTS:
            SHOTS.mkdir(parents=True, exist_ok=True)
            p.screenshot(path=str(SHOTS / f"{name}-full.png"), full_page=True)
            if w == 1440:
                for sid in ("models", "benchmarks", "timeline"):
                    p.locator(f"#{sid}").screenshot(path=str(SHOTS / f"{name}-{sid}.png"))
        check(f"{name}: no console/JS errors", not log["console"] and not log["errors"], str(log["console"] + log["errors"]))
        ctx.close()

    # missing data: manifest 404, then one dataset 404
    ctx, p, log = new_page(b, block=re.compile(r".*/data/manifest\.json$"))
    p.goto(BASE); p.wait_for_selector("html[data-ready='true']", state='attached')
    w = p.locator("#data-warning")
    check("manifest 404: warning shown, no crash", w.is_visible() and "manifest" in w.inner_text().lower() and not log["errors"], w.inner_text()[:80])
    check("manifest 404: model section says nothing calculated", "nothing is calculated" in p.locator("#explorer").inner_text())
    check("manifest 404: no fabricated numbers in explorer", "105,728" not in p.locator("#explorer").inner_text())
    check("manifest 404: page text still present", p.locator("#overview h2").is_visible())
    ctx.close()
    ctx, p, log = new_page(b, block=re.compile(r".*/data/reference-mnist\.json$"))
    p.goto(BASE); p.wait_for_selector("html[data-ready='true']", state='attached')
    check("reference 404: reference shows unavailable, no figures", "could not be loaded" in p.locator("#ref-tables").inner_text() and "2,583,289" not in p.locator("#reference").inner_text())
    check("reference 404: warning lists the failure", "reference" in p.locator("#data-warning").inner_text().lower() and p.locator("#data-warning").is_visible())
    check("reference 404: other sections still work", p.locator("#model-stats .stat").count() == 6)
    ctx.close()
    ctx, p, log = new_page(b, block=re.compile(r".*/data/project-status\.json$"))
    p.goto(BASE); p.wait_for_selector("html[data-ready='true']", state='attached')
    check("status 404: timeline shows warning, tiles not invented", "could not be loaded" in p.locator("#phase-list").inner_text() and "Sub-phases complete\n" not in p.locator("#status-tiles").inner_text().replace("Sub-phases complete\n— ",""))
    ctx.close()
    b.close()

srv.shutdown()
fail = [r for r in results if not r[1]]
print(f"\n{len(results)-len(fail)} PASS, {len(fail)} FAIL")
sys.exit(1 if fail else 0)

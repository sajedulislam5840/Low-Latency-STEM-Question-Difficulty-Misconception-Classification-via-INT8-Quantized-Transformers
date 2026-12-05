#!/usr/bin/env python3
"""Generate the README SVG assets (animated with SMIL, no scripts, no external refs)."""
import os, sys
from xml.sax.saxutils import escape as esc

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

BG, PANEL, STROKE = "#0d1326", "#151d3a", "#2a3560"
CY, VI, GR, AM, RO = "#22d3ee", "#a78bfa", "#34d399", "#fbbf24", "#fb7185"
TX, MU = "#e8ecf8", "#8f9bc0"
SANS = "'Segoe UI',Roboto,Helvetica,Arial,sans-serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"


def head(w, h, title, desc, extra_defs=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d">
<title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1020"/><stop offset="1" stop-color="#141b3a"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#fff" stroke-opacity=".035"/></pattern>
<marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{MU}"/></marker>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
{extra_defs}
</defs>
<style>text{{font-family:{SANS}}}.m{{font-family:{MONO}}}</style>
<rect width="{w}" height="{h}" rx="18" fill="url(#bg)"/><rect width="{w}" height="{h}" rx="18" fill="url(#grid)"/>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="18" fill="none" stroke="{STROKE}"/>
'''


def save(name, body, w, h, title, desc, extra_defs=""):
    s = head(w, h, title, desc, extra_defs) + body + "\n</svg>\n"
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(s)


def text(x, y, s, size=14, fill=TX, weight="normal", anchor="start", mono=False, extra=""):
    cls = ' class="m"' if mono else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}"{cls} {extra}>{esc(s)}</text>'


def chip(x, y, s, color, size=14):
    w = int(len(s) * size * 0.58 + 30)
    return (f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="15" fill="{color}" fill-opacity=".12" stroke="{color}" stroke-opacity=".7"/>'
            + text(x + w / 2, y + 20, s, size, TX, "600", "middle")), w


# ---------------------------------------------------------------- hero
def hero():
    W, H = 1200, 440
    b = ['<circle cx="985" cy="235" r="210" fill="url(#hg)"/>']
    defs = f'<radialGradient id="hg"><stop offset="0" stop-color="{CY}" stop-opacity=".22"/><stop offset="1" stop-color="{CY}" stop-opacity="0"/></radialGradient>'
    b.append(text(60, 62, "MIR MOHAMMAD SAJEDUL ISLAM  ·  30-DAY RESEARCH PROJECT", 13, MU, "600", extra='letter-spacing="2"'))
    b.append(text(58, 152, "RISC-V INT8", 56, TX, "800"))
    b.append(text(58, 214, "Accelerator Benchmark", 56, CY, "800"))
    b.append(text(60, 262, "Does a 4-lane INT8 SIMD instruction keep paying off", 21, "#c6cfee"))
    b.append(text(60, 290, "as the neural network grows?", 21, "#c6cfee"))
    x, y = 60, 322
    for s, c in [("HIGGS · 11M samples", AM), ("Keras MLP on Colab TPU", VI)]:
        e, w = chip(x, y, s, c); b.append(e); x += w + 12
    x, y = 60, 364
    for s, c in [("INT8 integer-only inference", GR), ("PicoRV32 + custom SIMD MAC", CY)]:
        e, w = chip(x, y, s, c); b.append(e); x += w + 12
    b.append(f'<circle cx="68" cy="418" r="5" fill="{AM}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>')
    b.append(text(82, 423, "Planning stage. Nothing has been measured yet.", 14, AM, "600"))
    # chip graphic
    lanes = [165, 210, 255, 300]
    vals = ["0x0C", "0xF9", "0x19", "0x03"]
    for i, ly in enumerate(lanes):
        b.append(f'<line x1="740" y1="{ly}" x2="900" y2="{ly}" stroke="{CY}" stroke-opacity=".35" stroke-dasharray="4 6"><animate attributeName="stroke-dashoffset" from="20" to="0" dur="1.2s" repeatCount="indefinite"/></line>')
    b.append(f'<rect x="900" y="100" width="170" height="270" rx="16" fill="#0f1a3a" stroke="{CY}" stroke-width="2"><animate attributeName="stroke-opacity" values="1;.4;1" dur="2.4s" repeatCount="indefinite"/></rect>')
    b.append(text(985, 128, "SIMD MAC", 17, TX, "700", "middle"))
    for ly in lanes:
        b.append(f'<rect x="915" y="{ly-13}" width="44" height="26" rx="7" fill="{CY}" fill-opacity=".15" stroke="{CY}" stroke-opacity=".6"/>' + text(937, ly + 6, "×", 17, CY, "700", "middle"))
        b.append(f'<path d="M959 {ly} L1022 232" stroke="{CY}" stroke-opacity=".35" fill="none"/>')
    b.append(f'<circle cx="1040" cy="232" r="17" fill="#0b1020" stroke="{GR}" stroke-width="2"/>' + text(1040, 239, "Σ", 20, GR, "700", "middle"))
    b.append(text(985, 352, "4 lanes in, 1 sum out", 12, MU, "normal", "middle"))
    for i, (ly, v) in enumerate(zip(lanes, vals)):
        d = 3.0
        b.append(f'''<g opacity="0"><rect x="-19" y="-10" width="38" height="20" rx="5" fill="{CY}"/><text y="4" font-size="11" text-anchor="middle" fill="#0b1020" class="m">{v}</text>
<animateMotion dur="{d}s" begin="{i*0.25}s" repeatCount="indefinite" path="M740,{ly} L881,{ly}"/>
<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.85;1" dur="{d}s" begin="{i*0.25}s" repeatCount="indefinite"/></g>''')
    b.append(f'<line x1="1070" y1="232" x2="1160" y2="232" stroke="{GR}" stroke-opacity=".5" stroke-dasharray="4 6"><animate attributeName="stroke-dashoffset" from="20" to="0" dur="1.2s" repeatCount="indefinite"/></line>')
    b.append(text(1115, 214, "INT32", 12, GR, "600", "middle"))
    b.append(f'''<g opacity="0"><rect x="-22" y="-10" width="44" height="20" rx="5" fill="{GR}"/><text y="4" font-size="11" text-anchor="middle" fill="#0b1020" class="m">−70</text>
<animateMotion dur="3s" begin="1.2s" repeatCount="indefinite" path="M1075,232 L1148,232"/>
<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.8;1" dur="3s" begin="1.2s" repeatCount="indefinite"/></g>''')
    save("hero.svg", "\n".join(b), W, H, "RISC-V INT8 Accelerator Benchmark",
         "Banner: four INT8 values stream into a 4-lane SIMD multiply-accumulate unit that outputs one INT32 sum.", defs)


# ---------------------------------------------------------------- simd mac
def simd():
    W, H = 1000, 500
    a, w, p = [12, -7, 25, 3], [5, 9, -4, 11], [60, -63, -100, 33]
    b = [text(500, 48, "One instruction. Four multiplies. One sum.", 28, TX, "800", "middle"),
         text(500, 76, "Illustrative values. A plain RV32IM core multiplies one pair at a time.", 14, MU, "normal", "middle"),
         text(500, 96, "The custom SIMD MAC does all four products and their sum in a single instruction.", 14, MU, "normal", "middle")]
    for x, s in [(82, "4 × INT8 inputs"), (282, "multiply"), (440, "4 products"), (640, "add"), (875, "INT32 accumulator")]:
        b.append(text(x, 132, s, 12, MU, "700", "middle", extra='letter-spacing="1"'))
    ys = [170 + i * 70 for i in range(4)]
    SY = (ys[0] + ys[-1]) / 2
    for i, y in enumerate(ys):
        b.append(f'<rect x="40" y="{y-27}" width="84" height="23" rx="6" fill="{PANEL}" stroke="{CY}" stroke-opacity=".6"/>' + text(82, y - 11, f"a{i} = {str(a[i]).replace(chr(45), chr(0x2212))}", 13, CY, "600", "middle", True))
        b.append(f'<rect x="40" y="{y+4}" width="84" height="23" rx="6" fill="{PANEL}" stroke="{VI}" stroke-opacity=".6"/>' + text(82, y + 20, f"w{i} = {str(w[i]).replace(chr(45), chr(0x2212))}", 13, VI, "600", "middle", True))
        b.append(f'<path d="M124 {y-15} L262 {y-4} M124 {y+15} L262 {y+4}" stroke="{MU}" stroke-opacity=".5" fill="none"/>')
        b.append(f'<circle cx="282" cy="{y}" r="20" fill="#0b1020" stroke="{AM}" stroke-width="2"/>' + text(282, y + 7, "×", 22, AM, "700", "middle"))
        b.append(f'<path d="M302 {y} L400 {y}" stroke="{MU}" stroke-opacity=".5" fill="none"/>')
        b.append(f'<rect x="400" y="{y-16}" width="80" height="32" rx="7" fill="{PANEL}" stroke="{AM}" stroke-opacity=".7"/>')
        lab = str(p[i]).replace("-", "\u2212")
        b.append(f'<text x="440" y="{y+5}" font-size="15" fill="{AM}" font-weight="700" text-anchor="middle" class="m" opacity="0">{lab}<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.22;.27;.95;1" dur="4.5s" repeatCount="indefinite"/></text>')
        b.append(f'<path d="M480 {y} C550 {y} 550 {SY} 612 {SY}" stroke="{MU}" stroke-opacity=".5" fill="none"/>')
    b.append(f'<path d="M668 {SY} L790 {SY}" stroke="{MU}" stroke-opacity=".5" fill="none" marker-end="url(#arr)"/>')
    b.append(f'<circle cx="640" cy="{SY}" r="28" fill="#0b1020" stroke="{GR}" stroke-width="2.5"><animate attributeName="r" values="28;28;34;28;28" keyTimes="0;.42;.46;.52;1" dur="4.5s" repeatCount="indefinite"/></circle>' + text(640, SY + 9, "Σ", 28, GR, "700", "middle"))
    b.append(f'<rect x="790" y="{SY-32}" width="170" height="64" rx="10" fill="{PANEL}" stroke="{GR}" stroke-width="1.5"/>' + text(805, SY - 12, "acc (INT32)", 11, MU, "600"))
    b.append(f'<text x="875" y="{SY+22}" font-size="28" fill="{GR}" font-weight="800" text-anchor="middle" class="m" opacity="0">−70<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.54;.6;.95;1" dur="4.5s" repeatCount="indefinite"/></text>')
    for i, y in enumerate(ys):
        path = f"M124,{y} L282,{y} L480,{y} C550,{y} 550,{SY} 612,{SY} L790,{SY}"
        b.append(f'''<circle r="5" fill="{CY}" filter="url(#glow)" opacity="0"><animateMotion dur="4.5s" repeatCount="indefinite" path="{path}" keyTimes="0;.55;1" keyPoints="0;1;1" calcMode="linear"/>
<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.04;.52;.56;1" dur="4.5s" repeatCount="indefinite"/></circle>''')
    b.append(f'<text x="500" y="445" font-size="22" fill="{TX}" text-anchor="middle" class="m" opacity="0">60 + (−63) + (−100) + 33 = −70<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.54;.6;.95;1" dur="4.5s" repeatCount="indefinite"/></text>')
    b.append(text(500, 478, "Four 8-bit pairs in a 32-bit word become one 32-bit sum, the same result as four separate multiply-adds.", 13, MU, "normal", "middle"))
    save("simd-mac.svg", "\n".join(b), W, H, "How the 4-lane SIMD MAC works",
         "Four INT8 activation and weight pairs are multiplied in parallel and summed into one INT32 accumulator in a single instruction. Example: 60 minus 63 minus 100 plus 33 equals minus 70.")


# ---------------------------------------------------------------- scalar vs simd
def sv():
    W, H = 1000, 430
    b = [text(500, 48, "Same work, fewer steps", 28, TX, "800", "middle"),
         text(500, 76, "Idealised inner loop for four INT8 products. A concept sketch, not a measurement.", 14, MU, "normal", "middle")]
    D = 6.0
    b.append(text(40, 148, "Scalar RV32IM", 17, RO, "700") + text(40, 168, "one pair at a time", 12, MU))
    b.append(text(40, 268, "SIMD MAC", 17, CY, "700") + text(40, 288, "four pairs at once", 12, MU))
    def lit(x):
        f = (x - 220) / 610 * 0.8
        return f"0.18;0.18;0.6;0.6;0.18", f"0;{f:.3f};{f+0.03:.3f};.97;1"
    for k in range(4):
        x = 230 + k * 150
        v, kt = lit(x)
        b.append(f'<rect x="{x}" y="120" width="130" height="56" rx="10" fill="{RO}" fill-opacity=".2" stroke="{RO}"><animate attributeName="fill-opacity" values="{v}" keyTimes="{kt}" dur="{D}s" repeatCount="indefinite"/></rect>')
        b.append(text(x + 65, 144, "mul + add", 15, TX, "700", "middle", True) + text(x + 65, 163, f"pair {k}", 12, "#dfe5fa", "normal", "middle"))
    v, kt = lit(230)
    b.append(f'<rect x="230" y="240" width="130" height="56" rx="10" fill="{CY}" fill-opacity=".2" stroke="{CY}"><animate attributeName="fill-opacity" values="{v}" keyTimes="{kt}" dur="{D}s" repeatCount="indefinite"/></rect>')
    b.append(text(295, 264, "simd_mac", 15, TX, "700", "middle", True) + text(295, 283, "pairs 0 to 3", 12, "#dfe5fa", "normal", "middle"))
    b.append(f'<path d="M220 345 L840 345" stroke="{MU}" stroke-width="1.5" marker-end="url(#arr)"/>' + text(840, 366, "time", 12, MU, "normal", "end"))
    b.append(f'<g><line x1="0" y1="100" x2="0" y2="345" stroke="{AM}" stroke-width="2" stroke-dasharray="5 4"/><circle cx="0" cy="345" r="5" fill="{AM}"/>'
             f'<animateTransform attributeName="transform" type="translate" values="220 0;830 0;830 0" keyTimes="0;.8;1" dur="{D}s" repeatCount="indefinite"/></g>')
    b.append(f'<text x="905" y="157" font-size="32" font-weight="800" fill="{RO}" text-anchor="middle" opacity="0">4 steps<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.8;.84;.97;1" dur="{D}s" repeatCount="indefinite"/></text>')
    b.append(f'<text x="905" y="277" font-size="32" font-weight="800" fill="{CY}" text-anchor="middle" opacity="0">1 step<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.05;.09;.97;1" dur="{D}s" repeatCount="indefinite"/></text>')
    b.append(text(500, 396, "Real programs also spend cycles on loads, loop control and memory, so the real ratio is not exactly 4.", 13, MU, "normal", "middle"))
    b.append(text(500, 416, "The earlier project measured 4.47× fewer cycles on one network (quoted, not reproduced here).", 13, AM, "normal", "middle"))
    save("scalar-vs-simd.svg", "\n".join(b), W, H, "Scalar versus SIMD inner loop",
         "A scalar core needs four multiply-add steps for four INT8 products; the SIMD MAC needs one. Idealised sketch, not a measurement.")


# ---------------------------------------------------------------- pipeline
def pipeline():
    W, H = 1200, 390
    b = [text(600, 40, "From dataset to dashboard", 26, TX, "800", "middle")]
    zones = [(25, 375, AM, "TRAINING · COLAB TPU · FLOATING POINT"), (415, 375, VI, "QUANTIZATION · HOST"),
             (805, 190, CY, "RISC-V · RTL SIMULATION"), (1010, 170, GR, "OUTPUT")]
    for x, w, c, s in zones:
        b.append(f'<rect x="{x}" y="75" width="{w}" height="245" rx="14" fill="{c}" fill-opacity=".06" stroke="{c}" stroke-opacity=".45"/>' + text(x + w / 2, 98, s, 11, c, "700", "middle", extra='letter-spacing="1.2"'))
    def box(x, y, w, h, t1, t2, c):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{PANEL}" stroke="{c}" stroke-width="1.5"/>'
                + text(x + w / 2, y + h / 2 - 2, t1, 16, TX, "700", "middle") + text(x + w / 2, y + h / 2 + 18, t2, 12, MU, "normal", "middle"))
    b.append(box(45, 150, 150, 80, "HIGGS", "11M × 28 features", AM))
    b.append(box(230, 150, 150, 80, "Keras MLP", "3 sizes, FP32", AM))
    b.append(box(435, 150, 150, 80, "INT8 quantize", "8-bit weights", VI))
    b.append(box(620, 150, 150, 80, "Integer reference", "NumPy, exact", VI))
    b.append(box(825, 105, 150, 70, "Scalar RV32IM", "no custom unit", RO))
    b.append(box(825, 215, 150, 70, "SIMD MAC", "custom-0 instruction", CY))
    b.append(box(1025, 150, 140, 80, "Cycles · Fmax", "dashboard + report", GR))
    paths = ["M195 190 L228 190", "M380 190 L433 190", "M585 190 L618 190",
             "M770 190 C800 190 800 140 823 140", "M770 190 C800 190 800 250 823 250",
             "M975 140 C1000 140 1000 190 1023 190", "M975 250 C1000 250 1000 190 1023 190"]
    for i, d in enumerate(paths):
        b.append(f'<path d="{d}" fill="none" stroke="{MU}" stroke-width="1.8" marker-end="url(#arr)"/>')
        b.append(f'<circle r="4" fill="{CY}" filter="url(#glow)"><animateMotion dur="2.4s" begin="{(i%4)*0.3}s" repeatCount="indefinite" path="{d}"/></circle>')
    b.append(f'<path d="M695 150 C695 120 900 70 900 103" fill="none" stroke="{VI}" stroke-dasharray="5 5" stroke-opacity=".0"/>')
    b.append(f'<line x1="40" y1="345" x2="75" y2="345" stroke="{VI}" stroke-width="2" stroke-dasharray="5 4"/>' + text(85, 350, "bit-exact check: every layer output must equal the integer reference, in scalar and in SIMD firmware", 13, MU))
    b.append(f'<circle cx="47" cy="369" r="5" fill="{AM}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>' + text(85, 374, "All stages are planned. None has been executed yet.", 13, AM, "600"))
    save("pipeline.svg", "\n".join(b), W, H, "Project pipeline",
         "HIGGS data is used to train a Keras MLP on a Colab TPU, quantized to INT8, checked against an integer reference, run on a scalar and a SIMD PicoRV32 simulation, and turned into a dashboard and report.")


# ---------------------------------------------------------------- models
def models():
    W, H = 1100, 440
    b = [text(550, 40, "Three provisional MLPs", 26, TX, "800", "middle"),
         text(550, 64, "Not implemented yet. Sizes may change before the P2 architecture freeze.", 13, MU, "normal", "middle")]
    nmap = {2: 2, 28: 5, 64: 6, 128: 7, 256: 8, 512: 9}
    specs = [("Small", [28, 64, 64, 2], "6,016", "5.9 KiB", 6016, CY, False),
             ("Medium", [28, 256, 256, 128, 2], "105,728", "103.2 KiB", 105728, GR, True),
             ("Large", [28, 512, 512, 512, 256, 2], "670,208", "654.5 KiB", 670208, VI, False)]
    for pi, (name, layers, macs, kib, mv, col, mand) in enumerate(specs):
        px = 20 + pi * 360
        b.append(f'<rect x="{px}" y="85" width="340" height="335" rx="14" fill="{PANEL}" stroke="{col}" stroke-opacity=".5"/>')
        b.append(text(px + 20, 118, name, 22, TX, "800"))
        b.append(text(px + 20, 138, "-".join(map(str, layers)), 13, MU, "normal", mono=True))
        if mand:
            b.append(f'<rect x="{px+212}" y="102" width="108" height="26" rx="13" fill="{col}"/>' + text(px + 266, 120, "MANDATORY", 12, "#0b1020", "800", "middle", extra='letter-spacing="1"'))
        else:
            b.append(f'<rect x="{px+222}" y="102" width="98" height="26" rx="13" fill="none" stroke="{col}" stroke-dasharray="4 3"/>' + text(px + 271, 120, "extended", 12, col, "700", "middle"))
        n = len(layers)
        xs = [px + 45 + i * (250 / (n - 1)) for i in range(n)]
        cols = []
        for i, wd in enumerate(layers):
            k = nmap[wd]
            cols.append([(xs[i], 225 + (j - (k - 1) / 2) * 17) for j in range(k)])
        for i in range(n - 1):
            for (x1, y1) in cols[i]:
                for (x2, y2) in cols[i + 1]:
                    b.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-opacity=".10"/>')
        for i, c in enumerate(cols):
            for (x, y) in c:
                b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{col}"><animate attributeName="r" values="3.5;6;3.5" dur="2.6s" begin="{i*0.4}s" repeatCount="indefinite"/><animate attributeName="fill-opacity" values=".45;1;.45" dur="2.6s" begin="{i*0.4}s" repeatCount="indefinite"/></circle>')
            b.append(text(xs[i], 318, str(layers[i]), 12, MU, "600", "middle", True))
        b.append(text(px + 20, 350, f"{macs} MACs", 16, TX, "700", mono=True) + text(px + 320, 350, f"{kib} INT8", 14, col, "700", "end", True))
        bw = 300 * mv / 670208
        b.append(f'<rect x="{px+20}" y="364" width="300" height="9" rx="4.5" fill="#fff" fill-opacity=".06"/>')
        b.append(f'<rect x="{px+20}" y="364" width="{max(bw,3):.1f}" height="9" rx="4.5" fill="{col}"><animate attributeName="width" values="0;{max(bw,3):.1f};{max(bw,3):.1f}" keyTimes="0;.4;1" dur="4s" repeatCount="indefinite"/></rect>')
        b.append(text(px + 20, 396, "Bar: MACs per inference, one linear scale for all three.", 11, MU))
        b.append(text(px + 20, 411, "Counts are arithmetic, not measurements.", 11, MU))
    save("models.svg", "\n".join(b), W, H, "Provisional MLP sizes",
         "Small 28-64-64-2 with 6,016 MACs, Medium 28-256-256-128-2 with 105,728 MACs (mandatory), Large 28-512-512-512-256-2 with 670,208 MACs.")


# ---------------------------------------------------------------- reference numbers
def reference():
    W, H = 1100, 500
    b = [f'<rect x="20" y="18" width="1060" height="46" rx="10" fill="{AM}" fill-opacity=".12" stroke="{AM}" stroke-opacity=".7"/>',
         text(550, 40, "QUOTED REFERENCE: riscv-edge-ai, MNIST 784-128-10 network", 15, AM, "800", "middle", extra='letter-spacing="1"'),
         text(550, 57, "These are results of the earlier project, not of this one. They were not re-run here.", 12, "#e8d9a8", "normal", "middle")]
    b.append(f'<rect x="20" y="80" width="530" height="215" rx="14" fill="{PANEL}" stroke="{STROKE}"/>')
    b.append(text(40, 108, "Clock cycles per inference", 17, TX, "700") + text(40, 126, "RTL simulation, no wait states. Lower is better.", 12, MU))
    sc = 480
    b.append(text(40, 156, "Scalar, unrolled", 12, MU, "600") + text(520, 156, "2,583,289", 13, RO, "800", "end", True))
    b.append(f'<rect x="40" y="162" width="{sc}" height="26" rx="6" fill="{RO}" fill-opacity=".85"><animate attributeName="width" values="0;{sc};{sc}" keyTimes="0;.35;1" dur="5s" repeatCount="indefinite"/></rect>')
    simd = round(sc * 577451 / 2583289)
    b.append(text(40, 214, "SIMD MAC, unrolled", 12, MU, "600") + text(520, 214, "577,451", 13, CY, "800", "end", True))
    b.append(f'<rect x="40" y="220" width="{simd}" height="26" rx="6" fill="{CY}"><animate attributeName="width" values="0;{simd};{simd}" keyTimes="0;.35;1" dur="5s" repeatCount="indefinite"/></rect>')
    b.append(text(520, 272, "4.47×", 40, GR, "800", "end") + text(520, 290, "fewer cycles", 13, GR, "700", "end"))
    b.append(text(40, 282, "With 16 memory wait states: 4.27× fewer.", 12, MU))
    b.append(f'<rect x="570" y="80" width="510" height="215" rx="14" fill="{PANEL}" stroke="{STROKE}"/>')
    b.append(text(590, 108, "Hardware cost of the complete core", 17, TX, "700") + text(590, 126, "ECP5, Yosys synthesis. Fmax is the best of three placement seeds.", 12, MU))
    rows = [("LUT4", "+545", 1942, 2487, "1,942 → 2,487", CY), ("Flip-flops", "+34", 924, 958, "924 → 958", CY),
            ("DSP blocks", "+4", 4, 8, "4 → 8", CY), ("Fmax", "−14%", 84.8, 72.8, "84.8 → 72.8 MHz", RO)]
    for i, (lab, dl, a, c, ns, col) in enumerate(rows):
        y = 144 + i * 34
        mx = max(a, c)
        wa, wc = 220 * a / mx, 220 * c / mx
        b.append(text(590, y + 11, lab, 13, TX, "700") + text(590, y + 25, dl, 11, col, "700"))
        b.append(f'<rect x="690" y="{y}" width="{wa:.1f}" height="9" rx="4" fill="#fff" fill-opacity=".28"/>')
        b.append(f'<rect x="690" y="{y+13}" width="{wc:.1f}" height="9" rx="4" fill="{col}"><animate attributeName="width" values="0;{wc:.1f};{wc:.1f}" keyTimes="0;.35;1" dur="5s" repeatCount="indefinite"/></rect>')
        b.append(text(1065, y + 17, ns, 13, TX, "600", "end", True))
    b.append(text(590, 288, "Grey bar = core without the unit. Colour bar = core with the unit.", 11, MU))
    b.append(f'<rect x="20" y="312" width="530" height="170" rx="14" fill="{PANEL}" stroke="{STROKE}"/>')
    b.append(text(40, 340, "From cycles to estimated time", 17, TX, "700"))
    b.append(text(40, 375, "4.47× cycles × (72.8 ÷ 84.8 MHz) ≈ 3.8×", 19, GR, "800", mono=True))
    b.append(text(40, 397, "An estimate (30.5 ms vs 7.9 ms), not a measurement.", 12, MU))
    b.append(text(40, 430, "Break-even: the unit only wins in time if its cycle", 13, TX))
    b.append(text(40, 449, "speed-up exceeds 84.8 ÷ 72.8 = 1.16× (computed here).", 13, TX))
    b.append(f'<rect x="570" y="312" width="510" height="170" rx="14" fill="none" stroke="{AM}" stroke-width="1.8" stroke-dasharray="7 6"/>')
    b.append(f'<text x="640" y="415" font-size="86" font-weight="800" fill="{AM}" text-anchor="middle">?<animate attributeName="opacity" values="1;.25;1" dur="2s" repeatCount="indefinite"/></text>')
    b.append(text(710, 352, "THIS PROJECT", 14, AM, "800", extra='letter-spacing="2"'))
    b.append(text(710, 382, "Cycle speed-up on HIGGS MLPs", 14, TX, "600"))
    b.append(text(710, 402, "Small, Medium and Large sizes", 13, MU))
    b.append(text(710, 430, "Estimated time speed-up per size", 14, TX, "600"))
    b.append(text(710, 456, "Status: not measured", 14, AM, "700"))
    save("reference-numbers.svg", "\n".join(b), W, H, "Quoted reference figures and what is still unknown",
         "Quoted from the earlier riscv-edge-ai project: 4.47x fewer cycles on one MNIST network, hardware cost and clock figures, and an estimated 3.8x time speed-up. The results for this project are not yet measured.")


# ---------------------------------------------------------------- roadmap
def roadmap():
    W, H = 1200, 370
    b = [text(600, 42, "30 days, 10 phases", 26, TX, "800", "middle"),
         text(600, 64, "Day 01 is 1 December 2026. Slips are recorded, not hidden.", 13, MU, "normal", "middle")]
    x0, cw = 60, 36
    ph = [("P0", "Cleanup & docs", 1, 2, AM, 0), ("P1", "Data & env checks", 3, 5, AM, 1), ("P2", "TPU training", 6, 10, VI, 0),
          ("P3", "INT8 quantization", 11, 13, VI, 1), ("P4", "Scalar engine", 14, 17, CY, 0), ("P5", "SIMD integration", 18, 20, CY, 1),
          ("P6", "Experiments", 21, 24, CY, 0), ("P7", "Website", 25, 26, GR, 1), ("P8", "Report", 27, 29, GR, 0), ("P9", "Release", 30, 30, GR, 1)]
    for d in range(1, 31):
        cx = x0 + (d - 1) * cw + cw / 2
        b.append(text(cx, 222, f"{d}", 10, MU, "normal", "middle", True))
    b.append(text(x0, 244, "1 Dec", 11, MU) + text(x0 + 30 * cw, 244, "30 Dec", 11, MU, "normal", "end"))
    for code, name, s, e, col, tier in ph:
        x = x0 + (s - 1) * cw
        w = (e - s + 1) * cw
        b.append(f'<rect x="{x+1}" y="150" width="{w-2}" height="48" rx="8" fill="{col}" fill-opacity=".85"/>')
        if code == "P0":  # complete: green outline and a check badge
            b.append(f'<rect x="{x+1}" y="150" width="{w-2}" height="48" rx="8" fill="none" stroke="{GR}" stroke-width="3"/>')
            b.append(f'<circle cx="{x+w-6}" cy="152" r="10" fill="{GR}"/><path d="M{x+w-11} 152.5 l3.6 3.6 l6.4 -7" stroke="#0b1020" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
        if code == "P1":  # in progress: dashed white outline
            b.append(f'<rect x="{x-2}" y="147" width="{w+4}" height="54" rx="10" fill="none" stroke="#fff" stroke-opacity=".85" stroke-width="2" stroke-dasharray="5 4"><animate attributeName="stroke-opacity" values=".85;.25;.85" dur="2.4s" repeatCount="indefinite"/></rect>')
        b.append(text(x + w / 2, 180, code, 17, "#0b1020", "800", "middle"))
        cx = x + w / 2
        if code == "P8": cx = x + 34
        if code == "P9":
            ly, anchor, tx = 126, "end", 1140
        else:
            ly, anchor, tx = (96 if tier == 0 else 126), "middle", cx
        label = f"{code} {name}" + (" (in progress)" if code == "P1" else "")
        b.append(text(tx, ly, label, 13, TX, "600", anchor))
        b.append(f'<line x1="{cx}" y1="{ly+6}" x2="{cx}" y2="150" stroke="{col}" stroke-opacity=".6" stroke-dasharray="3 3"/>')
    b.append(f'<rect x="0" y="146" width="40" height="56" fill="#fff" fill-opacity=".14" rx="6"><animate attributeName="x" values="{x0-40};{x0+30*cw};{x0+30*cw}" keyTimes="0;.85;1" dur="8s" repeatCount="indefinite"/></rect>')
    b.append(f'<circle cx="{x0+cw/2}" cy="254" r="5" fill="none" stroke="{AM}" stroke-width="2"><animate attributeName="r" values="5;16;5" dur="2s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0;1" dur="2s" repeatCount="indefinite"/></circle>')
    b.append(f'<path d="M{x0+cw/2} 290 L{x0+cw/2} 256" stroke="{AM}" stroke-width="2" marker-end="url(#arr)"/>' + text(x0 + cw / 2 + 12, 296, "P0 complete (1 of 10 phases). P1 in progress.", 14, AM, "700"))
    lx = 60
    for c, s in [(AM, "Setup"), (VI, "Model"), (CY, "Hardware"), (GR, "Delivery")]:
        b.append(f'<rect x="{lx}" y="330" width="14" height="14" rx="4" fill="{c}"/>' + text(lx + 22, 342, s, 13, MU, "600"))
        lx += 120
    save("roadmap.svg", "\n".join(b), W, H, "30-day roadmap",
         "Ten phases over 30 days: P0 cleanup (complete), P1 data and environment checks (in progress), P2 TPU training, P3 INT8 quantization, P4 scalar engine, P5 SIMD integration, P6 experiments, P7 website, P8 report, P9 release. Day 01: one of ten phases complete.")


# ---------------------------------------------------------------- questions
def questions():
    W, H = 1100, 340
    b = [text(550, 44, "Three questions this project answers", 26, TX, "800", "middle")]
    cards = [(20, "Does it generalise?", ["A different task and dataset: particle-collision", "events instead of handwritten digits."], "research question", CY),
             (390, "Does it scale?", ["Three network sizes, from about 6 thousand", "to 670 thousand multiply-accumulates."], "H1", GR),
             (760, "What does it cost?", ["Memory capacity, memory latency and clock", "frequency can eat into the cycle speed-up."], "H2 · H3 · H4", VI)]
    for x, t, lines, tag, col in cards:
        b.append(f'<rect x="{x}" y="75" width="320" height="245" rx="14" fill="{PANEL}" stroke="{col}" stroke-opacity=".55"/>')
        b.append(text(x + 160, 222, t, 21, TX, "800", "middle"))
        for i, l in enumerate(lines):
            b.append(text(x + 160, 247 + i * 19, l, 13, MU, "normal", "middle"))
        tw = int(len(tag) * 8 + 26)
        b.append(f'<rect x="{x+160-tw/2}" y="283" width="{tw}" height="24" rx="12" fill="{col}" fill-opacity=".15" stroke="{col}"/>' + text(x + 160, 300, tag, 12, col, "700", "middle"))
    x = 20
    b.append(f'<rect x="{x+40}" y="105" width="95" height="62" rx="8" fill="#0b1020" stroke="{MU}"/>' + text(x + 87, 132, "MNIST", 14, TX, "700", "middle") + text(x + 87, 152, "784 → 10", 12, MU, "normal", "middle", True))
    b.append(f'<rect x="{x+185}" y="105" width="95" height="62" rx="8" fill="#0b1020" stroke="{CY}"/>' + text(x + 232, 132, "HIGGS", 14, CY, "700", "middle") + text(x + 232, 152, "28 → 2", 12, MU, "normal", "middle", True))
    b.append(f'<path d="M{x+140} 136 L{x+180} 136" stroke="{MU}" stroke-width="2" marker-end="url(#arr)"/>')
    b.append(f'<circle r="4" fill="{CY}" filter="url(#glow)"><animateMotion dur="1.6s" repeatCount="indefinite" path="M{x+140},136 L{x+178},136"/></circle>')
    b.append(text(x + 160, 190, "?", 22, CY, "800", "middle"))
    x = 390
    for i, (bx, h, lab) in enumerate([(x + 85, 26, "S"), (x + 140, 52, "M"), (x + 195, 84, "L")]):
        b.append(f'<rect x="{bx}" y="{178-h}" width="40" height="{h}" rx="6" fill="{GR}" fill-opacity=".9"><animate attributeName="height" values="0;{h};{h};0" keyTimes="0;.4;.9;1" dur="3.4s" begin="{i*0.3}s" repeatCount="indefinite"/><animate attributeName="y" values="178;{178-h};{178-h};178" keyTimes="0;.4;.9;1" dur="3.4s" begin="{i*0.3}s" repeatCount="indefinite"/></rect>')
        b.append(text(bx + 20, 196, lab, 12, MU, "700", "middle"))
    x = 760
    b.append(f'<circle cx="{x+160}" cy="138" r="38" fill="#0b1020" stroke="{VI}" stroke-width="2.5"/>')
    b.append(f'<g transform="translate({x+160} 138)"><line x1="0" y1="0" x2="0" y2="-28" stroke="{VI}" stroke-width="3" stroke-linecap="round"><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="4s" repeatCount="indefinite"/></line><circle r="4" fill="{VI}"/></g>')
    b.append(f'<rect x="{x+50}" y="118" width="46" height="40" rx="6" fill="none" stroke="{MU}"/>' + text(x + 73, 143, "RAM", 12, MU, "700", "middle"))
    b.append(text(x + 255, 143, "MHz", 13, MU, "700", "middle"))
    save("questions.svg", "\n".join(b), W, H, "The three research questions",
         "Does the accelerator generalise to a different task, does it scale with network size, and what do memory and clock frequency cost?")


# ---------------------------------------------------------------- status
def status():
    W, H = 1100, 352
    b = [text(40, 46, "Where things stand", 24, TX, "800"), text(1060, 46, "Day 01 of 30", 18, AM, "800", "end")]
    b.append(f'<rect x="40" y="64" width="1020" height="14" rx="7" fill="#fff" fill-opacity=".07"/>')
    fw = 1020 / 30
    b.append(f'<rect x="40" y="64" width="{fw:.1f}" height="14" rx="7" fill="{AM}"/>')
    b.append(f'<rect x="40" y="64" width="40" height="14" rx="7" fill="#fff" fill-opacity=".45"><animate attributeName="x" values="40;{40+fw-40:.1f};40" dur="2.6s" repeatCount="indefinite"/></rect>')
    b.append(text(40, 102, "P0 complete: 1 of 10 phases (10%). This counts phases, not engineering effort.", 14, GR, "700"))
    def row(y, label, items, kind):
        col = {"done": GR, "next": CY, "plan": MU}[kind]
        out = [text(40, y - 14, label, 13, col, "800", extra='letter-spacing="1.5"')]
        x = 40
        for s in items:
            w = int(len(s) * 7.4 + 56)
            if kind == "done":
                out.append(f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="17" fill="{GR}" fill-opacity=".12" stroke="{GR}" stroke-opacity=".7"/>')
                out.append(f'<circle cx="{x+19}" cy="{y+17}" r="9" fill="{GR}"/><path d="M{x+14.5} {y+17.5} l3.2 3.2 l6 -6.4" stroke="#0b1020" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
            elif kind == "next":
                out.append(f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="17" fill="{CY}" fill-opacity=".12" stroke="{CY}"><animate attributeName="stroke-opacity" values="1;.35;1" dur="2.4s" repeatCount="indefinite"/></rect>')
                out.append(f'<circle cx="{x+19}" cy="{y+17}" r="9" fill="{CY}"/><path d="M{x+16} {y+12.5} l6 4.5 l-6 4.5z" fill="#0b1020"/>')
            else:
                out.append(f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="17" fill="none" stroke="{MU}" stroke-dasharray="5 4"/>')
                out.append(f'<circle cx="{x+19}" cy="{y+17}" r="8" fill="none" stroke="{MU}" stroke-width="1.8"/>')
            out.append(text(x + 38, y + 22, s, 14, TX if kind != "plan" else "#b6bfdc", "600"))
            x += w + 12
        return out
    b += row(150, "DONE (P0)", ["Audit and backup", "Repository reset", "Documentation", "Website preview (live)"], "done")
    b += row(226, "IN PROGRESS", ["P1-A Dataset documented (not downloaded)"], "next")
    b += row(302, "PLANNED", ["Dataset", "Trained models", "Hardware submodule", "Experiments", "Final dashboard (P7)", "Technical report"], "plan")
    save("status.svg", "\n".join(b), W, H, "Project status",
         "Day 1 of 30. P0 is complete: one of ten phases, 10 percent of phases and not of effort. Done: audit and backup, repository reset, documentation, website preview. In progress: P1-A, dataset documented, not downloaded. Planned: dataset, trained models, hardware submodule, experiments, final dashboard, technical report.")


# ---------------------------------------------------------------- divider (no card background)
def divider():
    s = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 6" width="1200" height="6" role="img" aria-label="divider">
<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{AM}"/><stop offset=".35" stop-color="{VI}"/><stop offset=".7" stop-color="{CY}"/><stop offset="1" stop-color="{GR}"/></linearGradient></defs>
<rect width="1200" height="6" rx="3" fill="url(#g)" opacity=".75"/>
<rect x="-200" width="200" height="6" rx="3" fill="#fff" opacity=".55"><animate attributeName="x" values="-200;1200" dur="3.2s" repeatCount="indefinite"/></rect>
</svg>
'''
    with open(os.path.join(OUT, "divider.svg"), "w", encoding="utf-8") as f:
        f.write(s)


# ---------------------------------------------------------------- dashboard badge (small, own background)
def badge_dashboard():
    w, h = 420, 56
    s = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Live research dashboard: open the project website">
<title>Live research dashboard</title>
<style>text{{font-family:{SANS}}}.m{{font-family:{MONO}}}</style>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{BG}" stroke="{CY}"/>
<rect x="1" y="1" width="150" height="{h-2}" rx="11" fill="{PANEL}"/>
<circle cx="26" cy="28" r="5" fill="{GR}"><animate attributeName="opacity" values="1;.35;1" dur="2.4s" repeatCount="indefinite"/></circle>
<text x="40" y="33" font-size="13" font-weight="700" fill="{GR}" class="m" letter-spacing="1">LIVE</text>
<text x="84" y="33" font-size="13" font-weight="700" fill="{TX}" class="m" letter-spacing="1">WEB</text>
<text x="170" y="25" font-size="15" font-weight="700" fill="{TX}">Research Dashboard</text>
<text x="170" y="43" font-size="12" fill="{MU}">Planning-stage preview, no results yet</text>
<path d="M392 22l8 6-8 6" fill="none" stroke="{CY}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
'''
    with open(os.path.join(OUT, "badge-dashboard.svg"), "w", encoding="utf-8") as f:
        f.write(s)


for fn in (hero, simd, sv, pipeline, models, reference, roadmap, questions, status, divider, badge_dashboard):
    fn()
print("ok", sorted(os.listdir(OUT)))

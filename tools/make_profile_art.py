"""Generate the animated figures for the organization profile (website v3.2 identity).

Writes a light and a dark version of each figure into profile/assets/:

  hero-{light,dark}.svg            Fig. 01  event wavefronts crossing a stylised tile array, with the
                                            Triskelion mark and the headline. Illustration, synthetic.
  two-clocks-{light,dark}.svg      Fig. 02  one neuron, two clocks: a fixed-rate sample clock against
                                            sparse input events and a textbook leaky integrate-and-fire
                                            membrane trace. Illustration, synthetic input.
  platform-flow-{light,dark}.svg   Fig. 03  model -> NIR -> OmniSDK -> core, with OmniSim as the
                                            reference. Conceptual, block level only.
  evidence-status-{light,dark}.svg Fig. 04  the five evidence stages and where the core stands today.
  mark-animated-{light,dark}.svg            the Triskelion mark with slowly turning orbits.

GitHub strips JavaScript from READMEs, so all motion is CSS keyframes inside the SVG. Every file honours
prefers-reduced-motion with a complete static frame. Fixed random seeds; no data, no measurements.
Colours follow the website's v3.2 paper-and-ink palette. Text uses system font stacks because an SVG
shown through <img> cannot load web fonts.

Run from the repo root: python tools/make_profile_art.py
"""
import math
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "profile" / "assets"
LOGO = ASSETS / "org-logo.svg"

SERIF = "Newsreader,'Iowan Old Style','Palatino Linotype',Palatino,Georgia,'Times New Roman',serif"
SANS = "Inter,'Segoe UI',-apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

# Website v3.2 tokens (src/styles/global.css), plus the hero's hot/cool signal pair.
THEMES = {
    "light": dict(bg="#f4f0e6", surface="#fbf9f3", subtle="#ebe6d9", border="#d6cfbd", strong="#8b8470",
                  text="#1b1a17", muted="#4a463c", accent="#1e3f66", teal="#1c6a62", violet="#5b3f93",
                  amber="#a65a10", hot="#d9771a", hot_edge="#a65a10", cool="#1e6fa8",
                  tile="#ebe6d9", tile_edge="#b9b09a"),
    "dark": dict(bg="#101216", surface="#171a20", subtle="#1f232b", border="#2d323d", strong="#4b5262",
                 text="#ece8de", muted="#b2ad9f", accent="#8fb8e6", teal="#4fc3b4", violet="#b39ae8",
                 amber="#e5a03a", hot="#ff9f1c", hot_edge="#ffd59a", cool="#5fd4ff",
                 tile="#161b24", tile_edge="#3a4252"),
}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg_open(w, h, title, desc):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-labelledby="t d">\n<title id="t">{esc(title)}</title>\n<desc id="d">{esc(desc)}</desc>\n')


def frame(w, h, c, fig, right):
    """Technical-plate frame used by every figure: hairline border plus mono corner labels."""
    return (f'<rect width="{w}" height="{h}" fill="{c["bg"]}"/>\n'
            f'<rect x="8.5" y="8.5" width="{w - 17}" height="{h - 17}" fill="none" stroke="{c["border"]}"/>\n'
            f'<text x="24" y="30" font-family="{MONO}" font-size="11" letter-spacing="1.2" fill="{c["muted"]}">{esc(fig)}</text>\n'
            f'<text x="{w - 24}" y="30" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="1.2" '
            f'fill="{c["muted"]}">{esc(right)}</text>\n')


# ---------------------------------------------------------------- Triskelion mark

def logo_parts():
    """Split the org logo into defs, orbits (arcs + their nodes), lobes and the dendrite/soma core."""
    src = LOGO.read_text(encoding="utf-8")
    defs = re.search(r"<defs>.*?</defs>", src, re.S).group(0)
    body = re.sub(r"<defs>.*?</defs>", "", src.split(">", 1)[1].rsplit("</svg>", 1)[0], flags=re.S)
    els = [ln.strip() for ln in body.splitlines() if ln.strip().startswith("<")]
    orbits, lobes, core = [], [], []
    for i, el in enumerate(els):
        if "A 198 198" in el or ('r="9"' in el):
            orbits.append(el)
        elif "A 118 118" in el or 'r="18"' in el:
            lobes.append(el)
        else:
            core.append(el)
    return defs, orbits, lobes, core


def mark(prefix, x, y, size, animated=True):
    """The Triskelion at (x, y) with the given size. Gradient ids are prefixed to stay unique per file."""
    defs, orbits, lobes, core = logo_parts()
    fix = lambda s: s.replace('id="g-', f'id="{prefix}-g-').replace("url(#g-", f"url(#{prefix}-g-")
    k = size / 512
    cls_o = ' class="tk-orbit"' if animated else ""
    cls_s = ' class="tk-soma"' if animated else ""
    return (f'{fix(defs)}\n<g transform="translate({x},{y}) scale({k:.4f})">\n'
            f'<g{cls_o}>{"".join(fix(o) for o in orbits)}</g>\n'
            f'<g>{"".join(fix(l) for l in lobes)}</g>\n'
            f'<g{cls_s}>{"".join(fix(e) for e in core)}</g>\n</g>\n')


MARK_CSS = """
.tk-orbit{transform-box:view-box;transform-origin:256px 256px;animation:tk-spin 48s linear infinite}
.tk-soma{transform-box:view-box;transform-origin:256px 256px;animation:tk-breathe 4.8s ease-in-out infinite}
@keyframes tk-spin{to{transform:rotate(360deg)}}
@keyframes tk-breathe{0%,100%{opacity:1}50%{opacity:.72}}
"""

REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


# ---------------------------------------------------------------- Fig. 01 hero

def hero(theme):
    c = THEMES[theme]
    W, H, CYCLE = 1280, 440, 9.0
    rng = random.Random(2026)
    out = [svg_open(W, H, "MorphoNerva: compute that waits for change.",
                    "Animated illustration. Event wavefronts cross a stylised array of tiles; only the tiles a "
                    "wavefront touches light up, then settle, so most of the array stays dark. Synthetic activity, "
                    "not measured data. The MorphoNerva Triskelion mark sits beside the headline.")]
    out.append(frame(W, H, c, "FIG. 01 · EVENT WAVEFRONT · TILE ARRAY", "ILLUSTRATION · SYNTHETIC · NOT MEASURED"))

    # Left column: mark, wordmark, eyebrow, headline, lead.
    out.append(mark("h", 48, 64, 76))
    out.append(f'<text x="136" y="113" font-family="{SERIF}" font-size="34" font-weight="500" fill="{c["text"]}">'
               f'MorphoNerva</text>\n')
    out.append(f'<text x="50" y="186" font-family="{MONO}" font-size="12.5" letter-spacing="1.6" fill="{c["amber"]}">'
               f'NEUROMORPHIC COMPUTING · PROTOTYPE 0</text>\n')
    out.append(f'<text font-family="{SERIF}" font-size="52" font-weight="500" fill="{c["text"]}">'
               f'<tspan x="48" y="246">Compute that waits</tspan><tspan x="48" y="306">for change.</tspan></text>\n')
    out.append(f'<text font-family="{SANS}" font-size="16.5" fill="{c["muted"]}">'
               f'<tspan x="50" y="350">A neuromorphic processor core and the software to program it,</tspan>'
               f'<tspan x="50" y="374">for always-on sensing where power, heat and bandwidth are the limits.</tspan></text>\n')
    out.append(f'<line x1="50" y1="398" x2="560" y2="398" stroke="{c["border"]}"/>\n')
    out.append(f'<text x="50" y="418" font-family="{MONO}" font-size="11" fill="{c["muted"]}">'
               f'In development: checked in simulation, FPGA prototype next.</text>\n')

    # Right: isometric tile array.
    N, s = 13, 25.0
    ox, oy = 940, 104
    iso = lambda i, j: (ox + (i - j) * 0.866 * s, oy + (i + j) * 0.5 * s)
    kq = 0.42 * s

    def tile(i, j):
        x, y = iso(i, j)
        return f"{x:.1f},{y - kq:.1f} {x + kq * 1.732:.1f},{y:.1f} {x:.1f},{y + kq:.1f} {x - kq * 1.732:.1f},{y:.1f}"

    out.append(f'<g fill="{c["tile"]}" stroke="{c["tile_edge"]}" stroke-width="0.7">')
    out.append("".join(f'<polygon points="{tile(i, j)}"/>' for j in range(N) for i in range(N)))
    out.append("</g>\n")

    # Three wavefronts per cycle, each from its own origin. A tile on the wavefront lights with p=0.3.
    waves = [((3, 4), 0.2), ((10, 8), 3.2), ((5, 11), 6.1)]
    speed = 0.16  # seconds per tile of distance
    flashes, rings, static_lit = [], [], set()
    for w_idx, ((oi, oj), t0) in enumerate(waves):
        cx, cy = iso(oi, oj)
        rings.append((cx, cy, t0))
        for j in range(N):
            for i in range(N):
                d = math.hypot(i - oi, j - oj)
                if d > 7.5 or rng.random() > 0.3:
                    continue
                t = (t0 + d * speed) % CYCLE
                flashes.append((i, j, t))
                if w_idx == 0 and 2.0 < d < 3.6:
                    static_lit.add((i, j))
    out.append(f'<g class="lit" fill="{c["hot"]}" stroke="{c["hot_edge"]}" stroke-width="0.7">')
    out.append("".join(f'<polygon points="{tile(i, j)}" style="animation-delay:{t - CYCLE:.2f}s"/>'
                       for i, j, t in flashes))
    out.append("</g>\n")
    out.append(f'<g class="still" fill="{c["hot"]}" stroke="{c["hot_edge"]}" stroke-width="0.7">')
    out.append("".join(f'<polygon points="{tile(i, j)}"/>' for i, j in sorted(static_lit)))
    out.append("</g>\n")
    out.append(f'<g fill="none" stroke="{c["cool"]}" stroke-width="1.1">')
    for cx, cy, t0 in rings:
        out.append(f'<ellipse class="ring" cx="{cx:.1f}" cy="{cy:.1f}" rx="{1.2247 * s:.1f}" ry="{0.7071 * s:.1f}" '
                   f'style="animation-delay:{t0 - CYCLE:.2f}s"/>')
    out.append("</g>\n")
    out.append(f'<text x="{W - 24}" y="{H - 22}" text-anchor="end" font-family="{MONO}" font-size="11" '
               f'fill="{c["muted"]}">lit tiles compute, then settle · most of the array stays dark</text>\n')

    out.append(f"<style>{MARK_CSS}"
               f".lit polygon{{opacity:0;animation:flash {CYCLE}s linear infinite}}"
               f".still{{display:none}}"
               f".ring{{opacity:0;transform-box:fill-box;transform-origin:center;animation:ring {CYCLE}s ease-out infinite}}"
               f"@keyframes flash{{0%{{opacity:1}}5%{{opacity:.85}}10%{{opacity:0}}100%{{opacity:0}}}}"
               f"@keyframes ring{{0%{{opacity:.9;transform:scale(.4)}}24%{{opacity:0;transform:scale(6.2)}}100%{{opacity:0;transform:scale(6.2)}}}}"
               f"@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}.still{{display:inline}}}}"
               f"</style>\n</svg>\n")
    return "".join(out)


# ---------------------------------------------------------------- Fig. 02 two clocks

def two_clocks(theme):
    c = THEMES[theme]
    W, H, CYCLE = 1280, 372, 10.0
    x0, x1 = 230, 1236
    T = 200  # simulation steps across the plot
    px = lambda k: x0 + (x1 - x0) * k / T
    rng = random.Random(7)

    # Sparse input events (synthetic): two quiet stretches, one busy burst.
    ev = sorted(set([18, 22] + [rng.randint(70, 112) for _ in range(9)] + [150, 156, 161]))
    yA, yB, yC0, yC1 = 92, 152, 312, 204  # rows: clock, events, membrane (baseline, threshold)
    vy = lambda val: yC0 - (yC0 - yC1) * val
    # Textbook leaky integrate-and-fire, illustrative constants only. A spike step adds two points
    # (threshold, then reset) so the trace drops vertically.
    v, path, spikes = 0.0, [], []
    for k in range(T + 1):
        v = v * 0.955 + 0.34 * ev.count(k)
        if v >= 1.0:
            spikes.append(k)
            path.append(f"{px(k):.1f},{vy(1.0):.1f}")
            v = 0.0
        path.append(f"{px(k):.1f},{vy(v):.1f}")

    out = [svg_open(W, H, "One neuron, two clocks",
                    "Animated illustration. Top: a fixed-rate sample clock where every tick does work. Middle: "
                    "sparse input events. Bottom: the membrane potential of a textbook leaky integrate-and-fire "
                    "neuron, which rises with each event, leaks back between them and emits a spike when it "
                    "crosses the threshold. Synthetic input, not measured data.")]
    out.append(frame(W, H, c, "FIG. 02 · ONE NEURON, TWO CLOCKS", "ILLUSTRATION · TEXTBOOK LIF · SYNTHETIC INPUT"))
    lab = lambda y, a, b: (f'<text x="40" y="{y - 4}" font-family="{SANS}" font-size="14" font-weight="600" '
                           f'fill="{c["text"]}">{a}</text><text x="40" y="{y + 14}" font-family="{MONO}" '
                           f'font-size="10.5" fill="{c["muted"]}">{b}</text>\n')
    out.append(lab(yA, "Sample clock", "every tick does work"))
    out.append(lab(yB, "Input events", "work only on change"))
    out.append(lab((yC0 + yC1) // 2, "Membrane potential", "leaks between events"))

    # The playhead sweeps the plot in the first 90% of the cycle; clock ticks flash as it passes, and a
    # paper-coloured cover slides with it so events, trace and spikes appear in time order.
    at = lambda k: 0.9 * CYCLE * k / T - CYCLE
    for k in range(0, T + 1, 5):
        x = px(k)
        out.append(f'<line class="tick" x1="{x:.1f}" y1="{yA - 12}" x2="{x:.1f}" y2="{yA + 12}" stroke="{c["accent"]}" '
                   f'stroke-width="2" style="animation-delay:{at(k):.2f}s"/>')
    out.append("\n")
    out.append(f'<line x1="{x0}" y1="{yB}" x2="{x1}" y2="{yB}" stroke="{c["border"]}"/>\n')
    out.append(f'<g stroke="{c["hot"]}" stroke-width="3" stroke-linecap="round">')
    out.append("".join(f'<line x1="{px(k):.1f}" y1="{yB - 16}" x2="{px(k):.1f}" y2="{yB + 16}"/>' for k in ev))
    out.append("</g>\n")
    # Membrane row: threshold, trace, output spikes, legend.
    out.append(f'<line x1="{x0}" y1="{yC1}" x2="{x1}" y2="{yC1}" stroke="{c["strong"]}" stroke-dasharray="5 5"/>\n')
    out.append(f'<line x1="{x0}" y1="{yC0}" x2="{x1}" y2="{yC0}" stroke="{c["border"]}"/>\n')
    out.append(f'<polyline points="{" ".join(path)}" fill="none" stroke="{c["teal"]}" stroke-width="2.2" '
               f'stroke-linejoin="round"/>\n')
    out.append("".join(f'<circle cx="{px(k):.1f}" cy="{yC1 - 16}" r="6" fill="{c["violet"]}"/>' for k in spikes))
    out.append(f'<rect class="cover" x="{x0 - 2}" y="{yB - 20}" width="{x1 - x0 + 8}" height="{yC0 - yB + 26}" '
               f'fill="{c["bg"]}"/>\n')
    out.append(f'<line class="head" x1="{x0}" y1="{yA - 26}" x2="{x0}" y2="{yC0 + 8}" stroke="{c["text"]}" '
               f'stroke-width="1" opacity=".55"/>\n')
    out.append(f'<text x="{x1}" y="{yC0 + 22}" text-anchor="end" font-family="{MONO}" font-size="10.5" '
               f'fill="{c["muted"]}"><tspan fill="{c["violet"]}">●</tspan> output spike   '
               f'<tspan fill="{c["strong"]}">- - -</tspan> threshold   <tspan fill="{c["hot"]}">|</tspan> input event</text>\n')
    out.append(f'<text x="{x0}" y="{H - 18}" font-family="{MONO}" font-size="11" fill="{c["muted"]}">time →</text>'
               f'<text x="{W - 24}" y="{H - 18}" text-anchor="end" font-family="{MONO}" font-size="11" '
               f'fill="{c["muted"]}">seed 7 · same scene, two ways to spend work</text>\n')
    span = x1 - x0 + 6
    out.append(f"<style>"
               f".tick{{opacity:.28;animation:tk {CYCLE}s linear infinite}}"
               f".cover,.head{{animation:sweep {CYCLE}s linear infinite}}"
               f"@keyframes tk{{0%{{opacity:1}}3%{{opacity:.28}}100%{{opacity:.28}}}}"
               f"@keyframes sweep{{0%{{transform:translateX(0)}}90%{{transform:translateX({span}px)}}100%{{transform:translateX({span}px)}}}}"
               f"@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}"
               f".tick{{opacity:.6}}.cover,.head{{display:none}}}}"
               f"</style>\n</svg>\n")
    return "".join(out)


# ---------------------------------------------------------------- Fig. 03 platform flow

def platform_flow(theme):
    c = THEMES[theme]
    W, H, CYCLE = 1280, 300, 6.0
    out = [svg_open(W, H, "From model to core",
                    "Conceptual block diagram. A model from a common framework is exported to the open NIR graph "
                    "format, OmniSDK brings it onto the MorphoNerva core, and OmniSim is the reference simulator the "
                    "core is checked against. Block level only; all parts are in development.")]
    out.append(frame(W, H, c, "FIG. 03 · FROM MODEL TO CORE", "CONCEPTUAL · BLOCK LEVEL · IN DEVELOPMENT"))
    bw, bh, y = 220, 92, 74
    boxes = [
        (40, "Your model", "common frameworks", c["muted"]),
        (350, "NIR graph", "open interchange format", c["accent"]),
        (660, "OmniSDK", "toolchain · in development", c["teal"]),
        (970, "MorphoNerva core", "FPGA first · in design", c["amber"]),
    ]
    for x, a, b, col in boxes:
        out.append(f'<rect x="{x}" y="{y}" width="{bw + 50 if x == 970 else bw}" height="{bh}" fill="{c["surface"]}" '
                   f'stroke="{c["strong"]}"/><rect x="{x}" y="{y}" width="4" height="{bh}" fill="{col}"/>'
                   f'<text x="{x + 20}" y="{y + 40}" font-family="{SERIF}" font-size="22" font-weight="500" '
                   f'fill="{c["text"]}">{a}</text><text x="{x + 20}" y="{y + 66}" font-family="{MONO}" '
                   f'font-size="11" fill="{c["muted"]}">{b}</text>\n')
    # Arrows between boxes, with event packets travelling along them.
    for i, (x, *_rest) in enumerate(boxes[:-1]):
        ax0, ax1, ay = x + bw + 8, boxes[i + 1][0] - 10, y + bh / 2
        out.append(f'<line x1="{ax0}" y1="{ay}" x2="{ax1}" y2="{ay}" stroke="{c["strong"]}" stroke-width="1.4"/>'
                   f'<path d="M{ax1},{ay - 6} L{ax1 + 9},{ay} L{ax1},{ay + 6} Z" fill="{c["strong"]}"/>')
        for p in range(2):
            out.append(f'<rect class="pk" x="{ax0}" y="{ay - 4}" width="8" height="8" fill="{c["hot"]}" '
                       f'style="--dx:{ax1 - ax0 - 8}px;animation-delay:{i * 0.9 + p * CYCLE / 2 - CYCLE:.2f}s"/>')
    out.append("\n")
    # OmniSim below, linked to SDK and core as the reference.
    sx, sy = 660, 206
    out.append(f'<rect x="{sx}" y="{sy}" width="{bw}" height="64" fill="{c["surface"]}" stroke="{c["strong"]}" '
               f'stroke-dasharray="4 3"/><rect x="{sx}" y="{sy}" width="4" height="64" fill="{c["violet"]}"/>'
               f'<text x="{sx + 20}" y="{sy + 30}" font-family="{SERIF}" font-size="20" font-weight="500" '
               f'fill="{c["text"]}">OmniSim</text><text x="{sx + 20}" y="{sy + 50}" font-family="{MONO}" '
               f'font-size="11" fill="{c["muted"]}">reference simulator</text>\n')
    out.append(f'<path class="ref" d="M{sx + bw},{sy + 32} H{1095} V{y + bh + 6}" fill="none" stroke="{c["violet"]}" '
               f'stroke-width="1.4" stroke-dasharray="6 5"/><text x="{1105}" y="{sy + 28}" font-family="{MONO}" '
               f'font-size="11" fill="{c["violet"]}">the core is checked</text><text x="{1105}" y="{sy + 44}" '
               f'font-family="{MONO}" font-size="11" fill="{c["violet"]}">against the reference</text>\n')
    out.append(f'<line x1="{sx + bw / 2}" y1="{y + bh}" x2="{sx + bw / 2}" y2="{sy}" stroke="{c["strong"]}" '
               f'stroke-width="1.2"/>\n')
    out.append(mark("p", 40, 208, 56, animated=True))
    out.append(f'<text x="108" y="236" font-family="{SERIF}" font-size="18" fill="{c["text"]}">Neuromorphic first,</text>'
               f'<text x="108" y="258" font-family="{SERIF}" font-size="18" fill="{c["text"]}">heterogeneous-ready.</text>\n')
    out.append(f"<style>{MARK_CSS}"
               f".pk{{opacity:0;animation:pk {CYCLE / 2}s linear infinite}}"
               f".ref{{animation:dash 2.4s linear infinite}}"
               f"@keyframes pk{{0%{{opacity:0;transform:translateX(0)}}8%{{opacity:1}}85%{{opacity:1}}100%{{opacity:0;transform:translateX(var(--dx))}}}}"
               f"@keyframes dash{{to{{stroke-dashoffset:-22}}}}"
               f"{REDUCED}</style>\n</svg>\n")
    return "".join(out)


# ---------------------------------------------------------------- Fig. 04 evidence ladder

def evidence_ladder(theme):
    c = THEMES[theme]
    W, H = 1280, 250
    stages = [("Simulation", "In progress", "Prototype 0 checked on", "synthetic tasks", 2),
              ("Verification", "In progress", "RTL compared against", "the reference model", 2),
              ("Synthesis", "Started", "early estimates only,", "not published", 1),
              ("Board measurement", "Next", "FPGA prototype", "planned", 0),
              ("Deployed silicon", "Goal", "custom silicon", "", 0)]
    out = [svg_open(W, H, "Where the core stands today",
                    "Five kinds of evidence, left to right: simulation (in progress), verification (in progress), "
                    "synthesis (started, early estimates not published), board measurement (next, FPGA prototype "
                    "planned) and deployed silicon (goal). Performance numbers are published only after measurement "
                    "on our own hardware.")]
    out.append(frame(W, H, c, "FIG. 04 · EVIDENCE LADDER", "STATUS · NO PERFORMANCE NUMBERS UNTIL MEASURED"))
    x0, dx, y = 120, 260, 96
    out.append(f'<line x1="{x0}" y1="{y}" x2="{x0 + 4 * dx}" y2="{y}" stroke="{c["border"]}" stroke-width="2"/>\n')
    out.append(f'<line class="prog" x1="{x0}" y1="{y}" x2="{x0 + 2 * dx}" y2="{y}" stroke="{c["teal"]}" '
               f'stroke-width="3" stroke-dasharray="{2 * dx}" stroke-dashoffset="0"/>\n')
    for i, (name, status, l1, l2, level) in enumerate(stages):
        x = x0 + i * dx
        col = c["teal"] if level == 2 else (c["amber"] if level == 1 else c["strong"])
        fill = col if level == 2 else c["bg"]
        out.append(f'<circle cx="{x}" cy="{y}" r="11" fill="{fill}" stroke="{col}" stroke-width="2.5"/>')
        if level == 1:
            out.append(f'<path d="M{x},{y - 11} A11 11 0 0 1 {x},{y + 11} Z" fill="{col}"/>')
            out.append(f'<circle class="now" cx="{x}" cy="{y}" r="11" fill="none" stroke="{col}" stroke-width="2"/>')
        out.append(f'<text x="{x}" y="{y + 44}" text-anchor="middle" font-family="{SERIF}" font-size="20" '
                   f'font-weight="500" fill="{c["text"]}">{name}</text>'
                   f'<text x="{x}" y="{y + 68}" text-anchor="middle" font-family="{MONO}" font-size="12" '
                   f'letter-spacing="1" fill="{col if level else c["muted"]}">{status.upper()}</text>'
                   f'<text x="{x}" y="{y + 92}" text-anchor="middle" font-family="{SANS}" font-size="13" '
                   f'fill="{c["muted"]}">{l1}</text>'
                   f'<text x="{x}" y="{y + 110}" text-anchor="middle" font-family="{SANS}" font-size="13" '
                   f'fill="{c["muted"]}">{l2}</text>\n')
    out.append(f'<text x="{W - 24}" y="{H - 22}" text-anchor="end" font-family="{MONO}" font-size="11" '
               f'fill="{c["muted"]}">each step is a different kind of evidence</text>\n')
    out.append(f"<style>.prog{{animation:grow 6s ease-out infinite}}"
               f".now{{transform-box:fill-box;transform-origin:center;animation:now 2.4s ease-out infinite}}"
               f"@keyframes grow{{0%{{stroke-dashoffset:{2 * dx}}}55%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:0}}}}"
               f"@keyframes now{{0%{{opacity:.9;transform:scale(1)}}100%{{opacity:0;transform:scale(2.4)}}}}"
               f"{REDUCED}</style>\n</svg>\n")
    return "".join(out)


# ---------------------------------------------------------------- footer mark

def mark_animated(theme):
    out = [svg_open(160, 160, "MorphoNerva Triskelion", "The MorphoNerva Triskelion mark; its orbits turn slowly.")]
    out.append(mark("m", 8, 8, 144))
    out.append(f"<style>{MARK_CSS}{REDUCED}</style>\n</svg>\n")
    return "".join(out)


def main():
    figures = {"hero": hero, "two-clocks": two_clocks, "platform-flow": platform_flow,
               "evidence-status": evidence_ladder, "mark-animated": mark_animated}
    for name, fn in figures.items():
        for theme in THEMES:
            path = ASSETS / f"{name}-{theme}.svg"
            path.write_text(fn(theme), encoding="utf-8", newline="\n")
            print(f"{path.relative_to(ROOT)}  {path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()

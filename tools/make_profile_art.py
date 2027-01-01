"""Generate the animated figures for the organization profile (website v3.2 identity).

Writes a light and a dark version of each figure into profile/assets/:

  hero-{light,dark}.svg            Fig. 01  event spikes flowing sensor -> chip -> output, with the
                                            Triskelion mark and the headline. Illustration, synthetic.
  frames-vs-events-{light,dark}.svg  Fig. 02  fixed-rate frames against sparse events.
  cards-{light,dark}.svg                    three capability cards.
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
    """Sensor -> chip -> output. Event spikes leave a synthetic sensor, cross to a tile array, and a
    result leaves only when something happened. Everything else stays dark."""
    c = THEMES[theme]
    W, H, CYCLE = 1280, 510, 7.0
    out = [svg_open(W, H, "MorphoNerva: compute that waits for change.",
                    "Animated illustration. A moving object triggers a few pixels of a sensor. Those event spikes "
                    "travel to a stylised tile array, only the tiles they reach light up, and a single output pulse "
                    "leaves. Between events everything is dark. Synthetic activity, not measured data. The "
                    "MorphoNerva Triskelion mark sits beside the headline.")]
    out.append(frame(W, H, c, "FIG. 01 · SENSOR → CHIP → OUTPUT", "ILLUSTRATION · SYNTHETIC · NOT MEASURED"))
    out.append(mark("h", 48, 52, 64))
    out.append(f'<text x="122" y="94" font-family="{SERIF}" font-size="28" font-weight="500" fill="{c["text"]}">MorphoNerva</text>\n')
    out.append(f'<text x="1232" y="94" text-anchor="end" font-family="{MONO}" font-size="12.5" letter-spacing="1.6" '
               f'fill="{c["amber"]}">NEUROMORPHIC COMPUTING · PROTOTYPE 0</text>\n')
    out.append(f'<text x="48" y="178" font-family="{SERIF}" font-size="60" font-weight="500" fill="{c["text"]}">'
               f'Compute that waits for change.</text>\n')
    out.append(f'<text font-family="{SANS}" font-size="17" fill="{c["muted"]}">'
               f'<tspan x="50" y="212">A neuromorphic processor core and the software to program it, for always-on sensing '
               f'where power, heat and bandwidth are the limits.</tspan></text>\n')

    top, bot = 250, 462
    out.append(f'<line x1="48" y1="232" x2="1232" y2="232" stroke="{c["border"]}"/>\n')
    for x, label in ((48, "1 · SENSE"), (520, "2 · COMPUTE"), (992, "3 · ACT")):
        out.append(f'<text x="{x}" y="{top - 2}" font-family="{MONO}" font-size="11" letter-spacing="1.4" '
                   f'fill="{c["muted"]}">{label}</text>\n')
    top += 28

    # Sensor: 14 x 7 pixel grid with four short bursts of events.
    sx0, sy0, ps, pg = 48, top, 17, 3
    cols, rows = 14, 7
    pix = lambda i, j: (sx0 + i * (ps + pg), sy0 + j * (ps + pg))
    out.append(f'<g fill="{c["tile"]}" stroke="{c["tile_edge"]}" stroke-width="0.7">'
               + "".join(f'<rect x="{pix(i, j)[0]}" y="{pix(i, j)[1]}" width="{ps}" height="{ps}"/>'
                         for j in range(rows) for i in range(cols)) + "</g>\n")
    bursts = [(0.3, [(1, 5), (2, 4), (3, 4)]), (1.7, [(5, 3), (6, 3), (6, 2)]),
              (3.6, [(9, 2), (10, 1), (10, 2), (11, 1)]), (5.2, [(12, 4), (12, 3)])]
    lit_px, packets, tile_hits, outs = [], [], [], []
    lanes = [top + 36, top + 76, top + 116]
    for b, (t0, cells) in enumerate(bursts):
        for n, (i, j) in enumerate(cells):
            lit_px.append((i, j, t0 + n * 0.08))
        for n in range(len(cells)):
            packets.append((lanes[(b + n) % 3], t0 + 0.1 + n * 0.12))
        tile_hits.append((b, t0 + 1.15))
        outs.append(t0 + 1.9)
    out.append(f'<g class="px" fill="{c["hot"]}" stroke="{c["hot_edge"]}" stroke-width="0.7">'
               + "".join(f'<rect x="{pix(i, j)[0]}" y="{pix(i, j)[1]}" width="{ps}" height="{ps}" '
                         f'style="animation-delay:{t - CYCLE:.2f}s"/>' for i, j, t in lit_px) + "</g>\n")
    sw = cols * (ps + pg) - pg
    out.append(f'<text x="{sx0}" y="{bot + 14}" font-family="{MONO}" font-size="11" fill="{c["muted"]}">'
               f'only pixels that see change send a spike</text>\n')

    # Chip: 12 x 6 tile array; hit tiles light after the packets arrive.
    cx0, cy0, ts, tg = 520, top, 24, 4
    ccols, crows = 12, 6
    til = lambda i, j: (cx0 + i * (ts + tg), cy0 + j * (ts + tg))
    cw = ccols * (ts + tg) - tg
    chp = 14
    out.append(f'<rect x="{cx0 - chp}" y="{cy0 - chp}" width="{cw + 2 * chp}" height="{crows * (ts + tg) - tg + 2 * chp}" '
               f'fill="{c["surface"]}" stroke="{c["strong"]}"/>\n')
    out.append(f'<g fill="{c["tile"]}" stroke="{c["tile_edge"]}" stroke-width="0.7">'
               + "".join(f'<rect x="{til(i, j)[0]}" y="{til(i, j)[1]}" width="{ts}" height="{ts}"/>'
                         for j in range(crows) for i in range(ccols)) + "</g>\n")
    hit_sets = [[(1, 4), (2, 4), (2, 3)], [(4, 2), (5, 2), (5, 1), (6, 2)],
                [(7, 1), (8, 1), (8, 2), (9, 1), (8, 0)], [(10, 3), (10, 4), (11, 3)]]
    flashes = []
    for (b, t), cells in zip(tile_hits, hit_sets):
        for n, (i, j) in enumerate(cells):
            flashes.append((i, j, t + n * 0.1))
    out.append(f'<g class="tl" fill="{c["hot"]}" stroke="{c["hot_edge"]}" stroke-width="0.7">'
               + "".join(f'<rect x="{til(i, j)[0]}" y="{til(i, j)[1]}" width="{ts}" height="{ts}" '
                         f'style="animation-delay:{t - CYCLE:.2f}s"/>' for i, j, t in flashes) + "</g>\n")
    out.append(f'<text x="{cx0 - chp}" y="{bot + 14}" font-family="{MONO}" font-size="11" fill="{c["muted"]}">'
               f'only tiles that receive a spike do work</text>\n')

    # Spike packets sensor -> chip.
    lx0, lx1 = sx0 + sw + 22, cx0 - chp - 10
    for y in lanes:
        out.append(f'<line x1="{lx0}" y1="{y}" x2="{lx1}" y2="{y}" stroke="{c["border"]}" stroke-dasharray="2 5"/>')
    out.append("\n")
    out.append("".join(f'<rect class="pk" x="{lx0}" y="{y - 4}" width="12" height="8" rx="2" fill="{c["hot"]}" '
                       f'style="--dx:{lx1 - lx0 - 12}px;animation-delay:{t - CYCLE:.2f}s"/>' for y, t in packets) + "\n")

    # Output panel: quiet baseline, one result pulse per burst.
    ox0, ox1 = 992, 1232
    oy = top + 78
    out.append(f'<rect x="{ox0}" y="{top - 14}" width="{ox1 - ox0}" height="{crows * (ts + tg) - tg + 28}" '
               f'fill="{c["surface"]}" stroke="{c["strong"]}"/>\n')
    out.append(f'<line x1="{ox0 + 16}" y1="{oy + 36}" x2="{ox1 - 16}" y2="{oy + 36}" stroke="{c["strong"]}" stroke-width="1.4"/>\n')
    olx0, olx1 = cx0 + cw + chp + 12, ox0 - 12
    out.append(f'<line x1="{olx0}" y1="{oy}" x2="{olx1}" y2="{oy}" stroke="{c["border"]}" stroke-dasharray="2 5"/>\n')
    out.append("".join(f'<rect class="pk" x="{olx0}" y="{oy - 4}" width="12" height="8" rx="2" fill="{c["cool"]}" '
                       f'style="--dx:{olx1 - olx0 - 12}px;animation-delay:{t - 0.5 - CYCLE:.2f}s"/>' for t in outs) + "\n")
    out.append(f'<g class="pl" fill="none" stroke="{c["cool"]}" stroke-width="2.4" stroke-linejoin="round">'
               + "".join(f'<path d="M{ox0 + 46},{oy + 36} l8,-44 l8,44" style="animation-delay:{t - CYCLE:.2f}s"/>'
                         for t in outs) + "</g>\n")
    out.append(f'<text x="{ox0}" y="{bot + 14}" font-family="{MONO}" font-size="11" fill="{c["muted"]}">'
               f'a result leaves, then quiet again</text>\n')

    # Reduced-motion frame: one burst in flight.
    still_px = [(i, j) for i, j, _ in lit_px[3:6]]
    still_tl = [(i, j) for i, j, _ in flashes[3:7]]
    out.append(f'<g class="still" fill="{c["hot"]}" stroke="{c["hot_edge"]}" stroke-width="0.7">'
               + "".join(f'<rect x="{pix(i, j)[0]}" y="{pix(i, j)[1]}" width="{ps}" height="{ps}"/>' for i, j in still_px)
               + "".join(f'<rect x="{til(i, j)[0]}" y="{til(i, j)[1]}" width="{ts}" height="{ts}"/>' for i, j in still_tl)
               + "</g>\n")
    out.append(f'<path class="still" d="M{ox0 + 46},{oy + 36} l8,-44 l8,44" fill="none" stroke="{c["cool"]}" stroke-width="2.4"/>\n')

    out.append(f"<style>{MARK_CSS}"
               f".px rect,.tl rect{{opacity:0;animation:flash {CYCLE}s linear infinite}}"
               f".pk{{opacity:0;animation:pk {CYCLE}s linear infinite}}"
               f".pl path{{opacity:0;animation:pulse {CYCLE}s linear infinite}}"
               f".still{{display:none}}"
               f"@keyframes flash{{0%{{opacity:1}}4%{{opacity:.9}}12%{{opacity:0}}100%{{opacity:0}}}}"
               f"@keyframes pk{{0%{{opacity:0;transform:translateX(0)}}1%{{opacity:1}}10%{{opacity:1;transform:translateX(var(--dx))}}11%{{opacity:0;transform:translateX(var(--dx))}}100%{{opacity:0}}}}"
               f"@keyframes pulse{{0%{{opacity:1}}6%{{opacity:1}}16%{{opacity:0}}100%{{opacity:0}}}}"
               f"@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}.still{{display:inline}}}}"
               f"</style>\n</svg>\n")
    return "".join(out)


# ---------------------------------------------------------------- Fig. 02 frames vs events

def frames_vs_events(theme):
    """Left: a frame sensor reads every pixel every tick. Right: an event sensor sends only changes."""
    c = THEMES[theme]
    W, H, CYCLE = 1280, 364, 6.0
    out = [svg_open(W, H, "Frames versus events",
                    "Animated illustration. A frame-based sensor sends every pixel on every tick, so its whole "
                    "grid blinks at a fixed rate. An event-based sensor sends a spike only for the few pixels "
                    "where something moved, so most of its grid stays dark. Synthetic activity, not measured data.")]
    out.append(frame(W, H, c, "FIG. 02 · FRAMES VS EVENTS", "ILLUSTRATION · SYNTHETIC · NOT MEASURED"))
    cols, rows, ps, pg = 16, 8, 20, 4
    rng = random.Random(11)
    for px0, head, sub in ((48, "Fixed-rate frames", "every pixel, every tick"),
                           (680, "Events", "only pixels that changed")):
        out.append(f'<text x="{px0}" y="68" font-family="{SERIF}" font-size="24" font-weight="500" fill="{c["text"]}">{head}</text>'
                   f'<text x="{px0}" y="90" font-family="{MONO}" font-size="11.5" fill="{c["muted"]}">{sub}</text>\n')
    gy = 112
    cell = lambda x0, i, j: (x0 + i * (ps + pg), gy + j * (ps + pg))
    gw, gh = cols * (ps + pg) - pg, rows * (ps + pg) - pg
    for x0 in (48, 680):
        out.append(f'<g fill="{c["tile"]}" stroke="{c["tile_edge"]}" stroke-width="0.7">'
                   + "".join(f'<rect x="{cell(x0, i, j)[0]}" y="{cell(x0, i, j)[1]}" width="{ps}" height="{ps}"/>'
                             for j in range(rows) for i in range(cols)) + "</g>\n")
    out.append(f'<g class="fr" fill="{c["strong"]}">'
               + "".join(f'<rect x="48" y="{gy}" width="{gw}" height="{gh}" style="animation-delay:{k * CYCLE / 4 - CYCLE:.2f}s"/>'
                         for k in range(4)) + "</g>\n")
    ev = []
    for k in range(12):
        for j in rng.sample(range(2, 6), 2):
            ev.append((2 + k, j, k * CYCLE / 12))
    out.append(f'<g class="ev" fill="{c["hot"]}" stroke="{c["hot_edge"]}" stroke-width="0.7">'
               + "".join(f'<rect x="{cell(680, i, j)[0]}" y="{cell(680, i, j)[1]}" width="{ps}" height="{ps}" '
                         f'style="animation-delay:{t - CYCLE:.2f}s"/>' for i, j, t in ev) + "</g>\n")
    out.append(f'<text x="48" y="{gy + gh + 34}" font-family="{SANS}" font-size="14" fill="{c["muted"]}">'
               f'Work scales with the size of the sensor, whatever happens.</text>'
               f'<text x="680" y="{gy + gh + 34}" font-family="{SANS}" font-size="14" fill="{c["muted"]}">'
               f'Work scales with how much changes.</text>\n')
    out.append(f'<g class="still" fill="{c["strong"]}" opacity="0.55"><rect x="48" y="{gy}" width="{gw}" height="{gh}"/></g>'
               f'<g class="still" fill="{c["hot"]}">'
               + "".join(f'<rect x="{cell(680, i, j)[0]}" y="{cell(680, i, j)[1]}" width="{ps}" height="{ps}"/>' for i, j, _ in ev[8:12])
               + "</g>\n")
    out.append(f"<style>.fr rect{{opacity:0;animation:blink {CYCLE}s steps(1,end) infinite}}"
               f".ev rect{{opacity:0;animation:flash {CYCLE}s linear infinite}}.still{{display:none}}"
               f"@keyframes blink{{0%{{opacity:.55}}8%{{opacity:.55}}9%{{opacity:0}}100%{{opacity:0}}}}"
               f"@keyframes flash{{0%{{opacity:1}}6%{{opacity:.9}}20%{{opacity:0}}100%{{opacity:0}}}}"
               f"@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}.still{{display:inline}}}}"
               f"</style>\n</svg>\n")
    return "".join(out)


# ---------------------------------------------------------------- Capability cards

def cards(theme):
    c = THEMES[theme]
    W, H = 1280, 250
    out = [svg_open(W, H, "Three things we build",
                    "Three cards. An event-driven core that works only on change; OmniSim, a reference simulator "
                    "the hardware is checked against; and OmniSDK, tools that bring a model from common frameworks "
                    "through the open NIR format onto the core. All in development.")]
    out.append(frame(W, H, c, "FIG. 04 · WHAT WE BUILD", "CONCEPTUAL · IN DEVELOPMENT"))
    data = [("Event-driven core", "Works when inputs change, idles when they do not. FPGA first, custom silicon as the goal.", c["amber"], "IN DESIGN"),
            ("Reference simulator", "OmniSim: the model our hardware is checked against, step by step.", c["violet"], "IN DEVELOPMENT"),
            ("Open toolchain", "OmniSDK: from common frameworks through the open NIR format onto the core.", c["teal"], "IN DEVELOPMENT")]
    cw, gap, y0, ch = 380, 22, 56, 164
    for n, (title, body, col, status) in enumerate(data):
        x = 48 + n * (cw + gap)
        out.append(f'<rect x="{x}" y="{y0}" width="{cw}" height="{ch}" fill="{c["surface"]}" stroke="{c["strong"]}"/>'
                   f'<rect class="bar" x="{x}" y="{y0}" width="{cw}" height="4" fill="{col}" style="animation-delay:{n * 1.3:.1f}s"/>'
                   f'<text x="{x + 20}" y="{y0 + 44}" font-family="{SERIF}" font-size="25" font-weight="500" fill="{c["text"]}">{title}</text>')
        lines, cur = [], ""
        for w in body.split():
            if len(cur) + len(w) > 40:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        out.append(f'<text font-family="{SANS}" font-size="15" fill="{c["muted"]}">'
                   + "".join(f'<tspan x="{x + 20}" y="{y0 + 76 + 22 * k}">{esc(ln)}</tspan>' for k, ln in enumerate(lines)) + "</text>")
        out.append(f'<text x="{x + 20}" y="{y0 + ch - 18}" font-family="{MONO}" font-size="11" letter-spacing="1.4" fill="{col}">{status}</text>\n')
    out.append("<style>.bar{animation:sweep 6s ease-in-out infinite}"
               "@keyframes sweep{0%,100%{opacity:.45}50%{opacity:1}}"
               "@media (prefers-reduced-motion: reduce){*{animation:none!important}}</style>\n</svg>\n")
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
    out.append(frame(W, H, c, "FIG. 03 · ONE NEURON, TWO CLOCKS", "ILLUSTRATION · TEXTBOOK LIF · SYNTHETIC INPUT"))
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
    out.append(frame(W, H, c, "FIG. 05 · FROM MODEL TO CORE", "CONCEPTUAL · BLOCK LEVEL · IN DEVELOPMENT"))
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
              ("Synthesis", "Complete", "timing met, not published", "as numbers", 2),
              ("Board measurement", "Measured", "on the FPGA prototype,", "Dec 2026", 2),
              ("Deployed silicon", "Goal", "custom silicon", "", 0)]
    out = [svg_open(W, H, "Where the core stands today",
                    "Five kinds of evidence, left to right: simulation (in progress), verification (in progress), "
                    "synthesis (complete, timing met, not published as numbers), board measurement (measured on "
                    "the FPGA prototype, Dec 2026) and deployed silicon (goal). Performance numbers are published "
                    "only after measurement on our own hardware.")]
    out.append(frame(W, H, c, "FIG. 06 · EVIDENCE LADDER", "STATUS · PUBLISHED ONLY AFTER MEASUREMENT ON OUR HARDWARE"))
    x0, dx, y = 120, 260, 96
    out.append(f'<line x1="{x0}" y1="{y}" x2="{x0 + 4 * dx}" y2="{y}" stroke="{c["border"]}" stroke-width="2"/>\n')
    now = max(i for i, (_, _, _, _, level) in enumerate(stages) if level >= 1)
    out.append(f'<line class="prog" x1="{x0}" y1="{y}" x2="{x0 + now * dx}" y2="{y}" stroke="{c["teal"]}" '
               f'stroke-width="3" stroke-dasharray="{now * dx}" stroke-dashoffset="0"/>')
    for i, (name, status, l1, l2, level) in enumerate(stages):
        x = x0 + i * dx
        col = c["teal"] if level == 2 else (c["amber"] if level == 1 else c["strong"])
        fill = col if level == 2 else c["bg"]
        out.append(f'<circle cx="{x}" cy="{y}" r="11" fill="{fill}" stroke="{col}" stroke-width="2.5"/>')
        if i == now:
            out.append(f'<path d="M{x},{y - 11} A11 11 0 0 1 {x},{y + 11} Z" fill="{col}"/>')
            out.append(f'<circle class="now" cx="{x}" cy="{y}" r="11" fill="none" stroke="{c["text"]}" stroke-width="2"/>')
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
               f"@keyframes grow{{0%{{stroke-dashoffset:{now * dx}}}55%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:0}}}}"""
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
    figures = {"hero": hero, "frames-vs-events": frames_vs_events, "cards": cards, "two-clocks": two_clocks, "platform-flow": platform_flow,
               "evidence-status": evidence_ladder, "mark-animated": mark_animated}
    for name, fn in figures.items():
        for theme in THEMES:
            path = ASSETS / f"{name}-{theme}.svg"
            path.write_text(fn(theme), encoding="utf-8", newline="\n")
            print(f"{path.relative_to(ROOT)}  {path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()

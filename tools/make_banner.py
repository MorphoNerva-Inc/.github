"""Generate profile/assets/banner-animated.svg: an in-house animated banner.

Sensor events (amber) travel into a grid of spiking neurons (teal) that flash
when an event arrives. Decorative illustration of a public concept; no data.
Fixed seed, CSS animation only, honours prefers-reduced-motion.
Run from the repo root: python tools/make_banner.py
"""
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "profile" / "assets" / "banner-animated.svg"
W, H, CYCLE = 1280, 320, 6.0
INK, INK2, TEAL, AMBER, TEXT, MUTED = "#0b1020", "#131b30", "#4fc7cc", "#f29a38", "#eef1f5", "#aab4c4"
SERIF = "'Iowan Old Style','Palatino Linotype',Palatino,Georgia,serif"
SANS = "'Segoe UI',-apple-system,Helvetica,Arial,sans-serif"

rng = random.Random(11)
cols, rows = 6, 4
gx0, gy0, dx, dy = 900, 70, 62, 60
neurons = [(gx0 + c * dx + (dy // 3 if r % 2 else 0), gy0 + r * dy) for r in range(rows) for c in range(cols)]
edges = [(a, b) for a in range(len(neurons)) for b in range(len(neurons))
         if a < b and abs(neurons[a][0] - neurons[b][0]) <= dx + 25 and abs(neurons[a][1] - neurons[b][1]) <= dy + 5
         and rng.random() < 0.55]

# Events: source y on the sensor line, target neuron, start phase in the cycle.
events = []
for k in range(7):
    t = rng.randrange(len(neurons))
    events.append((rng.randint(80, 250), t, round(k * CYCLE / 7 + rng.uniform(0, 0.3), 2)))

css = [f"""
.ev{{opacity:0}} .nf{{opacity:0}}
@keyframes travel{{0%{{opacity:0;transform:translate(0,0)}}4%{{opacity:1}}30%{{opacity:1;transform:translate(var(--tx),var(--ty))}}32%{{opacity:0;transform:translate(var(--tx),var(--ty))}}100%{{opacity:0;transform:translate(var(--tx),var(--ty))}}}}
@keyframes flash{{0%,29%{{opacity:0}}32%{{opacity:1}}50%{{opacity:0}}100%{{opacity:0}}}}
@keyframes blink{{0%,100%{{opacity:.35}}50%{{opacity:.8}}}}
.ev{{animation:travel {CYCLE}s linear infinite}}
.nf{{animation:flash {CYCLE}s ease-out infinite}}
.cursor{{animation:blink 2.4s ease-in-out infinite}}
@media (prefers-reduced-motion: reduce){{.ev,.nf,.cursor{{animation:none}} .nf.still{{opacity:1}}}}
"""]
body = []
for a, b in edges:
    (x1, y1), (x2, y2) = neurons[a], neurons[b]
    body.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{TEAL}" stroke-opacity=".14" stroke-width="1.2"/>')
for x, y in neurons:
    body.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{INK}" stroke="{TEAL}" stroke-opacity=".55" stroke-width="1.6"/>')
# Sensor trace: a mostly quiet line with a few bumps where events start.
sx = 700
pts = []
for y in range(60, 271, 3):
    bump = any(abs(y - ey) < 6 for ey, _, _ in events)
    pts.append(f"{sx + (rng.uniform(-9, 9) if bump else rng.uniform(-1.2, 1.2)):.1f},{y}")
body.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{MUTED}" stroke-opacity=".55" stroke-width="1.4"/>')
body.append(f'<text x="{sx}" y="292" text-anchor="middle" font-family="{SANS}" font-size="12" fill="{MUTED}" fill-opacity=".8">sensor</text>')
body.append(f'<text x="{gx0 + 2.6 * dx}" y="292" text-anchor="middle" font-family="{SANS}" font-size="12" fill="{MUTED}" fill-opacity=".8">spiking neurons</text>')
for i, (ey, t, phase) in enumerate(events):
    nx, ny = neurons[t]
    still = " still" if i < 3 else ""
    body.append(f'<circle class="nf{still}" style="animation-delay:{phase}s" cx="{nx}" cy="{ny}" r="11" fill="{TEAL}" fill-opacity=".9"/>')
    body.append(f'<circle class="ev" style="animation-delay:{phase}s;--tx:{nx - sx}px;--ty:{ny - ey}px" cx="{sx}" cy="{ey}" r="4.5" fill="{AMBER}"/>')

text = [
    f'<text x="64" y="132" font-family="{SERIF}" font-size="66" font-weight="700" fill="{TEXT}">MorphoNerva</text>',
    f'<rect x="66" y="152" width="300" height="3" rx="1.5" fill="{TEAL}"/>',
    f'<rect class="cursor" x="370" y="152" width="40" height="3" rx="1.5" fill="{AMBER}"/>',
    f'<text x="64" y="200" font-family="{SERIF}" font-size="28" fill="{TEXT}">Computing that wakes up</text>',
    f'<text x="64" y="236" font-family="{SERIF}" font-size="28" fill="{TEXT}">when the world changes.</text>',
    f'<text x="64" y="276" font-family="{SANS}" font-size="16" fill="{MUTED}">Neuromorphic chips and software for always-on sensing at the edge</text>',
]
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
       f'aria-label="MorphoNerva. Computing that wakes up when the world changes. Animation: sensor events flow into a grid of spiking neurons, which light up only when an event arrives.">'
       f'<title>MorphoNerva</title><style>{"".join(css)}</style>'
       f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset="1" stop-color="{INK2}"/></linearGradient></defs>'
       f'<rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/>' + "".join(body) + "".join(text) + "</svg>\n")
OUT.write_text(svg, encoding="utf-8")
print("wrote", OUT, len(svg), "bytes")

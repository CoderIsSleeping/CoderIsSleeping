"""Generate the animated "binary tree" hero banner.

A fractal tree built from 0/1 glyphs: every branch sways around its own base
(so the motion compounds toward the tips), pulses of data travel up from the
roots into the canopy, and bit-leaves keep falling and drifting in the wind.

usage: python scripts/binary_tree.py assets/binary-tree.svg
"""
import math
import random
import sys

W, H = 1200, 440
ROOT_X, ROOT_Y = 905, 410
TRUNK_LEN = 94
MAX_DEPTH = 7
FONT = "'JetBrains Mono','Fira Code',Consolas,'Courier New',monospace"
LEAF_COLORS = ["#4ade80", "#22d3ee", "#a78bfa", "#fbbf24", "#f472b6", "#34d399"]
FALL_COLORS = ["#fbbf24", "#f97316", "#f472b6", "#4ade80", "#22d3ee", "#a78bfa"]

rng = random.Random(1892)
tips = []
glyph_count = 0


def bit():
    return rng.choice("01")


def branch(x, y, angle, length, depth, dist):
    """Return SVG for this branch (as a swaying group) and its children."""
    global glyph_count
    x2 = x + math.sin(angle) * length
    y2 = y - math.cos(angle) * length
    size = max(8.0, 17 * 0.86 ** depth)
    thickness = 44 * 0.58 ** depth
    columns = max(1, round(thickness / (size * 0.62)))
    steps = max(2, int(length / (size * 0.82)))
    nx, ny = math.cos(angle), math.sin(angle)  # perpendicular to branch

    glyphs = []
    for s in range(steps):
        t = s / steps
        for c in range(columns):
            off = (c - (columns - 1) / 2) * size * 0.62 * (1 - 0.35 * t)
            gx = x + (x2 - x) * t + nx * off
            gy = y + (y2 - y) * t + ny * off
            delay = (dist + length * t) * 0.006
            glyphs.append(f'<text x="{gx:.1f}" y="{gy:.1f}" font-size="{size:.1f}" '
                          f'style="animation-delay:{delay:.2f}s">{bit()}</text>')
            glyph_count += 1

    children = ""
    if depth < MAX_DEPTH:
        spread = rng.uniform(0.22, 0.34) if depth < 2 else rng.uniform(0.34, 0.6)
        tilt = rng.uniform(-0.14, 0.14) if depth else rng.uniform(-0.04, 0.04)
        for direction in (-1, 1):
            child_len = length * rng.uniform(0.64, 0.8)
            children += branch(x2, y2, angle + direction * spread + tilt, child_len, depth + 1, dist + length)
        if 2 <= depth <= 5 and rng.random() < 0.18:  # occasional third shoot for a fuller crown
            children += branch(x2, y2, angle + tilt * 3, length * 0.6, depth + 1, dist + length)
    else:
        tips.append((x2, y2, dist + length))

    amp = 0.6 + depth * 0.35
    dur = rng.uniform(5, 8)
    phase = -rng.uniform(0, dur)
    sway = (f'style="transform-origin:{x:.1f}px {y:.1f}px;--a:{amp:.2f}deg;'
            f'animation-duration:{dur:.2f}s;animation-delay:{phase:.2f}s"')
    cls = "bark" if depth < 4 else "twig"
    return f'<g class="sway" {sway}><g class="{cls}">{"".join(glyphs)}</g>{children}</g>'


def canopy():
    """Glowing leaf glyphs clustered around branch tips."""
    out = []
    for x, y, dist in tips:
        for _ in range(rng.randint(4, 7)):
            lx, ly = x + rng.gauss(0, 12), y + rng.gauss(0, 10)
            color = rng.choice(LEAF_COLORS[:3]) if rng.random() < 0.75 else rng.choice(LEAF_COLORS)
            out.append(f'<text class="leaf" x="{lx:.1f}" y="{ly:.1f}" fill="{color}" font-size="{rng.uniform(8, 12):.1f}" '
                       f'style="animation-delay:{-rng.uniform(0, 4):.2f}s;animation-duration:{rng.uniform(2.5, 5):.2f}s">{bit()}</text>')
    return "".join(out)


def falling_leaves(count=46):
    out = []
    for _ in range(count):
        x, y, _ = rng.choice(tips)
        fall = ROOT_Y + 14 - y
        dur = rng.uniform(7, 13)
        delay = -rng.uniform(0, dur)
        drift = rng.uniform(40, 140)
        wobble = rng.uniform(2.2, 3.8)
        color = rng.choice(FALL_COLORS)
        glyph = rng.choice("0101010110") if rng.random() < 0.9 else rng.choice(["{}", "&lt;/&gt;", ";"])
        out.append(
            f'<g class="fall" style="--fy:{fall:.0f}px;--fx:{drift:.0f}px;animation-duration:{dur:.2f}s;animation-delay:{delay:.2f}s">'
            f'<g class="wob" style="animation-duration:{wobble:.2f}s;animation-delay:{delay:.2f}s">'
            f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{rng.uniform(10, 14):.1f}">{glyph}</text></g></g>')
    return "".join(out)


def ground():
    out = []
    for i in range(70):
        gx = 600 + i * 9 + rng.uniform(-2, 2)
        if abs(gx - ROOT_X) > 290:
            continue
        gy = ROOT_Y + 8 + rng.uniform(0, 10)
        op = max(0.12, 0.55 - abs(gx - ROOT_X) / 600)
        out.append(f'<text x="{gx:.1f}" y="{gy:.1f}" font-size="9" fill="#475569" opacity="{op:.2f}">{bit()}</text>')
    return "".join(out)


def rain():
    """Faint columns of bits drifting down behind the text, for depth."""
    out = []
    for i in range(16):
        x = 30 + i * 37 + rng.uniform(-6, 6)
        dur = rng.uniform(9, 16)
        col = "".join(f'<tspan x="{x:.0f}" dy="16">{bit()}</tspan>' for _ in range(10))
        out.append(f'<text class="rain" y="-170" style="animation-duration:{dur:.1f}s;animation-delay:{-rng.uniform(0, dur):.1f}s">{col}</text>')
    return "".join(out)


def build():
    tree = branch(ROOT_X, ROOT_Y, 0, TRUNK_LEN, 0, 0)
    leaves = canopy()
    falling = falling_leaves()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Adnan Adil — a tree drawn in binary, swaying with falling bit-leaves">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#070b16"/><stop offset="1" stop-color="#0d1430"/>
    </linearGradient>
    <radialGradient id="halo" cx="{ROOT_X / W:.3f}" cy=".42" r=".38">
      <stop offset="0" stop-color="#22d3ee" stop-opacity=".16"><animate attributeName="stop-opacity" values=".1;.2;.1" dur="6s" repeatCount="indefinite"/></stop>
      <stop offset="1" stop-color="#22d3ee" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="nameGrad" x1="0" x2="1">
      <stop offset="0" stop-color="#4ade80"/><stop offset=".5" stop-color="#22d3ee"/><stop offset="1" stop-color="#a78bfa"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0;-1 0" dur="8s" repeatCount="indefinite"/>
    </linearGradient>
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>
    <style>
      text {{ font-family: {FONT}; }}
      .sway {{ animation: sway ease-in-out infinite alternate; }}
      .bark text {{ fill: #c08457; animation: flow 3.2s linear infinite; }}
      .twig text {{ fill: #86efac; animation: flow 3.2s linear infinite; }}
      .leaf {{ animation: twinkle ease-in-out infinite alternate; }}
      .fall {{ animation: fall linear infinite; }}
      .wob {{ animation: wobble ease-in-out infinite alternate; transform-box: fill-box; transform-origin: center; }}
      .rain {{ font-size: 12px; fill: #15253f; animation: rain linear infinite; }}
      .hello {{ font: 600 22px 'Segoe UI', Ubuntu, Arial, sans-serif; fill: #86efac; }}
      .name {{ font: 800 76px 'Segoe UI', Ubuntu, Arial, sans-serif; fill: url(#nameGrad); }}
      .role {{ font: 15px {FONT}; fill: #94a3b8; }}
      .role .hi {{ fill: #e2e8f0; font-weight: 600; }}
      .cursor {{ animation: blink 1s step-end infinite; }}
      .in {{ opacity: 0; animation: rise .8s ease-out forwards; }}
      @keyframes sway {{ from {{ transform: rotate(calc(var(--a) * -1)); }} to {{ transform: rotate(var(--a)); }} }}
      @keyframes flow {{ 0%, 70%, 100% {{ opacity: .55; }} 80% {{ opacity: 1; fill: #e0f2fe; }} }}
      @keyframes twinkle {{ from {{ opacity: .35; }} to {{ opacity: 1; }} }}
      @keyframes fall {{
        0% {{ transform: translate(0, 0); opacity: 0; }}
        6% {{ opacity: 1; }}
        85% {{ opacity: .9; }}
        100% {{ transform: translate(var(--fx), var(--fy)); opacity: 0; }}
      }}
      @keyframes wobble {{ from {{ transform: translateX(-9px) rotate(-35deg); }} to {{ transform: translateX(9px) rotate(35deg); }} }}
      @keyframes rain {{ from {{ transform: translateY(0); }} to {{ transform: translateY(640px); }} }}
      @keyframes blink {{ 50% {{ opacity: 0; }} }}
      @keyframes rise {{ from {{ opacity: 0; transform: translateY(12px); }} to {{ opacity: 1; transform: none; }} }}
      @media (prefers-reduced-motion: reduce) {{
        * {{ animation: none !important; }} .in {{ opacity: 1; }} .fall {{ display: none; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    {rain()}
    <rect width="{W}" height="{H}" fill="url(#halo)"/>

    <text class="hello in" x="64" y="150" style="animation-delay:.2s">// hi there, i'm</text>
    <text class="name in" x="58" y="230" style="animation-delay:.5s">Adnan Adil</text>
    <text class="role in" x="64" y="276" style="animation-delay:.9s"><tspan class="hi">backend engineer</tspan> · genai &amp; llm systems</text>
    <text class="role in" x="64" y="302" style="animation-delay:1.2s">🏆 <tspan class="hi">SIH 2025 national winner</tspan> · leetcode knight</text>
    <g class="in" style="animation-delay:1.5s">
      <text class="role" x="64" y="346" style="fill:#4ade80">$ git commit -m "keep growing"</text>
      <rect class="cursor" x="362" y="333" width="9" height="17" fill="#4ade80"/>
    </g>

    <g>{tree}</g>
    <g filter="url(#glow)">{leaves}</g>
    {ground()}
    <g filter="url(#glow)">{falling}</g>
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="#ffffff" stroke-opacity=".08"/>
</svg>
'''


if __name__ == "__main__":
    out = sys.argv[1]
    svg = build()
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"wrote {out}: {len(svg) // 1024} KB, {glyph_count} branch glyphs, {len(tips)} tips")

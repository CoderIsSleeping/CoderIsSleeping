"""Generate the flipping copper ID card used for the "About Me" section.

The front carries the photo and identity fields; the back holds the dossier
and an engraved circuit-tree whose traces carry travelling light pulses.
The flip is a scaleX squash (SVG has no reliable 3D in <img>), with a lift
and a moving sheen to sell the depth.

usage: python scripts/id_card.py <avatar.jpg> assets/id-card.svg
"""
import base64
import random
import sys

W, H = 900, 470
CW, CH = 620, 380
CX, CY = (W - CW) / 2, 40
MID_X = CX + CW / 2
CYCLE = 16
MONO = "'JetBrains Mono','Fira Code',Consolas,'Courier New',monospace"
SANS = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"

rng = random.Random(103)


def engraved(x, y, text, size, weight=700, family=SANS, anchor="start", spacing=0, color="#3a1f10"):
    """Text stamped into metal: a light highlight under a dark cut."""
    common = (f'x="{{x}}" y="{{y}}" font-size="{size}" font-weight="{weight}" font-family="{family}" '
              f'text-anchor="{anchor}" letter-spacing="{spacing}"')
    hi = common.format(x=x + 0.8, y=y + 0.9)
    lo = common.format(x=x, y=y)
    return (f'<text {hi} fill="#ffe2bf" fill-opacity=".55">{text}</text>'
            f'<text {lo} fill="{color}">{text}</text>')


def barcode(x, y, width, height):
    bars, cursor = [], x
    while cursor < x + width:
        w = rng.choice([1, 1, 2, 3])
        if rng.random() < 0.62:
            bars.append(f'<rect x="{cursor:.0f}" y="{y}" width="{w}" height="{height}"/>')
        cursor += w + 1
    return f'<g fill="#2b170b" opacity=".85">{"".join(bars)}</g>'


def chip(x, y):
    lines = "".join(f'<path d="M{x} {y + 9 + i * 9}h44" />' for i in range(3))
    return (f'<rect x="{x}" y="{y}" width="44" height="36" rx="6" fill="url(#gold)" stroke="#7a4a1c"/>'
            f'<g stroke="#7a4a1c" stroke-width="1" fill="none">{lines}<path d="M{x + 22} {y}v36"/></g>')


def circuit_tree(root_x, root_y, height):
    """Orthogonal tree: returns (static segments, root-to-leaf paths, node points)."""
    segs, leaf_paths, nodes = [], [], []

    min_x, max_x, min_top = CX + 40, CX + 272, CY + 90
    reach_by_depth = {4: 64, 3: 34, 2: 18, 1: 9}

    def grow(x, y, length, depth, path):
        top = max(min_top, y - length)
        segs.append(f"M{x:.0f} {y:.0f}V{top:.0f}")
        path = path + f"V{top:.0f}"
        if depth == 0:
            nodes.append((x, top, 4.2))
            leaf_paths.append(path)
            return
        nodes.append((x, top, 2.6))
        for direction in (-1, 1):
            reach = reach_by_depth[depth] * rng.uniform(0.85, 1.15)
            nx = min(max_x, max(min_x, x + direction * reach))
            segs.append(f"M{x:.0f} {top:.0f}H{nx:.0f}")
            grow(nx, top, length * rng.uniform(0.6, 0.7), depth - 1, path + f"H{nx:.0f}")

    grow(root_x, root_y, 78, 4, f"M{root_x:.0f} {root_y:.0f}")
    # roots
    for direction in (-1, 1):
        for i in range(2):
            rx = root_x + direction * (18 + i * 22)
            segs.append(f"M{root_x:.0f} {root_y:.0f}V{root_y + 8 + i * 6:.0f}H{rx:.0f}V{root_y + 18 + i * 8:.0f}")
            nodes.append((rx, root_y + 18 + i * 8, 2.6))
    return segs, leaf_paths, nodes


def front(photo_b64):
    x, y = CX, CY
    fields = [
        ("NAME", "ADNAN ADIL"),
        ("ROLE", "BACKEND ENGINEER"),
        ("FIELD", "GENAI · LLM SYSTEMS"),
        ("CLEARANCE", "SIH 2025 · NATIONAL WINNER"),
        ("RANK", "LEETCODE KNIGHT · 1892"),
    ]
    rows = []
    for i, (label, value) in enumerate(fields):
        fy = y + 140 + i * 38
        rows.append(engraved(x + 268, fy, label, 10, 700, MONO, spacing=2, color="#6b3d1e"))
        rows.append(engraved(x + 268, fy + 18, value, 16, 800, SANS, spacing=.6))
        rows.append(f'<path d="M{x + 268} {fy + 25}h{CW - 300}" stroke="#6b3d1e" stroke-opacity=".35"/>')

    return f'''
  <g class="face front" style="transform-origin:{MID_X}px {CY + CH / 2}px">
    <rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="22" fill="url(#copper)"/>
    <rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="22" fill="url(#brushed)"/>
    <rect x="{x + 12}" y="{y + 12}" width="{CW - 24}" height="{CH - 24}" rx="14" fill="none" stroke="#5a3218" stroke-opacity=".55" stroke-width="1.5"/>
    <rect x="{x + 13}" y="{y + 13}" width="{CW - 24}" height="{CH - 24}" rx="14" fill="none" stroke="#ffe2bf" stroke-opacity=".35"/>

    <!-- header: emblem + bureau -->
    <g transform="translate({x + 34} {y + 30})">
      <polygon points="22,0 44,12 44,38 22,50 0,38 0,12" fill="#3a1f10" fill-opacity=".85"/>
      <path d="M22 40V20M22 30l-8-6M22 26l8-6M14 24v-6M30 20v-5" stroke="#f3c98b" stroke-width="2" fill="none" stroke-linecap="round"/>
      <circle cx="14" cy="17" r="2" fill="#4ade80"/><circle cx="30" cy="14" r="2" fill="#22d3ee"/><circle cx="22" cy="18" r="2" fill="#f3c98b"/>
    </g>
    {engraved(x + 92, y + 52, "DEPARTMENT OF BACKEND ENGINEERING", 15, 800, SANS, spacing=1.2)}
    {engraved(x + 92, y + 72, "BIT MESRA DIVISION · PERSONNEL IDENTIFICATION", 9.5, 700, MONO, spacing=1.6, color="#6b3d1e")}
    {engraved(x + CW - 34, y + 52, "B-01", 22, 900, SANS, anchor="end")}
    <path d="M{x + 34} {y + 96}h{CW - 68}" stroke="#3a1f10" stroke-opacity=".5" stroke-width="2"/>
    <path d="M{x + 34} {y + 97.5}h{CW - 68}" stroke="#ffe2bf" stroke-opacity=".4"/>

    <!-- photo -->
    <rect x="{x + 34}" y="{y + 116}" width="208" height="208" rx="10" fill="#2b170b"/>
    <clipPath id="photoClip"><rect x="{x + 40}" y="{y + 122}" width="196" height="196" rx="6"/></clipPath>
    <image href="data:image/jpeg;base64,{photo_b64}" x="{x + 40}" y="{y + 122}" width="196" height="196" clip-path="url(#photoClip)" preserveAspectRatio="xMidYMid slice"/>
    <rect x="{x + 40}" y="{y + 122}" width="196" height="196" rx="6" fill="#c07a3e" fill-opacity=".16"/>
    <rect class="scan" x="{x + 40}" y="{y + 122}" width="196" height="3" fill="#7dd3fc" fill-opacity=".7" clip-path="url(#photoClip)"/>
    {engraved(x + 138, y + 344, "SUBJECT · CODER/IS/SLEEPING", 9, 700, MONO, anchor="middle", spacing=1.4, color="#6b3d1e")}

    {"".join(rows)}

    {chip(x + 268, y + CH - 64)}
    {barcode(x + 330, y + CH - 62, 190, 30)}
    {engraved(x + 330, y + CH - 22, "ID 0103-1892-0500", 9, 700, MONO, spacing=2, color="#6b3d1e")}
    <circle class="led" cx="{x + CW - 46}" cy="{y + CH - 46}" r="6" fill="#4ade80"/>
    {engraved(x + CW - 46, y + CH - 22, "ACTIVE", 8.5, 800, MONO, anchor="middle", spacing=1.5, color="#6b3d1e")}

    <g clip-path="url(#cardClip)"><rect class="sheen" x="{x - 200}" y="{y - 40}" width="120" height="{CH + 80}" fill="url(#sheenGrad)" transform="skewX(-18)"/></g>
  </g>'''


def back():
    x, y = CX, CY
    root_x, root_y = x + 150, y + CH - 70
    segs, leaf_paths, nodes = circuit_tree(root_x, root_y, CH - 60)
    seg_d = " ".join(segs)
    pulses = []
    for i, p in enumerate(leaf_paths):
        dur = rng.uniform(2.6, 4.2)
        pulses.append(f'<path class="pulse" d="{p}" style="animation-duration:{dur:.2f}s;animation-delay:{-rng.uniform(0, dur):.2f}s"/>')
    dots = "".join(f'<circle cx="{nx:.0f}" cy="{ny:.0f}" r="{r}" fill="#2b170b"/>'
                   f'<circle class="node" cx="{nx:.0f}" cy="{ny:.0f}" r="{r * 0.55:.1f}" fill="#7dd3fc" style="animation-delay:{-rng.uniform(0, 3):.2f}s"/>'
                   for nx, ny, r in nodes)

    dossier = [
        ("EDUCATION", "B.Tech EEE · BIT Mesra", "CGPA 8.65 / 10"),
        ("FOCUS", "REST APIs · MERN · FastAPI", "LLMs · RAG · Computer Vision"),
        ("BUILDING", "multi-agent AI systems", "edge CV pipelines on Raspberry Pi"),
        ("RECORD", "500+ DSA problems solved", "SIH 2024 internal winner"),
    ]
    rows = []
    for i, (label, a, b) in enumerate(dossier):
        fy = y + 92 + i * 58
        rows.append(engraved(x + 312, fy, label, 9.5, 700, MONO, spacing=2, color="#6b3d1e"))
        rows.append(engraved(x + 312, fy + 19, a, 14.5, 800, SANS))
        rows.append(engraved(x + 312, fy + 37, b, 12.5, 600, SANS, color="#4a2a15"))

    return f'''
  <g class="face back" style="transform-origin:{MID_X}px {CY + CH / 2}px">
    <rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="22" fill="url(#copperDark)"/>
    <rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="22" fill="url(#brushed)"/>
    <rect x="{x + 12}" y="{y + 12}" width="{CW - 24}" height="{CH - 24}" rx="14" fill="none" stroke="#5a3218" stroke-opacity=".55" stroke-width="1.5"/>
    <rect x="{x}" y="{y + 30}" width="{CW}" height="34" fill="#1c0f07" fill-opacity=".85"/>

    <!-- engraved circuit tree -->
    <path d="{seg_d}" stroke="#ffe2bf" stroke-opacity=".35" stroke-width="5" fill="none" stroke-linecap="round" transform="translate(.8 .9)"/>
    <path d="{seg_d}" stroke="#2b170b" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="{seg_d}" stroke="#7a4a1c" stroke-width="1.6" fill="none" stroke-linecap="round"/>
    <g filter="url(#glow)">{"".join(pulses)}</g>
    {dots}

    {"".join(rows)}
    <rect x="{x + 312}" y="{y + CH - 62}" width="{CW - 346}" height="34" rx="8" fill="#1c0f07" fill-opacity=".8"/>
    <circle class="led" cx="{x + 330}" cy="{y + CH - 45}" r="5" fill="#4ade80"/>
    <text x="{x + 344}" y="{y + CH - 40}" font-family="{MONO}" font-size="12.5" fill="#86efac">open to backend / GenAI roles</text>

    <g clip-path="url(#cardClip)"><rect class="sheen" x="{x - 200}" y="{y - 40}" width="120" height="{CH + 80}" fill="url(#sheenGrad)" transform="skewX(-18)"/></g>
  </g>'''


def build(photo_b64):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Flipping copper ID card: Adnan Adil, backend engineer, GenAI and LLM systems, SIH 2025 national winner, LeetCode Knight 1892; B.Tech EEE at BIT Mesra, CGPA 8.65">
  <defs>
    <linearGradient id="copper" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#f0b98a"/><stop offset=".35" stop-color="#d0895a"/>
      <stop offset=".55" stop-color="#f6c79b"/><stop offset=".8" stop-color="#b86f42"/><stop offset="1" stop-color="#e3a274"/>
    </linearGradient>
    <linearGradient id="copperDark" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#d79a6a"/><stop offset=".4" stop-color="#b5703f"/>
      <stop offset=".6" stop-color="#d9a073"/><stop offset="1" stop-color="#9c5a30"/>
    </linearGradient>
    <linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fde68a"/><stop offset=".5" stop-color="#d4a54a"/><stop offset="1" stop-color="#f6d58b"/></linearGradient>
    <pattern id="brushed" width="{CW}" height="3" patternUnits="userSpaceOnUse">
      <rect width="{CW}" height="1" fill="#ffffff" fill-opacity=".07"/><rect y="2" width="{CW}" height="1" fill="#000000" fill-opacity=".04"/>
    </pattern>
    <linearGradient id="sheenGrad" x1="0" x2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0"/><stop offset=".5" stop-color="#fff7ed" stop-opacity=".55"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="shadow"><stop offset="0" stop-color="#000" stop-opacity=".55"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="cardClip"><rect x="{CX}" y="{CY}" width="{CW}" height="{CH}" rx="22"/></clipPath>
    <style>
      .card {{ animation: lift {CYCLE}s ease-in-out infinite; }}
      .shadow {{ transform-origin: {MID_X}px {CY + CH + 22}px; animation: shade {CYCLE}s ease-in-out infinite; }}
      .front {{ animation: flipFront {CYCLE}s ease-in-out infinite; }}
      .back  {{ animation: flipBack {CYCLE}s ease-in-out infinite; }}
      .sheen {{ animation: sheen {CYCLE / 2}s ease-in-out infinite; }}
      .scan  {{ animation: scan 2.6s ease-in-out infinite alternate; }}
      .led   {{ animation: led 1.6s ease-in-out infinite; }}
      .pulse {{ fill: none; stroke: #7dd3fc; stroke-width: 2.4; stroke-linecap: round; stroke-dasharray: 14 900; stroke-dashoffset: 14; animation: travel linear infinite; }}
      .node  {{ animation: led 3s ease-in-out infinite; }}
      @keyframes flipFront {{
        0% {{ transform: scaleX(0); }} 6% {{ transform: scaleX(1); }}
        44% {{ transform: scaleX(1); }} 50% {{ transform: scaleX(0); }} 100% {{ transform: scaleX(0); }}
      }}
      @keyframes flipBack {{
        0%, 50% {{ transform: scaleX(0); }} 56% {{ transform: scaleX(1); }}
        94% {{ transform: scaleX(1); }} 100% {{ transform: scaleX(0); }}
      }}
      @keyframes lift {{
        0%, 50%, 100% {{ transform: translateY(-10px); }} 6%, 44%, 56%, 94% {{ transform: translateY(0); }}
      }}
      @keyframes shade {{
        0%, 50%, 100% {{ transform: scale(.45, .8); opacity: .6; }} 6%, 44%, 56%, 94% {{ transform: scale(1); opacity: 1; }}
      }}
      @keyframes sheen {{ 0%, 55% {{ transform: skewX(-18deg) translateX(0); }} 85%, 100% {{ transform: skewX(-18deg) translateX({CW + 420}px); }} }}
      @keyframes scan {{ from {{ transform: translateY(0); }} to {{ transform: translateY(193px); }} }}
      @keyframes led {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .3; }} }}
      @keyframes travel {{ to {{ stroke-dashoffset: -900; }} }}
      @media (prefers-reduced-motion: reduce) {{
        * {{ animation: none !important; }} .back {{ display: none; }}
      }}
    </style>
  </defs>

  <ellipse class="shadow" cx="{MID_X}" cy="{CY + CH + 22}" rx="{CW / 2 + 10}" ry="18" fill="url(#shadow)"/>
  <g class="card">
    {back()}
    {front(photo_b64)}
  </g>
</svg>
'''


if __name__ == "__main__":
    avatar, out = sys.argv[1], sys.argv[2]
    with open(avatar, "rb") as f:
        photo = base64.b64encode(f.read()).decode()
    svg = build(photo)
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"wrote {out}: {len(svg) // 1024} KB")

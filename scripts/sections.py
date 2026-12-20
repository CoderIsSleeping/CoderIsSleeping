"""Generate the animated section SVGs: stamped commendations, split-flap tech
board, circuit-trace divider and the sign-off footer.

usage: python scripts/sections.py assets/
"""
import os
import random
import sys

MONO = "'JetBrains Mono','Fira Code',Consolas,'Courier New',monospace"
SANS = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"
rng = random.Random(2025)


# --------------------------------------------------------------- commendations
COMMENDATIONS = [
    ("01", "Smart India Hackathon 2025", "National Winner", "top 0.2% of 8.26 lakh+ participants", "NATIONAL\nWINNER", "#dc2626", -9),
    ("02", "Data Structures and Algorithms", "500+ Problems", "solved in C++ · graphs · DP · trees", "500+\nSOLVED", "#2563eb", 7),
    ("03", "LeetCode Contest Rating", "Knight · Max 1892", "+ SIH 2024 internal winner (1st / 75+)", "KNIGHT\n1892", "#7c3aed", -6),
]


def commendations():
    w, h, cycle = 900, 300, 10
    cards = []
    for i, (num, title, headline, detail, stamp, ink, tilt) in enumerate(COMMENDATIONS):
        x = 18 + i * 292
        y = 24
        card_tilt = (-1.2, 0.8, -0.6)[i]
        lines = "".join(f'<path d="M{x + 22} {y + 172 + k * 14}h{rng.randint(120, 220)}" stroke="#a8916f" stroke-opacity=".45" stroke-width="2" stroke-linecap="round"/>'
                        for k in range(3))
        stamp_lines = stamp.split("\n")
        sx, sy = x + 180, y + 170
        stamp_text = "".join(
            f'<text x="{sx}" y="{sy - 4 + k * 26}" text-anchor="middle" font-family="{SANS}" font-weight="900" '
            f'font-size="{20 if k == 0 else 18}" letter-spacing="2" fill="{ink}">{t}</text>'
            for k, t in enumerate(stamp_lines))
        delay = 0.8 + i * 1.1
        cards.append(f'''
  <g transform="rotate({card_tilt} {x + 132} {y + 130})">
    <g class="thud" style="animation-delay:{delay:.1f}s">
      <rect x="{x + 3}" y="{y + 5}" width="264" height="248" rx="6" fill="#000" fill-opacity=".35"/>
      <rect x="{x}" y="{y}" width="264" height="248" rx="6" fill="url(#paper)"/>
      <rect x="{x}" y="{y}" width="264" height="248" rx="6" fill="url(#grain)" opacity=".5"/>
      <rect x="{x}" y="{y}" width="264" height="34" rx="6" fill="#3a1f10" fill-opacity=".9"/>
      <rect x="{x}" y="{y + 28}" width="264" height="6" fill="#3a1f10" fill-opacity=".9"/>
      <text x="{x + 16}" y="{y + 22}" font-family="{MONO}" font-size="10.5" font-weight="700" letter-spacing="2" fill="#f3c98b">COMMENDATION Nº {num}</text>
      <circle cx="{x + 246}" cy="{y + 17}" r="4" fill="#4ade80"/>
      <text x="{x + 22}" y="{y + 66}" font-family="{MONO}" font-size="10" letter-spacing="1.2" fill="#7a5a3a">{title.upper()}</text>
      <text x="{x + 22}" y="{y + 98}" font-family="{SERIF}" font-size="22" font-weight="700" fill="#2b170b">{headline}</text>
      <text x="{x + 22}" y="{y + 122}" font-family="{SANS}" font-size="11.5" fill="#5b4330">{detail}</text>
      {lines}
      <path class="sign" d="M{x + 24} {y + 226} c 10 -18, 18 8, 28 -6 s 12 -10, 20 2 s 14 -4, 22 -8 c 6 -2, 10 6, 18 2" fill="none" stroke="#1e3a8a" stroke-width="1.6" stroke-linecap="round" style="animation-delay:{delay + 0.5:.1f}s"/>
      <path d="M{x + 22} {y + 232}h110" stroke="#7a5a3a" stroke-opacity=".6"/>
      <text x="{x + 22}" y="{y + 244}" font-family="{MONO}" font-size="8" letter-spacing="1.5" fill="#7a5a3a">AUTHORISED SIGNATURE</text>
      <g class="stamp" style="transform-origin:{sx}px {sy + 8}px;animation-delay:{delay:.1f}s">
        <g transform="rotate({tilt} {sx} {sy + 8})" filter="url(#ink)" opacity=".88">
          <rect x="{sx - 66}" y="{sy - 30}" width="132" height="70" rx="8" fill="none" stroke="{ink}" stroke-width="3.5"/>
          <rect x="{sx - 60}" y="{sy - 24}" width="120" height="58" rx="5" fill="none" stroke="{ink}" stroke-width="1.4"/>
          {stamp_text}
        </g>
      </g>
    </g>
  </g>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Commendations: Smart India Hackathon 2025 National Winner (top 0.2% of 8.26 lakh+); 500+ DSA problems solved; LeetCode Knight, max rating 1892; SIH 2024 internal winner">
  <defs>
    <linearGradient id="paper" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f7ecd8"/><stop offset="1" stop-color="#e9d6b4"/></linearGradient>
    <filter id="grainF"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .35  0 0 0 0 .25  0 0 0 0 .15  0 0 0 .35 0"/></filter>
    <pattern id="grain" width="264" height="248" patternUnits="userSpaceOnUse"><rect width="264" height="248" filter="url(#grainF)"/></pattern>
    <filter id="ink" x="-10%" y="-10%" width="120%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency=".75" numOctaves="2" seed="9" result="n"/>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="2.4" result="d"/>
      <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.2 1.6" result="holes"/>
      <feComposite in="d" in2="holes" operator="in"/>
    </filter>
    <style>
      .stamp {{ animation: slam {cycle}s cubic-bezier(.2,.9,.3,1.2) infinite both; }}
      .thud  {{ animation: thud {cycle}s ease-out infinite both; }}
      .sign  {{ stroke-dasharray: 160; stroke-dashoffset: 160; animation: sign {cycle}s ease-in-out infinite both; }}
      @keyframes slam {{
        0% {{ opacity: 0; transform: scale(2.6) translateY(-20px); }}
        5% {{ opacity: 0; transform: scale(2.6) translateY(-20px); }}
        9% {{ opacity: 1; transform: scale(.94); }}
        11%, 86% {{ opacity: 1; transform: scale(1); }}
        93%, 100% {{ opacity: 0; transform: scale(1); }}
      }}
      @keyframes thud {{ 0%, 8.5% {{ transform: translateY(0); }} 9.5% {{ transform: translateY(3px); }} 12%, 100% {{ transform: translateY(0); }} }}
      @keyframes sign {{ 0%, 10% {{ stroke-dashoffset: 160; }} 22%, 86% {{ stroke-dashoffset: 0; }} 93%, 100% {{ stroke-dashoffset: 160; }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .sign {{ stroke-dashoffset: 0; }} }}
    </style>
  </defs>
  {"".join(cards)}
</svg>
'''


# --------------------------------------------------------------- split-flap board
BOARD = [
    ("LANGUAGES", "C++  JAVASCRIPT  PYTHON  C", "ACTIVE"),
    ("BACKEND", "NODE.JS  EXPRESS  FASTAPI", "ACTIVE"),
    ("FRONTEND", "REACT  NEXT.JS  TYPESCRIPT", "ACTIVE"),
    ("DATA", "MONGODB  MYSQL  SQLITE", "ACTIVE"),
    ("GENAI", "LLM APIS  RAG  FAISS  EMBEDS", "BOARDING"),
    ("VISION", "OPENCV  YOLOV8  RASPBERRY PI", "ACTIVE"),
    ("SECURITY", "JWT  OAUTH2  RBAC  HELMET", "ACTIVE"),
]
FLAP_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.+#"


def flap_board():
    tile_w, tile_h, gap = 17, 26, 2
    label_cols, value_cols, status_cols = 9, 28, 8
    cols = label_cols + 1 + value_cols + 1 + status_cols
    left, top = 22, 72
    w = left * 2 + cols * (tile_w + gap) - gap
    h = top + len(BOARD) * (tile_h + 8) + 26
    cycle = 14

    tiles, strips, clips = [], [], []
    for r, (label, value, status) in enumerate(BOARD):
        text = label.ljust(label_cols) + " " + value.ljust(value_cols) + " " + status.rjust(status_cols)
        y = top + r * (tile_h + 8)
        clips.append(f'<clipPath id="row{r}"><rect x="0" y="{y}" width="{w}" height="{tile_h}"/></clipPath>')
        row_strips = []
        for c, ch in enumerate(text):
            x = left + c * (tile_w + gap)
            tiles.append(f'<rect x="{x}" y="{y}" width="{tile_w}" height="{tile_h}" rx="2.5" fill="url(#tile)"/>')
            if ch == " ":
                continue
            if c < label_cols:
                color = "#fbbf24"
            elif c > label_cols + value_cols:
                color = "#4ade80" if status == "ACTIVE" else "#22d3ee"
            else:
                color = "#f1f5f9"
            spins = rng.randint(5, 11)
            seq = [rng.choice(FLAP_CHARS) for _ in range(spins)] + [ch]
            spans = "".join(f'<tspan x="{x + tile_w / 2:.1f}" y="{y + 19 + k * tile_h}">{s}</tspan>'
                            for k, s in enumerate(reversed(seq)))  # final char on top row
            travel = spins * tile_h
            delay = c * 0.035 + r * 0.12
            row_strips.append(
                f'<text class="flap" fill="{color}" style="--t:-{travel}px;animation-timing-function:steps({spins}, end);animation-delay:{delay:.2f}s" '
                f'transform="translate(0 0)">{spans}</text>')
        strips.append(f'<g clip-path="url(#row{r})">{"".join(row_strips)}</g>')
        # hinge line across each row
        strips.append(f'<path d="M{left} {y + tile_h / 2}H{w - left}" stroke="#000" stroke-opacity=".55" stroke-width="1"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Tech stack board. Languages: C++, JavaScript, Python, C. Backend: Node.js, Express, FastAPI. Frontend: React, Next.js, TypeScript. Data: MongoDB, MySQL, SQLite. GenAI: LLM APIs, RAG, FAISS, embeddings. Vision: OpenCV, YOLOv8, Raspberry Pi. Security: JWT, OAuth2, RBAC, Helmet.">
  <defs>
    <linearGradient id="tile" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#1f2533"/><stop offset=".5" stop-color="#171c28"/><stop offset=".5" stop-color="#11151f"/><stop offset="1" stop-color="#0c0f17"/>
    </linearGradient>
    {"".join(clips)}
    <style>
      .flap {{ font: 700 17px {MONO}; text-anchor: middle; transform: translateY(var(--t));
               animation: flip {cycle}s infinite both; }}
      .blink {{ animation: blink 1.2s step-end infinite; }}
      @keyframes flip {{
        0% {{ transform: translateY(var(--t)); }}
        14%, 100% {{ transform: translateY(0); }}
      }}
      @keyframes blink {{ 50% {{ opacity: .2; }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .flap {{ transform: none; }} }}
    </style>
  </defs>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="#07090f" stroke="#ffffff" stroke-opacity=".08"/>
  <rect x="1" y="1" width="{w - 2}" height="46" rx="14" fill="#11151f"/>
  <rect x="1" y="34" width="{w - 2}" height="13" fill="#11151f"/>
  <text x="{left}" y="31" font-family="{SANS}" font-size="15" font-weight="800" letter-spacing="3" fill="#fbbf24">STACK · DEPARTURES</text>
  <circle class="blink" cx="{w - left - 152}" cy="26" r="4" fill="#4ade80"/>
  <text x="{w - left}" y="31" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="2" fill="#94a3b8">LIVE · GATE B-01</text>
  <text x="{left}" y="64" font-family="{MONO}" font-size="9.5" letter-spacing="2" fill="#64748b">DOMAIN</text>
  <text x="{left + (label_cols + 1) * (tile_w + gap)}" y="64" font-family="{MONO}" font-size="9.5" letter-spacing="2" fill="#64748b">TOOLS</text>
  <text x="{w - left}" y="64" text-anchor="end" font-family="{MONO}" font-size="9.5" letter-spacing="2" fill="#64748b">STATUS</text>
  {"".join(tiles)}
  {"".join(strips)}
</svg>
'''


# --------------------------------------------------------------- divider
def divider():
    w, h = 1200, 24
    d = "M0 12H260L272 6H520L532 12H700L712 18H940L952 12H1200"
    pads = "".join(f'<circle cx="{x}" cy="{y}" r="3" fill="#0b1020" stroke="#c08457" stroke-width="1.5"/>'
                   for x, y in [(260, 12), (520, 6), (700, 12), (940, 18)])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" preserveAspectRatio="none" role="presentation">
  <defs>
    <linearGradient id="fade" x1="0" x2="1">
      <stop offset="0" stop-color="#c08457" stop-opacity="0"/><stop offset=".15" stop-color="#c08457" stop-opacity=".55"/>
      <stop offset=".85" stop-color="#c08457" stop-opacity=".55"/><stop offset="1" stop-color="#c08457" stop-opacity="0"/>
    </linearGradient>
    <filter id="g" x="-5%" y="-200%" width="110%" height="500%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <style>
      .p {{ fill: none; stroke: #7dd3fc; stroke-width: 2.5; stroke-linecap: round; stroke-dasharray: 70 1400; animation: run 4s linear infinite; }}
      .p2 {{ stroke: #a78bfa; animation-delay: -2s; }}
      @keyframes run {{ from {{ stroke-dashoffset: 70; }} to {{ stroke-dashoffset: -1270; }} }}
      @media (prefers-reduced-motion: reduce) {{ .p {{ display: none; }} }}
    </style>
  </defs>
  <path d="{d}" fill="none" stroke="url(#fade)" stroke-width="1.5"/>
  <g filter="url(#g)"><path class="p" d="{d}"/><path class="p p2" d="{d}"/></g>
  {pads}
</svg>
'''


# --------------------------------------------------------------- footer
def footer():
    w, h = 900, 120
    line = "process exited with code 0 — thanks for stopping by"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Thanks for stopping by">
  <defs>
    <clipPath id="type"><rect x="150" y="40" width="0" height="40">
      <animate attributeName="width" values="0;0;620;620;0" keyTimes="0;.08;.45;.92;1" dur="9s" repeatCount="indefinite"/>
    </rect></clipPath>
    <style>
      text {{ font-family: {MONO}; }}
      .cur {{ animation: blink 1s step-end infinite; }}
      .bit {{ font-size: 10px; fill: #c08457; animation: sink linear infinite; opacity: 0; }}
      @keyframes blink {{ 50% {{ opacity: 0; }} }}
      @keyframes sink {{ 0% {{ transform: translateY(-10px); opacity: 0; }} 20% {{ opacity: .7; }} 100% {{ transform: translateY(40px); opacity: 0; }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
  </defs>
  <text x="128" y="66" font-size="15" fill="#4ade80">$</text>
  <text x="150" y="66" font-size="15" fill="#cbd5e1" clip-path="url(#type)">{line}</text>
  <rect class="cur" x="150" y="53" width="9" height="17" fill="#4ade80"><animate attributeName="x" values="150;150;772;772;150" keyTimes="0;.08;.45;.92;1" dur="9s" repeatCount="indefinite"/></rect>
  {"".join(f'<text class="bit" x="{80 + i * 52 + rng.uniform(-8, 8):.0f}" y="84" style="animation-duration:{rng.uniform(3, 6):.1f}s;animation-delay:{-rng.uniform(0, 6):.1f}s">{rng.choice("01")}</text>' for i in range(15))}
  <path d="M120 96H780" stroke="#c08457" stroke-opacity=".3"/>
</svg>
'''


if __name__ == "__main__":
    out_dir = sys.argv[1]
    for name, fn in [("commendations", commendations), ("stack-board", flap_board),
                     ("divider", divider), ("footer", footer)]:
        path = os.path.join(out_dir, f"{name}.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(fn())
        print("wrote", path)

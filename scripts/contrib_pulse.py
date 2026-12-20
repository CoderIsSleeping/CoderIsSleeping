"""Render the last year of GitHub contributions as an animated "pulse scan" SVG.

Reads the public contribution calendar (no token needed) and writes a dark,
self-contained SVG: a beam sweeps the grid and each active day flashes as it
passes, with a weekly activity line drawn underneath.

usage: python scripts/contrib_pulse.py <github-user> <out.svg>
"""
import html
import re
import sys
import urllib.request
from datetime import date

CELL, GAP = 14, 4
STEP = CELL + GAP
LEFT, TOP = 46, 92
SWEEP_SECONDS = 7
LEVEL_COLORS = ["#141a2b", "#6b3d1e", "#b0693a", "#f3c98b", "#7dd3fc"]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def fetch_days(user):
    url = f"https://github.com/users/{user}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "contrib-pulse"})
    page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")

    counts = {}
    for cell_id, text in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
        m = re.match(r"(\d+) contribution", text)
        counts[cell_id] = int(m.group(1)) if m else 0

    days = []
    for attrs in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", page):
        day = re.search(r'data-date="([^"]+)"', attrs).group(1)
        level = int(re.search(r'data-level="(\d)"', attrs).group(1))
        cell_id = re.search(r'id="([^"]+)"', attrs).group(1)
        days.append((date.fromisoformat(day), level, counts.get(cell_id, 0)))
    days.sort()
    return days


def streaks(days):
    longest = run = 0
    for _, _, n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    current = 0
    for i, (_, _, n) in enumerate(reversed(days)):
        if n:
            current += 1
        elif i > 0:  # today may not have activity yet
            break
    return current, longest


def render(user, days):
    first = days[0][0]
    offset = (first.weekday() + 1) % 7  # GitHub columns start on Sunday
    cols = (len(days) + offset + 6) // 7
    grid_w = cols * STEP
    width = LEFT + grid_w + 30
    line_top = TOP + 7 * STEP + 34
    line_h = 70
    height = line_top + line_h + 40

    total = sum(n for _, _, n in days)
    current, longest = streaks(days)

    cells, months, weekly = [], [], [0] * cols
    last_month, last_label_col = None, -10
    for i, (d, level, n) in enumerate(days):
        col, row = divmod(i + offset, 7)
        weekly[col] += n
        x, y = LEFT + col * STEP, TOP + row * STEP
        if row == 0 or i == 0:
            if d.month != last_month and col < cols - 2:
                if months and col - last_label_col < 3:
                    months.pop()  # partial first month would overlap the next label
                months.append(f'<text class="m" x="{x}" y="{TOP - 12}">{MONTHS[d.month - 1]}</text>')
                last_month, last_label_col = d.month, col
        intro = (col + row) * 0.018
        if level == 0:
            cells.append(f'<rect class="c" x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3.5" '
                         f'style="animation-delay:{intro:.2f}s"/>')
            continue
        pulse = col / cols * SWEEP_SECONDS + 2.2
        tip = html.escape(f"{n} contribution{'s' if n != 1 else ''} on {d:%b %d, %Y}")
        cells.append(
            f'<g class="c" style="animation-delay:{intro:.2f}s"><rect class="on l{level}" x="{x}" y="{y}" '
            f'width="{CELL}" height="{CELL}" rx="3.5" style="animation-delay:{pulse:.2f}s">'
            f'<title>{tip}</title></rect></g>')

    peak = max(weekly) or 1
    pts = [(LEFT + c * STEP + CELL / 2, line_top + line_h - (w / peak) * (line_h - 8)) for c, w in enumerate(weekly)]
    path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    area = path + f" L{pts[-1][0]:.1f} {line_top + line_h} L{pts[0][0]:.1f} {line_top + line_h}Z"
    path_len = int(sum(((pts[i + 1][0] - pts[i][0]) ** 2 + (pts[i + 1][1] - pts[i][1]) ** 2) ** 0.5
                       for i in range(len(pts) - 1))) + 10
    peak_col = weekly.index(peak)

    beam_from, beam_to = LEFT - 60, LEFT + grid_w + 10
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{total} GitHub contributions by {user} in the last year">
  <defs>
    <linearGradient id="beam" x1="0" x2="1">
      <stop offset="0" stop-color="#22d3ee" stop-opacity="0"/>
      <stop offset=".85" stop-color="#22d3ee" stop-opacity=".22"/>
      <stop offset="1" stop-color="#a5f3fc" stop-opacity=".9"/>
    </linearGradient>
    <linearGradient id="lineGrad" x1="0" x2="1">
      <stop offset="0" stop-color="#b0693a"/><stop offset=".5" stop-color="#f3c98b"/><stop offset="1" stop-color="#7dd3fc"/>
    </linearGradient>
    <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#f3c98b" stop-opacity=".28"/><stop offset="1" stop-color="#f3c98b" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="copper" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#f0b98a"/><stop offset=".4" stop-color="#c88250"/><stop offset=".6" stop-color="#f0bf92"/><stop offset="1" stop-color="#a8653a"/>
    </linearGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="gridClip"><rect x="{LEFT - 4}" y="{TOP - 4}" width="{grid_w + 4}" height="{7 * STEP + 4}"/></clipPath>
    <style>
      text {{ font-family: 'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif; }}
      .title {{ font-size: 15px; font-weight: 800; letter-spacing: 2px; fill: #2b170b; }}
      .stat {{ font-size: 11.5px; fill: #5a3218; font-family: 'JetBrains Mono',Consolas,monospace; }} .num {{ fill: #2b170b; font-weight: 800; }}
      .m, .d {{ font-size: 11px; fill: #8a5a33; }}
      .c {{ fill: {LEVEL_COLORS[0]}; opacity: 0; animation: appear .5s ease-out forwards; }}
      .l1 {{ fill: {LEVEL_COLORS[1]}; }} .l2 {{ fill: {LEVEL_COLORS[2]}; }} .l3 {{ fill: {LEVEL_COLORS[3]}; }} .l4 {{ fill: {LEVEL_COLORS[4]}; }}
      .on {{ transform-box: fill-box; transform-origin: center; animation: pulse {SWEEP_SECONDS}s ease-out infinite; }}
      .beam {{ animation: sweep {SWEEP_SECONDS}s linear 2.2s infinite; transform: translateX({beam_from}px); }}
      .line {{ fill: none; stroke: url(#lineGrad); stroke-width: 2.5; stroke-linejoin: round; stroke-linecap: round;
               stroke-dasharray: {path_len}; stroke-dashoffset: {path_len}; animation: draw 2.4s ease-in-out 1s forwards; }}
      .area {{ fill: url(#areaGrad); opacity: 0; animation: fade 1.2s ease-out 2.6s forwards; }}
      .peak {{ opacity: 0; animation: fade .6s ease-out 3.2s forwards; }}
      .peak circle {{ animation: ping 2s ease-out 3.4s infinite; transform-box: fill-box; transform-origin: center; }}
      .live {{ animation: blink 1.4s ease-in-out infinite; }}
      @keyframes appear {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
      @keyframes pulse {{ 0% {{ transform: scale(1); filter: none; }} 2% {{ transform: scale(1.45); filter: url(#glow) brightness(1.8); }} 9%, 100% {{ transform: scale(1); filter: none; }} }}
      @keyframes sweep {{ from {{ transform: translateX({beam_from}px); }} to {{ transform: translateX({beam_to}px); }} }}
      @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
      @keyframes fade {{ to {{ opacity: 1; }} }}
      @keyframes ping {{ 0% {{ transform: scale(1); opacity: .9; }} 100% {{ transform: scale(3); opacity: 0; }} }}
      @keyframes blink {{ 50% {{ opacity: .25; }} }}
      @media (prefers-reduced-motion: reduce) {{
        * {{ animation: none !important; }} .c, .area, .peak {{ opacity: 1; }} .line {{ stroke-dashoffset: 0; }} .beam {{ display: none; }}
      }}
    </style>
  </defs>

  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="18" fill="#070b16" stroke="#c08457" stroke-opacity=".45"/>
  <rect x="1" y="1" width="{width - 2}" height="44" rx="18" fill="url(#copper)"/>
  <rect x="1" y="30" width="{width - 2}" height="15" fill="url(#copper)"/>
  <rect x="1" y="44" width="{width - 2}" height="2" fill="#3a1f10"/>
  <circle class="live" cx="{LEFT - 14}" cy="23" r="5" fill="#16a34a"/>
  <text class="title" x="{LEFT}" y="29">CONTRIBUTION PULSE</text>
  <text class="stat" x="{LEFT + grid_w}" y="29" text-anchor="end"><tspan class="num">{total}</tspan> contributions in the last year · current streak <tspan class="num">{current}</tspan> · longest <tspan class="num">{longest}</tspan></text>

  {"".join(months)}
  <text class="d" x="{LEFT - 10}" y="{TOP + 1 * STEP + 11}" text-anchor="end">Mon</text>
  <text class="d" x="{LEFT - 10}" y="{TOP + 3 * STEP + 11}" text-anchor="end">Wed</text>
  <text class="d" x="{LEFT - 10}" y="{TOP + 5 * STEP + 11}" text-anchor="end">Fri</text>

  {"".join(cells)}

  <g clip-path="url(#gridClip)"><rect class="beam" x="0" y="{TOP - 4}" width="60" height="{7 * STEP + 4}" fill="url(#beam)"/></g>

  <text class="m" x="{LEFT}" y="{line_top - 10}">weekly activity</text>
  <line x1="{LEFT}" x2="{LEFT + grid_w}" y1="{line_top + line_h}" y2="{line_top + line_h}" stroke="#ffffff" stroke-opacity=".08"/>
  <path class="area" d="{area}"/>
  <path class="line" d="{path}"/>
  <g class="peak">
    <circle cx="{pts[peak_col][0]:.1f}" cy="{pts[peak_col][1]:.1f}" r="4" fill="none" stroke="#22d3ee" stroke-width="2"/>
    <circle cx="{pts[peak_col][0]:.1f}" cy="{pts[peak_col][1]:.1f}" r="4" fill="#22d3ee" style="animation:none"/>
    <text class="m" x="{pts[peak_col][0]:.1f}" y="{pts[peak_col][1] - 12:.1f}" text-anchor="middle" style="fill:#f3c98b">peak · {peak}</text>
  </g>
</svg>
'''


def main():
    user, out = sys.argv[1], sys.argv[2]
    svg = render(user, fetch_days(user))
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

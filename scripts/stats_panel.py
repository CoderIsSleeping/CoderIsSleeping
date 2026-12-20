"""Render GitHub stats as an animated copper instrument panel.

Analog gauges sweep their needles up to commits / contributions / longest
streak, odometer digits roll into place, and language bars fill in.
Data comes from the public REST API (GITHUB_TOKEN is used when present for
a higher rate limit) plus the public contribution calendar.

usage: python scripts/stats_panel.py <github-user> <out.svg>
"""
import json
import math
import os
import re
import sys
import urllib.request
from datetime import date, timedelta

MONO = "'JetBrains Mono','Fira Code',Consolas,'Courier New',monospace"
SANS = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
LANG_COLORS = ["#f3c98b", "#7dd3fc", "#c08457", "#4ade80", "#a78bfa", "#f472b6"]
W, H = 900, 484


# ------------------------------------------------------------------ data
def get(url, accept="application/vnd.github+json"):
    req = urllib.request.Request(url, headers={"User-Agent": "stats-panel", "Accept": accept})
    token = os.environ.get("GITHUB_TOKEN")
    if token and "api.github.com" in url:
        req.add_header("Authorization", f"Bearer {token}")
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8")


def calendar_days(user, start, end):
    page = get(f"https://github.com/users/{user}/contributions?from={start}&to={end}", accept="text/html")
    counts = {}
    for cell_id, text in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
        m = re.match(r"(\d+) contribution", text)
        counts[cell_id] = int(m.group(1)) if m else 0
    days = {}
    for attrs in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", page):
        day = re.search(r'data-date="([^"]+)"', attrs).group(1)
        cell_id = re.search(r'id="([^"]+)"', attrs).group(1)
        days[date.fromisoformat(day)] = counts.get(cell_id, 0)
    return days


def collect(user):
    profile = json.loads(get(f"https://api.github.com/users/{user}"))
    joined = date.fromisoformat(profile["created_at"][:10])
    today = date.today()

    days = {}
    for year in range(joined.year, today.year + 1):
        days.update(calendar_days(user, f"{year}-01-01", f"{year}-12-31"))
    series = [(d, n) for d, n in sorted(days.items()) if joined <= d <= today]

    longest = run = 0
    for _, n in series:
        run = run + 1 if n else 0
        longest = max(longest, run)
    current = 0
    for i, (_, n) in enumerate(reversed(series)):
        if n:
            current += 1
        elif i > 0:
            break

    repos = json.loads(get(f"https://api.github.com/users/{user}/repos?per_page=100&type=owner"))
    own = [r for r in repos if not r["fork"]]
    stars = sum(r["stargazers_count"] for r in own)
    lang_bytes = {}
    for r in own:
        for lang, size in json.loads(get(r["languages_url"])).items():
            lang_bytes[lang] = lang_bytes.get(lang, 0) + size

    year_ago = (today - timedelta(days=365)).isoformat()
    commits = json.loads(get(f"https://api.github.com/search/commits?q=author:{user}+committer-date:>={year_ago}&per_page=1"))["total_count"]
    prs = json.loads(get(f"https://api.github.com/search/issues?q=author:{user}+type:pr&per_page=1"))["total_count"]
    issues = json.loads(get(f"https://api.github.com/search/issues?q=author:{user}+type:issue&per_page=1"))["total_count"]

    return {
        "user": user,
        "since": joined,
        "contributions": sum(n for _, n in series),
        "commits": commits,
        "longest": longest,
        "current": current,
        "stars": stars,
        "prs": prs,
        "issues": issues,
        "repos": len(own),
        "followers": profile["followers"],
        "languages": lang_bytes,
    }


# ------------------------------------------------------------------ drawing
def nice_max(value):
    for step in [10, 20, 25, 30, 50, 75, 100, 150, 200, 250, 300, 400, 500, 750, 1000, 1500, 2000, 3000, 5000, 10000]:
        if value * 1.25 <= step:
            return step
    return math.ceil(value * 1.25 / 1000) * 1000


def odometer(cx, y, value, size, color, delay, cid):
    """Rolling digits centred on cx; each digit spins past a full turn before landing."""
    digits = str(value)
    cw = size * 0.64
    lh = size * 1.25
    x0 = cx - len(digits) * cw / 2
    parts = [f'<clipPath id="{cid}"><rect x="{x0 - 4:.1f}" y="{y - size:.1f}" width="{len(digits) * cw + 8:.1f}" height="{lh:.1f}"/></clipPath>']
    for i, ch in enumerate(digits):
        d = int(ch)
        reel = list(range(10)) + list(range(d + 1))
        x = x0 + i * cw + cw / 2
        spans = "".join(f'<tspan x="{x:.1f}" y="{y + k * lh:.1f}">{n}</tspan>' for k, n in enumerate(reel))
        travel = (len(reel) - 1) * lh
        parts.append(f'<text class="reel" font-size="{size}" fill="{color}" '
                     f'style="--to:-{travel:.1f}px;animation-delay:{delay + i * 0.15:.2f}s">{spans}</text>')
    return parts[0] + f'<g clip-path="url(#{cid})">' + "".join(parts[1:]) + "</g>"


def gauge(cx, cy, value, label, sub, accent, delay, gid):
    r = 74
    scale = nice_max(value)
    frac = min(value / scale, 1)
    angle = -90 + 180 * frac
    ticks = []
    for i in range(21):
        a = math.radians(180 + i * 9)
        major = i % 5 == 0
        r1, r2 = r - (13 if major else 7), r
        ticks.append(f'<path d="M{cx + r1 * math.cos(a):.1f} {cy + r1 * math.sin(a):.1f}L{cx + r2 * math.cos(a):.1f} {cy + r2 * math.sin(a):.1f}" '
                     f'stroke="{"#f3c98b" if major else "#8a5a33"}" stroke-width="{2 if major else 1.2}"/>')
        if major:
            lr = r - 24
            ticks.append(f'<text x="{cx + lr * math.cos(a):.1f}" y="{cy + lr * math.sin(a) + 3:.1f}" text-anchor="middle" '
                         f'font-family="{MONO}" font-size="8.5" fill="#8a5a33">{int(scale * i / 20)}</text>')
    arc_len = math.pi * (r + 9)
    return f'''
  <g>
    <rect x="{cx - 130}" y="{cy - 110}" width="260" height="196" rx="14" fill="#0b1020" stroke="#c08457" stroke-opacity=".35"/>
    <path d="M{cx - r - 9} {cy}A{r + 9} {r + 9} 0 0 1 {cx + r + 9} {cy}" fill="none" stroke="#1c2333" stroke-width="6" stroke-linecap="round"/>
    <path class="arc" d="M{cx - r - 9} {cy}A{r + 9} {r + 9} 0 0 1 {cx + r + 9} {cy}" fill="none" stroke="{accent}" stroke-width="6" stroke-linecap="round"
          style="stroke-dasharray:{arc_len:.1f};--off:{arc_len * (1 - frac):.1f};stroke-dashoffset:{arc_len:.1f};animation-delay:{delay:.2f}s" filter="url(#glow)"/>
    {"".join(ticks)}
    <g class="needle" style="transform-origin:{cx}px {cy}px;--to:{angle:.1f}deg;animation-delay:{delay:.2f}s">
      <g class="jitter" style="transform-origin:{cx}px {cy}px">
        <path d="M{cx - 3} {cy}L{cx} {cy - r + 6}L{cx + 3} {cy}Z" fill="{accent}" filter="url(#glow)"/>
      </g>
    </g>
    <circle cx="{cx}" cy="{cy}" r="9" fill="url(#knob)" stroke="#3a1f10"/>
    {odometer(cx, cy + 44, value, 26, "#f8fafc", delay + 0.2, gid)}
    <text x="{cx}" y="{cy - 92}" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="2.5" fill="#f3c98b">{label}</text>
    <text x="{cx}" y="{cy + 72}" text-anchor="middle" font-family="{MONO}" font-size="9.5" letter-spacing="1" fill="#64748b">{sub}</text>
  </g>'''


def languages_block(x, y, w, langs):
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:6]
    rows = []
    bar_w = w - 190
    for i, (name, size) in enumerate(top):
        pct = size / total * 100
        ry = y + 46 + i * 23
        color = LANG_COLORS[i % len(LANG_COLORS)]
        rows.append(f'''
    <text x="{x + 20}" y="{ry + 4}" font-family="{MONO}" font-size="11.5" fill="#cbd5e1">{name}</text>
    <rect x="{x + 140}" y="{ry - 6}" width="{bar_w}" height="10" rx="5" fill="#161b2e"/>
    <rect class="bar" x="{x + 140}" y="{ry - 6}" width="{max(bar_w * pct / 100, 4):.1f}" height="10" rx="5" fill="{color}" style="transform-origin:{x + 140}px {ry}px;animation-delay:{1.2 + i * 0.15:.2f}s"/>
    <text class="fade" x="{x + w - 18}" y="{ry + 4}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{color}" style="animation-delay:{1.6 + i * 0.15:.2f}s">{pct:.1f}%</text>''')
    return f'''
  <rect x="{x}" y="{y}" width="{w}" height="186" rx="14" fill="#0b1020" stroke="#c08457" stroke-opacity=".35"/>
  <text x="{x + 20}" y="{y + 24}" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="2.5" fill="#f3c98b">LANGUAGE SPECTRUM</text>
  <text x="{x + w - 18}" y="{y + 24}" text-anchor="end" font-family="{MONO}" font-size="9.5" fill="#64748b">by bytes · own repos</text>
  {"".join(rows)}'''


def readouts(x, y, w, s):
    items = [("STARS", s["stars"], "#fbbf24"), ("PULL REQS", s["prs"], "#7dd3fc"), ("ISSUES", s["issues"], "#a78bfa"),
             ("REPOS", s["repos"], "#4ade80"), ("STREAK NOW", s["current"], "#f97316"), ("FOLLOWERS", s["followers"], "#f472b6")]
    cells = []
    cw, ch = (w - 30) / 3, 66
    for i, (label, value, color) in enumerate(items):
        col, row = i % 3, i // 3
        cx = x + 15 + col * cw + cw / 2
        cy = y + 34 + row * (ch + 6)
        led = f'<circle class="led" cx="{cx - cw / 2 + 14:.1f}" cy="{cy + 8}" r="3.5" fill="{color}" style="animation-delay:{-i * 0.4:.1f}s"/>'
        flame = ""
        if label == "STREAK NOW":
            flame = (f'<path class="flame" d="M{cx + 26:.1f} {cy + 46}c-7 -6 -6 -13 0 -20c1 5 4 6 5 2c4 6 5 12 -5 18z" fill="#f97316" '
                     f'style="transform-origin:{cx + 26:.1f}px {cy + 46}px" filter="url(#glow)"/>')
        cells.append(f'''
    <rect x="{cx - cw / 2 + 4:.1f}" y="{cy}" width="{cw - 8:.1f}" height="{ch}" rx="10" fill="#0e1424" stroke="#ffffff" stroke-opacity=".06"/>
    {led}
    <text x="{cx - cw / 2 + 24:.1f}" y="{cy + 12}" font-family="{MONO}" font-size="8.5" letter-spacing="1.5" fill="#94a3b8">{label}</text>
    {odometer(cx - (10 if flame else 0), cy + 52, value, 24, color, 1.0 + i * 0.12, f"ro{i}")}
    {flame}''')
    return f'''
  <rect x="{x}" y="{y}" width="{w}" height="186" rx="14" fill="#0b1020" stroke="#c08457" stroke-opacity=".35"/>
  <text x="{x + 20}" y="{y + 24}" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="2.5" fill="#f3c98b">READOUTS</text>
  {"".join(cells)}'''


def render(s):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="GitHub stats for {s['user']}: {s['commits']} commits in the last year, {s['contributions']} total contributions, longest streak {s['longest']} days, current streak {s['current']}, {s['stars']} stars, {s['prs']} pull requests, {s['repos']} repositories">
  <defs>
    <linearGradient id="copper" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#f0b98a"/><stop offset=".4" stop-color="#c88250"/><stop offset=".6" stop-color="#f0bf92"/><stop offset="1" stop-color="#a8653a"/>
    </linearGradient>
    <radialGradient id="knob"><stop offset="0" stop-color="#ffe2bf"/><stop offset="1" stop-color="#a8653a"/></radialGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <style>
      .needle {{ transform: rotate(-90deg); animation: sweep 2.2s cubic-bezier(.3,.7,.3,1) forwards; }}
      .jitter {{ animation: jitter 2.4s ease-in-out 3s infinite; }}
      .arc {{ animation: arc 2.2s cubic-bezier(.3,.7,.3,1) forwards; }}
      .reel {{ font-family: {MONO}; font-weight: 800; text-anchor: middle; animation: roll 1.8s cubic-bezier(.2,.8,.2,1) both; }}
      .bar {{ transform: scaleX(0); animation: grow 1.1s cubic-bezier(.2,.8,.2,1) forwards; }}
      .fade {{ opacity: 0; animation: fade .6s ease-out forwards; }}
      .led {{ animation: led 2s ease-in-out infinite; }}
      .flame {{ animation: flicker .5s ease-in-out infinite alternate; }}
      .scan {{ animation: scan 6s linear infinite; }}
      @keyframes sweep {{ 0% {{ transform: rotate(-90deg); }} 70% {{ transform: rotate(calc(var(--to) + 6deg)); }} 85% {{ transform: rotate(calc(var(--to) - 2deg)); }} 100% {{ transform: rotate(var(--to)); }} }}
      @keyframes jitter {{ 0%, 100% {{ transform: rotate(0); }} 30% {{ transform: rotate(1.4deg); }} 60% {{ transform: rotate(-1deg); }} }}
      @keyframes arc {{ to {{ stroke-dashoffset: var(--off); }} }}
      @keyframes roll {{ from {{ transform: translateY(0); }} to {{ transform: translateY(var(--to)); }} }}
      @keyframes grow {{ to {{ transform: scaleX(1); }} }}
      @keyframes fade {{ to {{ opacity: 1; }} }}
      @keyframes led {{ 50% {{ opacity: .25; }} }}
      @keyframes flicker {{ from {{ transform: scale(1, 1); }} to {{ transform: scale(.88, 1.12); }} }}
      @keyframes scan {{ from {{ transform: translateX(-120px); }} to {{ transform: translateX({W + 120}px); }} }}
      @media (prefers-reduced-motion: reduce) {{
        * {{ animation: none !important; }} .needle {{ transform: rotate(var(--to)); }} .arc {{ stroke-dashoffset: var(--off); }}
        .reel {{ transform: translateY(var(--to)); }} .bar {{ transform: none; }} .fade {{ opacity: 1; }}
      }}
    </style>
  </defs>

  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="#070b16" stroke="#c08457" stroke-opacity=".45"/>
  <rect x="1" y="1" width="{W - 2}" height="44" rx="18" fill="url(#copper)"/>
  <rect x="1" y="30" width="{W - 2}" height="15" fill="url(#copper)"/>
  <rect class="scan" x="0" y="1" width="80" height="44" fill="#fff7ed" fill-opacity=".25"/>
  <rect x="1" y="44" width="{W - 2}" height="2" fill="#3a1f10"/>
  <text x="24" y="29" font-family="{SANS}" font-size="15" font-weight="800" letter-spacing="2" fill="#2b170b">TELEMETRY</text>
  <text x="152" y="29" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" fill="#5a3218">@{s['user'].upper()} · ONLINE SINCE {s['since']:%b %Y}</text>
  <circle class="led" cx="{W - 150}" cy="23" r="5" fill="#16a34a"/>
  <text x="{W - 24}" y="28" text-anchor="end" font-family="{MONO}" font-size="10.5" font-weight="700" letter-spacing="1.5" fill="#2b170b">ALL SYSTEMS GO</text>

  {gauge(160, 182, s["commits"], "COMMITS", "last 12 months", "#7dd3fc", 0.3, "g1")}
  {gauge(450, 182, s["contributions"], "CONTRIBUTIONS", f"since {s['since']:%b %d, %Y}", "#f3c98b", 0.5, "g2")}
  {gauge(740, 182, s["longest"], "LONGEST STREAK", "days in a row", "#4ade80", 0.7, "g3")}

  {languages_block(20, 284, 470, s["languages"])}
  {readouts(500, 284, 380, s)}
</svg>
'''


if __name__ == "__main__":
    user, out = sys.argv[1], sys.argv[2]
    stats = collect(user)
    with open(out, "w", encoding="utf-8") as f:
        f.write(render(stats))
    print(f"wrote {out}", {k: v for k, v in stats.items() if k != "languages"})

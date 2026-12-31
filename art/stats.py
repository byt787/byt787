"""Draws the stats card from the contribution graph of the profile: python art/stats.py <folder>
.github/workflows/stats.yml runs it every few hours and puts the result into the branch "stats"."""
import datetime, re, sys, urllib.request
from pixel import *

USER = "milka161"
def days():
    """The number above the graph, and (day, contributions) for every day in it. GitHub sometimes answers with an older state, so ask more than once."""
    page = urllib.request.urlopen(urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read().decode()
    tips = {i: 0 if n == "No" else int(n.replace(",", "")) for i, n in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>\s*(No|[\d,]+) contributions? on', page)}
    out = []
    for td in re.findall(r"<td[^>]*data-date[^>]*>", page): out.append((datetime.date.fromisoformat(re.search(r'data-date="([^"]+)"', td)[1]), tips[re.search(r'\bid="([^"]+)"', td)[1]]))
    total = int(re.search(r"([\d,]+)\s+contributions?\s+in the last year", page)[1].replace(",", ""))
    if len(out) < 360 or sum(n for _, n in out) != total: sys.exit(f"the page looks different than expected: {len(out)} days, {total} contributions")
    return total, sorted(out)

def streaks(days):
    """The current and the longest run of days, each as (length, first day, last day)."""
    if not days[-1][1]: today, days = days[-1][0], days[:-1]     # today may still come
    else: today = days[-1][0]
    best = (0, today, today); run = []
    for day, n in days:
        run = run + [day] if n else []
        if len(run) > best[0]: best = (len(run), run[0], run[-1])
    return (len(run), run[0], run[-1]) if run else (0, today, today), best

def date(d): return f"{d:%b} {d.day}" + ("" if d.year == datetime.date.today().year else f", {d.year}")
def span(s): return date(s[1]) if s[1] == s[2] else f"{date(s[1])} - {date(s[2])}"

FIRE = ("M1.5 .67S2.24 3.32 2.24 5.47C2.24 7.53.89 9.2-1.17 9.2-3.23 9.2-4.79 7.53-4.79 5.47L-4.76 5.11C-6.78 7.51-8 10.62-8 13.99-8 18.41-4.42 22 0 22S8 18.41 8 13.99C8 8.6 5.41 3.79 1.5.67Z"
        "M-.29 19C-2.07 19-3.51 17.6-3.51 15.86-3.51 14.24-2.46 13.1-.7 12.74 1.07 12.38 2.9 11.53 3.92 10.16 4.31 11.45 4.51 12.81 4.51 14.2 4.51 16.85 2.36 19-.29 19Z")
DATES = {'day': "#8a5a2b", 'night': "#8fa9bd"}

def card(folder):
    """Three columns with a ring around the current streak, after github.com/DenverCoder1/github-readme-streak-stats (MIT)."""
    total, d = max(days() for _ in range(3)); now, best = streaks(d); W, H = 820, 195
    cols = [(f"{total:,}", "Total Contributions", f"{date(d[0][0])} - Present"), (f"{now[0]:,}", "Current Streak", span(now)), (f"{best[0]:,}", "Longest Streak", span(best))]
    for th, t in THEMES.items():
        def text(x, y, size, col, s, wait, bold=False): return f'<text class="f" style="animation-delay:{wait}s" x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{col}">{s}</text>'
        out = ["<style>text{font-family:'Segoe UI',Ubuntu,sans-serif;text-anchor:middle}@keyframes f{from{opacity:0}}.f{animation:f .5s linear backwards}@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>",
               f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" fill="{t["panel"]}" stroke="{t["frame"]}"/><path stroke="{t["frame"]}" d="M273.5 28v142M546.5 28v142"/>',
               f'<circle class="f" style="animation-delay:.4s" cx="410" cy="71" r="40" fill="none" stroke="{t["letter"]}" stroke-width="5"/><ellipse cx="410" cy="32" rx="13" ry="18" fill="{t["panel"]}"/>',
               f'<g class="f" style="animation-delay:.6s"><path transform="translate(410 19.5)" fill="{t["shade"] if th == "night" else t["light"]}" d="{FIRE}"/></g>']
        for k, (num, label, when) in enumerate(cols):
            x = (137, 410, 683)[k]; low = 24 if k == 1 else 0; wait = .6 + k * .3
            out += [text(x, 80, 28, t['letter'], num, wait, True), text(x, 116 + low, 14, t['text'], label, wait + .1, k == 1), text(x, 146 + low * 5 // 6, 12, DATES[th], when, wait + .2)]
        save("stats", th, W, H, "; ".join(f"{b}: {a}, {c}" for a, b, c in cols), out, folder)
    print(cols)

card(sys.argv[1])

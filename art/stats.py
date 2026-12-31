"""Draws the stats card from the contribution graph of the profile: python art/stats.py <folder>
.github/workflows/stats.yml runs it every few hours and puts the result into the branch "stats"."""
import datetime, re, sys, urllib.request
from pixel import *

USER = "milka161"
GRASS = {'day': ("#78b566", "#5c9a55", "#4a7f49"), 'night': ("#2f6f5a", "#1f4a3e", "#16352f")}

def days():
    """The number above the graph, and (day, contributions) for every day in it."""
    page = urllib.request.urlopen(urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read().decode()
    tips = {i: 0 if n == "No" else int(n.replace(",", "")) for i, n in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>\s*(No|[\d,]+) contributions? on', page)}
    out = []
    for td in re.findall(r"<td[^>]*data-date[^>]*>", page): out.append((datetime.date.fromisoformat(re.search(r'data-date="([^"]+)"', td)[1]), tips[re.search(r'\bid="([^"]+)"', td)[1]]))
    total = int(re.search(r"([\d,]+)\s+contributions?\s+in the last year", page)[1].replace(",", ""))
    if len(out) < 360 or sum(n for _, n in out) != total: sys.exit(f"the page looks different than expected: {len(out)} days, {total} contributions")
    return total, sorted(out)

def streaks(days):
    best = run = 0
    for _, n in days: run = run + 1 if n else 0; best = max(best, run)
    now = 0
    for _, n in reversed(days if days[-1][1] else days[:-1]):     # today may still come
        if not n: break
        now += 1
    return now, best

def card(folder):
    total, d = days(); now, best = streaks(d); weeks = {}
    for day, n in d: s = day - datetime.timedelta(days=(day.weekday() + 1) % 7); weeks[s] = weeks.get(s, 0) + n
    bars = [weeks[k] for k in sorted(weeks)]; top = max(bars) or 1; cols = [(f"{total}", "contributions"), (f"{sum(n > 0 for _, n in d)}", "active days"), (f"{now}", "day streak"), (f"{best}", "longest streak")]
    for th, t in THEMES.items():
        W, H = 1300, 344; out = box(W, H, t)
        for k, (num, text) in enumerate(cols):
            x = 40 + k * 312; out += [letters(num, x, 36, 9, title(t)), letters(text, x, 118, 4, [t['text']])]
            if k: out.append(f'<path fill="{t["frame"]}" d="M{x - 28} 36h4v112h-4z"/>')
        blade, grass, soil = GRASS[th]; base = H - 8; w = 1284 // len(bars); x = 8; rest = 1284 - w * len(bars); p = {blade: [], grass: [], soil: []}
        for i, n in enumerate(bars):    # one hill per week
            b = w + (i < rest); h = 24 + round((n / top) ** .6 * 112 / 8) * 8; y = base - h
            p[blade].append(f"M{x} {y}h{b}v8h-{b}z"); p[grass].append(f"M{x} {y + 8}h{b}v{h - 8}h-{b}z"); p[soil].append(f"M{x} {base - 8}h{b}v8h-{b}z"); x += b
        out += [f'<path shape-rendering="crispEdges" fill="{c}" d="{"".join(q)}"/>' for c, q in p.items()]
        save("stats", th, W, H, "in the last year: " + ", ".join(a + " " + b for a, b in cols), out, folder)
    print(cols)

card(sys.argv[1])

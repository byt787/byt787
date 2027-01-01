"""Once a day: writes stars and mod downloads into art/numbers.csv and redraws the "lately" card: python art/lately.py
.github/workflows/lately.yml runs it. A second run on the same day does nothing."""
import csv, datetime, html, json, os, re, urllib.request
from pixel import *

USER = "milka161"
SKIP = {USER, "daily-code"}                 # the profile itself and the practice log are not news
FILE = os.path.join(here, "numbers.csv")

def api(path):
    head = {"User-Agent": USER, "Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"): head["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    return json.load(urllib.request.urlopen(urllib.request.Request("https://api.github.com/" + path, headers=head), timeout=60))

def clean(s, room):
    """Only what the pixel letters can show, cut at a word if it is too long."""
    s = re.sub(r"\s+", " ", "".join(c if c in G else " " for c in s.lower())).strip()
    if width(s) <= room: return s
    while " " in s and width(s + "...") > room: s = s.rsplit(" ", 1)[0]
    while width(s + "...") > room: s = s[:-1]
    return s + "..."

def day(d): return f"{d:%b} {d.day}".lower()

today = datetime.datetime.now(datetime.timezone.utc).date()
rows = list(csv.reader(open(FILE, encoding="utf-8")))
if rows[-1][0] == str(today): raise SystemExit("already done today")

repos = [r for r in api(f"users/{USER}/repos?per_page=100") if not r["fork"] and not r["private"]]
stars = sum(r["stargazers_count"] for r in repos)
downloads = sum(a["download_count"] for r in repos for rel in api(f"repos/{r['full_name']}/releases?per_page=100") for a in rel["assets"])
news = []
for r in sorted((r for r in repos if r["name"] not in SKIP and r["size"]), key=lambda r: r["pushed_at"], reverse=True)[:4]:
    c = api(f"repos/{r['full_name']}/commits?per_page=1")[0]["commit"]
    news.append((r["name"], c["message"].splitlines()[0], datetime.date.fromisoformat(c["committer"]["date"][:10])))

rows.append([str(today), str(stars), str(downloads)])
csv.writer(open(FILE, "w", encoding="utf-8", newline=""), lineterminator="\n").writerows(rows)

total = f"{downloads} mod downloads, {stars} stars"
label = html.escape("lately: " + "; ".join(f"{n}, {day(d)}: {m}" for n, m, d in news) + f". {total}", quote=True)
for th, t in THEMES.items():
    W, H = 1300, 130 + 44 * len(news); out = box(W, H, t) + [letters("lately", 40, 34, 7, title(t)), letters(total, W - 40 - width(total) * 3.5, 48, 3.5, [t['text']])]
    for k, (name, msg, d) in enumerate(news):
        y = 116 + k * 44
        out += [letters(day(d), 40, y, 3.5, [t['text']]), letters(clean(name, 90), 180, y, 3.5, [t['letter']]), letters(clean(msg, (W - 40 - 530) / 3.5), 530, y, 3.5, [t['text']])]
    save("lately", th, W, H, label, out)
print(rows[-1], news)

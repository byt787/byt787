"""Draws the header of the profile, by day and by night: python art/scene.py"""
import math, os, random
W, H, S = 240, 84, 4            # cells, and the size of one cell in the picture
GROUND, UNIT = 70, 4            # row of the ground, cells per letter block
here = os.path.dirname(os.path.abspath(__file__))

FONT = {
 'm': ["", "", "####.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"], 'i': ["#", ".", "#", "#", "#", "#", "#"], 'l': ["#", "#", "#", "#", "#", "#", "#"],
 'k': ["#...", "#...", "#..#", "#.#.", "##..", "#.#.", "#..#"], 'a': ["", "", "###.", "...#", ".###", "#..#", ".###"], '_': ["", "", "", "", "", "", "######"],
 '1': [".#.", "##.", ".#.", ".#.", ".#.", ".#.", "###"], '6': [".##.", "#...", "#...", "###.", "#..#", "#..#", ".##."]}
SIT = [".oo.....", ".ogo....", ".ogpoooo", ".ogggggd", "oggggggd", "oggggggg", "oggkeggg", "oggkkggw", "ogggggwp", "oggggwww", ".ogggwwo", "..oooggw",
       "...ogggw", "...oggww", "..ogggww", "..oddgww", "..ogggww", "..oddogw", "..oggoww", "..owwoww", "..oooooo"]
TAIL = [["....oo.", "...owwo", "...oggo", "....odo", "....ogo", "oo.oggo", "ggoddo.", "gggggo.", "ooooo.."],
        [".oo....", "owwo...", "oggo...", "oddo...", ".oggo..", "oooddo.", "gggggo.", "ggggo..", "oooo..."]]
SLEEP = ["............oooooo......", "..o...o...oogdggdgoo....", ".ogo.ogo.ogggdggdgggo...", ".ogooogoogggdggdggggdo..", "oggdgdggogggggggggggggo.", "ogggggggoggggggggggggdgo",
         "ogooggoogggggggggggggggo", "ogggppggwggggggggggggdgo", "owwwwwwwogoooooooogggggo", ".owwwwwogwwggdggdgggggo.", "..oooooooooooooooooooo.."]
ZED = ["###", "..#", ".#.", "#..", "###"]

THEMES = {
 'day': dict(sky=["#8fc7e8", "#a9d6ea", "#c6e4e6", "#e6eedb", "#f8ecc9"], far="#a5cbb9", near="#74ab8b", tree=["#2f6b4f", "#3d8260", "#27543f"], trunk="#6b4a35", grass="#5c9a55", blade="#78b566", soil="#4a7f49",
             letter="#c9403c", light="#e8695c", shade="#8e2830", cat=dict(o="#2c2a33", g="#8e929c", d="#646873", w="#fbf6ec", p="#e58f93", k="#2c2a33", e="#ffffff")),
 'night': dict(sky=["#0b1424", "#0f1c30", "#14283f", "#1b374c", "#254a57"], far="#17303f", near="#112632", tree=["#0c1e26", "#12303a", "#081419"], trunk="#0a1418", grass="#16352f", blade="#1f4a3e", soil="#0f2723",
             letter="#ffd27a", light="#fff0bf", shade="#c98a3c", cat=dict(o="#0a0f18", g="#7d8595", d="#565d6e", w="#e4e2dc", p="#c97f86", k="#0a0f18", e="#ffffff"))}

class Layer:
    """Cells of one colour each, written as one path per colour."""
    def __init__(self): self.c = {}
    def put(self, x, y, col):
        if 0 <= x < W * 2 and 0 <= y < H: self.c[int(x), int(y)] = col
    def rect(self, x, y, w, h, col): [self.put(x + i, y + j, col) for i in range(w) for j in range(h)]
    def art(self, x, y, rows, pal): [self.put(x + i, y + j, pal[ch]) for j, r in enumerate(rows) for i, ch in enumerate(r) if ch in pal]
    def svg(self, attrs=""):
        runs = {}
        for (x, y) in sorted(self.c, key=lambda p: (p[1], p[0])):
            col = self.c[x, y]
            if self.c.get((x - 1, y)) == col: continue
            n = 1
            while self.c.get((x + n, y)) == col: n += 1
            runs.setdefault(col, []).append(f"M{x} {y}h{n}v1h-{n}z")
        return f"<g{' ' + attrs if attrs else ''}>" + "".join(f'<path fill="{c}" d="{"".join(p)}"/>' for c, p in runs.items()) + "</g>"

def sky(t):
    l = Layer(); n = len(t['sky']); bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    for y in range(GROUND):
        for x in range(W):
            f = y / GROUND * (n - 1); i = int(f); part = max(0, min(1, (f - i - .3) / .4))
            l.put(x, y, t['sky'][min(n - 1, i + (part > (bayer[y % 4][x % 4] + .5) / 16))])
    return l

def spruce(l, x, base, h, t):
    l.rect(x - 1, base - 4, 3, 5, t['trunk'])
    for j in range(h):
        y = base - 4 - h + j; step = j % 6; w = 1 + int(j / h * h * .20) + step * .55
        for i in range(-int(w), int(w) + 1): l.put(x + i, y, t['tree'][1] if i < -w * .25 and step < 4 else t['tree'][2] if i > w * .55 or step == 5 else t['tree'][0])

def scene(name):
    t = THEMES[name]; rnd = random.Random(161); night = name == 'night'; out = [sky(t).svg()]
    if night:
        for g in range(3):
            l = Layer()
            for _ in range(17):
                x, y = rnd.randrange(W), rnd.randrange(44)
                if abs(x - 196) > 11 or y > 25: l.put(x, y, "#dfe9f2" if rnd.random() < .6 else "#8fa9bd")
            out.append(l.svg(f'class="star s{g}"'))
        l = Layer()
        for y in range(-7, 8):
            for x in range(-7, 8):
                if x * x + y * y <= 52 and (x - 4) ** 2 + (y + 2) ** 2 > 40: l.put(196 + x, 14 + y, "#f4ecd0")
        out.append(l.svg()); l = Layer(); [l.put(60 + i, 8 + i // 2, "#ffffff" if i > 7 else "#7f9bb0") for i in range(11)]; out.append(l.svg('class="shoot"'))
    else:
        l = Layer()
        for y in range(-8, 9):
            for x in range(-8, 9):
                if x * x + y * y <= 68: l.put(196 + x, 14 + y, "#fff3c4" if x * x + y * y <= 44 else "#ffe08a")
        out.append(l.svg())
        for k, (cx, cy, cls) in enumerate([(14, 11, 'c0'), (92, 6, 'c1'), (150, 19, 'c0')]):
            l = Layer()
            for ox, oy, w, h in [(0, 4, 26, 3), (4, 2, 16, 2), (8, 0, 8, 2)]: l.rect(cx + ox, cy + oy, w, h, "#ffffff")
            l.rect(cx + 2, cy + 7, 20, 1, "#dfeaea"); out.append(l.svg(f'class="{cls}"'))
    l = Layer()
    for x in range(W):
        a = int(GROUND - 13 - 6 * math.sin(x / 31 + .6) - 3 * math.sin(x / 13)); b = int(GROUND - 5 - 4 * math.sin(x / 23 + 2.4) - 2 * math.sin(x / 9))
        l.rect(x, a, 1, GROUND - a, t['far']); l.rect(x, b, 1, GROUND - b, t['near'])
    for x, h, dy in [(7, 34, 0), (31, 25, 0), (19, 47, 2), (212, 29, 0), (234, 37, 0), (222, 50, 2)]: spruce(l, x, GROUND + dy - 1, h, t)
    l.rect(0, GROUND, W, H - GROUND, t['grass']); l.rect(0, GROUND, W, 1, t['blade'])
    for y in range(GROUND + 6, H):
        for x in range(W):
            if y > GROUND + 8 or (x + y * 2) % 4 == 0 and y > GROUND + 6: l.put(x, y, t['soil'])
    for _ in range(70):
        x, y = rnd.randrange(W), rnd.randrange(GROUND + 2, H - 1); l.put(x, y, t['blade']); l.put(x + 1, y - 1, t['blade'])
    out.append(l.svg())

    l = Layer(); word = "milka_161"; x = (W - sum(len(FONT[c][-1]) + 1 for c in word) * UNIT + UNIT) // 2; top = GROUND + 1 - 7 * UNIT; bed = 0
    for ch in word:
        if ch == '_': bed = x
        rows = [r.ljust(9, '.') for r in FONT[ch]] + ['.' * 9]
        for j in range(7):
            for i in range(9):
                if rows[j][i] != '#': continue
                X, Y = x + i * UNIT, top + j * UNIT; l.rect(X, Y, UNIT, UNIT, t['letter'])
                if j == 0 or rows[j - 1][i] != '#': l.rect(X, Y, UNIT, 1, t['light'])
                if rows[j + 1][i] != '#': l.rect(X, Y + UNIT - 1, UNIT, 1, t['shade'])
        x += (len(FONT[ch][-1]) + 1) * UNIT
    out.append(l.svg()); floor = GROUND + 1 - UNIT; cat = t['cat']
    if night:
        l = Layer(); l.art(bed, floor - len(SLEEP) + 1, SLEEP, cat); out.append(l.svg())
        for k in range(3): l = Layer(); l.art(bed + 1 + k * 3, floor - 19 - k * 7, ZED, {'#': "#cfe0ea"}); out.append(l.svg(f'class="z z{k}"'))
    else:
        full = [r + r[::-1] for r in SIT]; full[6] = full[6][:8] + "gggkeggo"; cx, cy = bed + 1, floor - len(SIT) + 1
        for k in (0, 1): l = Layer(); l.art(cx + 13, floor - 8, TAIL[k], cat); out.append(l.svg(f'class="t{k}"'))
        l = Layer(); l.art(cx, cy, full, cat); out.append(l.svg())
        l = Layer(); l.rect(cx + 3, cy + 6, 2, 2, cat['g']); l.rect(cx + 11, cy + 6, 2, 2, cat['g']); l.rect(cx + 3, cy + 7, 2, 1, cat['o']); l.rect(cx + 11, cy + 7, 2, 1, cat['o']); out.append(l.svg('class="blink"'))
    css = ("@keyframes tw{0%,100%{opacity:1}50%{opacity:.25}}.star{animation:tw 5s steps(4) infinite}.s1{animation-delay:-1.7s}.s2{animation-delay:-3.3s;animation-duration:7s}"
           "@keyframes z{0%{opacity:0;transform:translate(0,3px)}20%,60%{opacity:1}100%{opacity:0;transform:translate(2px,-3px)}}.z{animation:z 4.5s steps(6) infinite}.z1{animation-delay:.8s}.z2{animation-delay:1.6s}"
           "@keyframes sh{0%,92%{opacity:0;transform:translate(0,0)}93%{opacity:1}97%,100%{opacity:0;transform:translate(56px,28px)}}.shoot{animation:sh 13s linear infinite}" if night else
           "@keyframes a{0%{opacity:1}50%,100%{opacity:0}}.t0,.t1{animation:a 1.8s step-end infinite}.t1{animation-delay:-.9s}@keyframes b{0%{opacity:0}96%,100%{opacity:1}}.blink{animation:b 4.7s step-end infinite}"
           "@keyframes d{from{transform:translate(-14px,0)}to{transform:translate(18px,0)}}.c0{animation:d 60s steps(32) infinite alternate}.c1{animation:d 85s steps(32) infinite alternate-reverse}")
    still = "@media(prefers-reduced-motion:reduce){*{animation:none!important}.shoot,.blink,.t1{opacity:0}}"
    label = "milka_161 in big pixel letters, " + ("a cat sleeps on the underscore under the night sky" if night else "a cat sits on the underscore on a sunny day")
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W * S}" height="{H * S}" shape-rendering="crispEdges" role="img" aria-label="{label}"><style>{css}{still}</style>{"".join(out)}</svg>'
    open(os.path.join(here, name + ".svg"), "w", encoding="utf-8", newline="\n").write(svg); print(name, len(svg) // 1024, "KB")

if __name__ == '__main__':
    for n in THEMES: scene(n)

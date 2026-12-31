"""Draws the cards of the mods, by day and by night: python art/cards.py (needs Pillow)"""
import base64, io, os
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))

# 9 rows per letter: 7 above the line, 2 below
G = {
 'a': "|| ##|   #| ###|#  #| ###", 'b': "#|#|###|#  #|#  #|#  #|###", 'c': "|| ###|#|#|#| ###", 'd': "   #|   #| ###|#  #|#  #|#  #| ###", 'e': "|| ##|#  #|####|#| ###",
 'f': " ##|#|###|#|#|#|#", 'g': "|| ###|#  #|#  #|#  #| ###|   #|###", 'h': "#|#|###|#  #|#  #|#  #|#  #", 'i': "#||#|#|#|#|#", 'j': "  #||  #|  #|  #|  #|  #|# #| #",
 'k': "#|#|#  #|# #|##|# #|#  #", 'l': "#|#|#|#|#|#|#", 'm': "||####|# # #|# # #|# # #|# # #", 'n': "||###|#  #|#  #|#  #|#  #", 'o': "|| ##|#  #|#  #|#  #| ##",
 'p': "||###|#  #|#  #|#  #|###|#|#", 'q': "|| ###|#  #|#  #|#  #| ###|   #|   #", 'r': "||# ##|##|#|#|#", 's': "|| ###|#| ##|   #|###", 't': " #| #|###| #| #| #|  #",
 'u': "||#  #|#  #|#  #|#  #| ###", 'v': "||#   #|#   #| # #| # #|  #", 'w': "||# # #|# # #|# # #|# # #| # #", 'x': "||#   #| # #|  #| # #|#   #", 'y': "||#  #|#  #|#  #|#  #| ###|   #|###",
 'z': "||####|   #| ##|#|####", '-': "||||###", '.': "||||||#", ',': "|||||| #| #|#", ' ': "  "}
G = {c: [r.ljust(max(map(len, g.split('|')))) for r in (g.split('|') + [''] * 9)[:9]] for c, g in G.items()}

THEMES = {
 'day': dict(frame="#c98a3c", edge="#8a5a2b", panel="#f8ecc9", low="#eddcae", letter="#c9403c", light="#e8695c", shade="#8e2830", text="#4a3a30"),
 'night': dict(frame="#254a57", edge="#17303f", panel="#0f1c30", low="#0b1424", letter="#ffd27a", light="#fff0bf", shade="#c98a3c", text="#cfe0ea")}
CARDS = {
 'woodfarm': ["cuts down big spruces, replants", "them and sleeps at night"], 'smoking-mod': ["smoke rings, emotes and a radio.", "soap bubbles for non-smokers"],
 'graffiti': ["spray cans for every wall. the", "whole server sees your art"], 'hotbar-cat': ["a tiny cat on your hotbar that", "begs for fish and naps"],
 'living-world': ["footprints, puddles, fireflies", "and wind in the trees"], 'death-replay': ["shows how you died, from the", "outside and in slow motion"],
 'schematic-builder': ["builds your litematica schematics by itself, block by block"]}
CROP = {'living-world': (150, 45, 640, 321)}
C = 4                           # size of one cell of the frame

def width(s): return sum(len(G[c][0]) + 1 for c in s) - 1

def letters(s, x, y, u, cols):
    """Text in cells of size u. With three colours it gets a lit and a shaded edge like the header."""
    runs = {}
    for ch in s:
        g = G[ch]; w = len(g[0])
        for j in range(9):
            for i in range(w):
                if g[j][i] != '#': continue
                X, Y = x + i * u, y + j * u; runs.setdefault(cols[0], []).append(f"M{X} {Y}h{u}v{u}h-{u}z")
                if len(cols) == 3:
                    if j == 0 or g[j - 1][i] != '#': runs.setdefault(cols[1], []).append(f"M{X} {Y}h{u}v1.5h-{u}z")
                    if j == 8 or g[j + 1][i] != '#': runs.setdefault(cols[2], []).append(f"M{X} {Y + u - 1.5}h{u}v1.5h-{u}z")
        x += (w + 1) * u
    return "".join(f'<path fill="{c}" d="{"".join(runs[c])}"/>' for c in cols if c in runs)

def notched(x, y, w, h, n, col):
    """A box whose corners are cut in n steps."""
    p = [f"M{x + n * C} {y}H{x + w - n * C}"] + [f"v{C}h{C}"] * n + [f"V{y + h - n * C}"] + [f"h-{C}v{C}"] * n + [f"H{x + n * C}"] + [f"v-{C}h-{C}"] * n + [f"V{y + n * C}"] + [f"h{C}v-{C}"] * n
    return f'<path fill="{col}" d="{"".join(p)}z"/>'

def card(name, theme):
    t = THEMES[theme]; text = CARDS[name]; wide = name == 'schematic-builder'; pic = Image.open(os.path.join(here, name + ".png")).convert("RGB")
    if name in CROP: pic = pic.crop(CROP[name]).point([round(255 * (v / 255) ** .72) for v in range(256)] * 3)   # the night is very dark
    W = 1300 if wide else 640; iw = W - 4 * C; ih = round(iw * pic.height / pic.width); u, s = 6, 3
    nx = 8 * C; ny = 2 * C + ih + 6 * C; H = ny + 9 * u + (3 * C if wide else 2 * C + len(text) * 11 * s) + 3 * C
    buf = io.BytesIO(); pic.save(buf, "JPEG", quality=88, subsampling=0); data = base64.b64encode(buf.getvalue()).decode()
    out = [notched(0, 0, W, H, 2, t['edge']), notched(C, C, W - 2 * C, H - 2 * C, 1, t['frame']), notched(2 * C, 2 * C, iw, H - 4 * C, 0, t['panel']),
           f'<path fill="{t["low"]}" d="M{2 * C} {H - 4 * C}h{iw}v{2 * C}h-{iw}z"/>',
           f'<image x="{2 * C}" y="{2 * C}" width="{iw}" height="{ih}" preserveAspectRatio="none" href="data:image/jpeg;base64,{data}"/>',
           f'<path fill="{t["frame"]}" d="M{2 * C} {2 * C + ih}h{iw}v{C}h-{iw}z"/>', letters(name, nx, ny, u, [t['letter'], t['light'], t['shade']])]
    if wide:
        third = iw / 3; out += [f'<path fill="{t["frame"]}" d="M{round(2 * C + third * k - 3)} {2 * C}h6v{ih}h-6z"/>' for k in (1, 2)]
        s = 3; out.append(letters(text[0], nx + width(name) * u + 9 * C, ny + 7 * u - 7 * s, s, [t['text']]))
        assert nx + width(name) * u + 9 * C + width(text[0]) * s < W - 4 * C
    else:
        for k, line in enumerate(text): assert width(line) * s < W - 2 * nx + 8, line; out.append(letters(line, nx, ny + 9 * u + 2 * C + k * 11 * s, s, [t['text']]))
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{name}: {" ".join(text)}">{"".join(out)}</svg>'
    os.makedirs(os.path.join(here, "cards"), exist_ok=True)
    open(os.path.join(here, "cards", f"{name}-{theme}.svg"), "w", encoding="utf-8", newline="\n").write(svg); print(name, theme, W, H, len(svg) // 1024, "KB")

for n in CARDS:
    for th in THEMES: card(n, th)

"""Draws everything between the header and the footer except the mods: python art/sections.py (needs Pillow)"""
import os, random
from PIL import Image
from pixel import *
import scene

COL = {'day': dict(slot="#b89c62", dark="#7d6438", bright="#fffaf0"), 'night': dict(slot="#2a4358", dark="#0a1220", bright="#4a6d80")}
INK = dict(w="#fbf6ec", k="#1c1e29", r="#e2583e", b="#3f7cc4", y="#f2c14b", o="#e8703a", d="#c9532a", t="#3f8f95", f="#e9d9c0", p="#d8478f", c="#2b5f9e", s="#b9bcc4")
ICON = {
 'java': ["....s..s....", "...s..s.....", "....s..s....", "............", ".rrrrrrrrr..", ".rrrrrrrrrrr", ".rrrrrrrrr.r", ".rrrrrrrrrrr", "..rrrrrrr...", "...rrrrr....", "............", ".ddddddddd.."],
 'python': ["...bbbbb....", "..bwbbbbb...", "..bbbbbbb...", "......bbb...", ".bbbbbbbb.y.", "bbbbbbbbb.yy", "bb.yyyyyyyyy", ".b.yyyyyyyy.", "...yyy......", "...yyyyyyy..", "...yyyyywy..", "....yyyyy..."],
 'c++': ["....bbbb....", "..bbbbbbbb..", ".bbbwwwwbbb.", "bbbwwbbwwbbb", "bbwwbbbbbbbb", "bbwwbbbwbbwb", "bbwwbbwwwwww", "bbwwbbbwbbwb", "bbbwwbbwwbbb", ".bbbwwwwbbb.", "..bbbbbbbb..", "....bbbb...."],
 'web': ["oooooodddddd", "oooooodddddd", "oowwwwwwwwdd", "oowwoodddddd", "oowwwwwwwwdd", "ooooooddwwdd", "oowwooddwwdd", "oowwwwwwwwdd", "oooowwwwdddd", ".oooooddddd.", "...oooddd...", ".....od....."],
 'git': [".....rr.....", "....rrrr....", "...rwrrrr...", "..rrrwrrrr..", ".rrrrwwrrrr.", "rrrrrwrwrrrr", "rrrrrwrrwrrr", ".rrrrwrrrrr.", "..rrwwwrrr..", "...rrwrrr...", "....rrrr....", ".....rr....."],
 'github': [".kk......kk.", ".kkk.kk.kkk.", ".kkkkkkkkkk.", "kkkkkkkkkkkk", "kkffffffffkk", "kfffkffkfffk", "kfffkffkfffk", "kkffffffffkk", ".kkkffffkkk.", "k..kkkkkk...", ".kkkkkkkk...", "...kk..kk..."],
 'gradle': ["............", ".......ttt..", "......ttttt.", ".ttttttttwtt", "tttttttttttt", "tttttttttt.t", "tttttttttt.t", "ttttttttt.tt", "ttt.ttt.....", "ttt.ttt.....", "ttt.ttt.....", "............"],
 'linux': ["....kkkk....", "...kkkkkk...", "...kwkkwk...", "...kyyyyk...", "...kkyykk...", "..kkwwwwkk..", "..kwwwwwwk..", ".kkwwwwwwkk.", ".kkwwwwwwkk.", "..kwwwwwwk..", ".yyywwwwyyy.", ".yyyy..yyyy."],
 'intellij': ["ppppppoooooo", "pkkkkkkkkkko", "pkwwwkwwwwko", "pkkwkkkkwkko", "pkkwkkkkwkko", "pkkwkkwkwkko", "pkwwwkkwwkko", "pkkkkkkkkkko", "pkkkkkkkkkko", "bkwwwwkkkkko", "bkkkkkkkkkko", "bbbbbbpppppp"],
 'vs code': ["........bbc.", ".......bbbcc", "bb....bbb.cc", "bbb..bbb..cc", ".bbbbbb...cc", "..bbbb....cc", "..bbbb....cc", ".bbbbbb...cc", "bbb..bbb..cc", "bb....bbb.cc", ".......bbbcc", "........bbc."]}
for n, rows in ICON.items(): assert len(rows) == 12 and all(len(r) == 12 for r in rows), n

def slot(x, y, u, name, theme):
    """An icon in a slot of the inventory."""
    c = COL[theme]; n = 12 * u + 6 * C; runs = {}
    for j, r in enumerate(ICON[name]):
        for i, ch in enumerate(r):
            if ch != '.': runs.setdefault(INK[ch], []).append(f"M{x + 3 * C + i * u} {y + 3 * C + j * u}h{u + .3}v{u + .3}h-{u + .3}z")
    return (f'<path fill="{c["dark"]}" d="M{x} {y}h{n}v{C}h-{n - C}v{n - C}h-{C}z"/><path fill="{c["bright"]}" d="M{x + n} {y + C}v{n - C}h-{n - C}v-{C}h{n - 2 * C}v-{n - 2 * C}z"/>'
            f'<path fill="{c["slot"]}" d="M{x + C} {y + C}h{n - 2 * C}v{n - 2 * C}h-{n - 2 * C}z"/>' + "".join(f'<path fill="{k}" d="{"".join(p)}"/>' for k, p in runs.items()))

def meadow(theme, seed, rows, trees):
    """A strip of the ground of the header, 260 cells wide."""
    t = dict(scene.THEMES[theme]); rnd = random.Random(seed); l = scene.Layer(); top = rows - 7
    if theme == 'night': t.update(tree=["#1d4a4c", "#2b6662", "#143538"], trunk="#3d2f29")   # there is no sky behind them
    for x, h in trees: scene.spruce(l, x, top - 1, h, t)
    l.rect(0, top, 260, 7, t['grass']); l.rect(0, top, 260, 1, t['blade'])
    for y in range(top + 4, rows):
        for x in range(260):
            if y > top + 5 or (x + y * 2) % 4 == 0: l.put(x, y, t['soil'])
    for _ in range(46): x, y = rnd.randrange(260), rnd.randrange(top + 1, rows - 1); l.put(x, y, t['blade']); l.put(x + 1, y - 1, t['blade'])
    for y in (top, rows - 1):
        for x in (0, 259): l.c.pop((x, y), None)
    return l

def heading(key, text, seed, trees):
    for th in THEMES:
        rows = 24; ground = (rows - 7) * 5; u = 7
        save("h-" + key, th, 1300, rows * 5, text, [f'<g transform="scale(5)" shape-rendering="crispEdges">{meadow(th, seed, rows, trees).svg()}</g>', letters(text, 30, ground + 5 - 7 * u, u, title(THEMES[th]))])

def intro():
    lines = ["i build things for fun: minecraft mods, little games,", "python tools and websites.", "certified cat person, communist, still learning :3"]
    for th, t in THEMES.items():
        W, H = 1300, 296; out = box(W, H, t) + [letters("hi, i'm milka", 40, 36, 8, title(t))]
        for k, l in enumerate(lines): assert width(l) * 5 < W - 80, l; out.append(letters(l, 40, 126 + k * 50, 5, [t['text']]))
        save("intro", th, W, H, "hi, i'm milka. " + " ".join(lines), out)

def inventory():
    big = [('java', "java", "minecraft mods"), ('python', "python", "tools, scripts"), ('c++', "c++", "opengl"), ('web', "html, css, js", "websites")]
    small = ['git', 'github', 'gradle', 'linux', 'intellij', 'vs code']
    for th, t in THEMES.items():
        W, H = 1300, 252; out = box(W, H, t); x = 36
        for icon, name, sub in big:
            out += [slot(x, 32, 5, icon, th), letters(name, x + 100, 42, 4, title(t)), letters(sub, x + 100, 84, 3, [t['text']])]; x += 310
        x = 36
        for name in small: out += [slot(x, 144, 4, name, th), letters(name, x + 86, 170, 3.5, [t['text']])]; x += 207
        save("inventory", th, W, H, "java, python, c++, html, css, js, " + ", ".join(small), out)

def project(name, icon, text):
    for th, t in THEMES.items():
        W, H = 640, 148; assert width(text) * 3 < 480
        save(name.replace('.', '-'), th, W, H, f"{name}: {text}", box(W, H, t) + [slot(32, 32, 5, icon, th), letters(name, 140, 42, 6, title(t)), letters(text, 140, 98, 3, [t['text']])])

def drawing():
    pic = Image.open(os.path.join(here, "drawing.jpg")).convert("RGB").crop((0, 20, 480, 596)); lines = ["digital art, on an xppen tablet without a", "display and a huion kamvas 16 with one.", "this is my first drawing on the xppen.", "the rest is in here."]
    for th, t in THEMES.items():
        W, H = 1300, 376; out = box(W, H, t) + [jpeg(pic, W - 8 - 300, 8, 300, 360), f'<path fill="{t["frame"]}" d="M{W - 312} 8h4v360h-4z"/>', letters("just_art", 40, 44, 8, title(t))]
        for k, l in enumerate(lines): assert width(l) * 4.5 < W - 380, l; out.append(letters(l, 40, 142 + k * 50, 4.5, [t['text']]))
        save("just_art", th, W, H, "just_art: " + " ".join(lines), out)

def footer():
    for th, t in THEMES.items():
        rows = 34; ground = rows - 7; l = meadow(th, 9, rows, [(8, 15), (19, 21), (242, 19), (252, 13)]); cat = scene.THEMES[th]['cat']; extra = ""; css = ""
        if th == 'night':
            l.art(118, ground - 10, scene.SLEEP, cat)
            for k in range(3): z = scene.Layer(); z.art(120 + k * 4, ground - 16 - k * 5, scene.ZED, {'#': "#cfe0ea"}); extra += z.svg(f'class="z z{k}"')
            css = "@keyframes z{0%{opacity:0;transform:translate(0,3px)}20%,60%{opacity:1}100%{opacity:0;transform:translate(2px,-3px)}}.z{animation:z 4.5s steps(6) infinite}.z1{animation-delay:.8s}.z2{animation-delay:1.6s}"
        else:
            full = [r + r[::-1] for r in scene.SIT]; full[6] = full[6][:8] + "gggkeggo"; l.art(122, ground - 20, full, cat)
            for k in (0, 1): z = scene.Layer(); z.art(135, ground - 8, scene.TAIL[k], cat); extra = z.svg(f'class="t{k}"') + extra
            css = "@keyframes a{0%{opacity:1}50%,100%{opacity:0}}.t0,.t1{animation:a 1.8s step-end infinite}.t1{animation-delay:-.9s}"
        a, b = "thanks for stopping by", "have a cat"; y = ground * 5 - 48
        save("footer", th, 1300, rows * 5, a + ", " + b, [f"<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.t1{{opacity:0}}}}</style>", f'<g transform="scale(5)" shape-rendering="crispEdges">{extra}{l.svg()}</g>',
             letters(a, 145, y, 4, title(t)), letters(b, 760, y, 4, title(t))])

heading("work", "stuff i work with", 1, [(212, 10), (221, 13), (243, 11), (252, 8)])
heading("stats", "a few stats", 2, [(202, 8), (236, 12), (247, 10)])
heading("mods", "things i made", 3, [(190, 9), (199, 12), (209, 8), (250, 11)])
heading("draw", "i also draw", 4, [(228, 11), (238, 8), (249, 13)])
intro(); inventory(); drawing(); footer()
project("python.projects", 'python', "small python experiments"); project("html.projects", 'web', "random web bits")

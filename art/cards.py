"""Draws the cards of the mods, by day and by night: python art/cards.py (needs Pillow)"""
import os, sys
from PIL import Image
from pixel import *

CARDS = {
 'woodfarm': ["cuts down big spruces, replants", "them and sleeps at night"], 'smoking-mod': ["smoke rings, emotes and a radio.", "soap bubbles for non-smokers"],
 'graffiti': ["spray cans for every wall. the", "whole server sees your art"], 'hotbar-cat': ["a tiny cat on your hotbar that", "begs for fish and naps"],
 'living-world': ["footprints, puddles, fireflies", "and wind in the trees"], 'death-replay': ["shows how you died, from the", "outside and in slow motion"],
 'schematic-builder': ["builds your litematica schematics by itself, block by block"],
 'byt-md': ["a whatsapp bot with games, stickers, music and picture cards"]}
CROP = {'living-world': (150, 45, 640, 321)}

def card(name, theme):
    t = THEMES[theme]; text = CARDS[name]; wide = name in ('schematic-builder', 'byt-md'); pic = Image.open(os.path.join(here, name + ".png")).convert("RGB")
    if name in CROP: pic = pic.crop(CROP[name]).point([round(255 * (v / 255) ** .72) for v in range(256)] * 3)   # the night is very dark
    W = 1300 if wide else 640; iw = W - 4 * C; ih = round(iw * pic.height / pic.width); u, s = 6, 3
    nx = 8 * C; ny = 2 * C + ih + 6 * C; H = ny + 9 * u + (3 * C if wide else 2 * C + len(text) * 11 * s) + 3 * C
    out = box(W, H, t) + [jpeg(pic, 2 * C, 2 * C, iw, ih),
           f'<path fill="{t["frame"]}" d="M{2 * C} {2 * C + ih}h{iw}v{C}h-{iw}z"/>', letters(name, nx, ny, u, title(t))]
    if wide:
        third = iw / 3; out += [f'<path fill="{t["frame"]}" d="M{round(2 * C + third * k - 3)} {2 * C}h6v{ih}h-6z"/>' for k in (1, 2)]
        s = 3; out.append(letters(text[0], nx + width(name) * u + 9 * C, ny + 7 * u - 7 * s, s, [t['text']]))
        assert nx + width(name) * u + 9 * C + width(text[0]) * s < W - 4 * C
    else:
        for k, line in enumerate(text): assert width(line) * s < W - 2 * nx + 8, line; out.append(letters(line, nx, ny + 9 * u + 2 * C + k * 11 * s, s, [t['text']]))
    save(name, theme, W, H, name + ": " + " ".join(text), out)

for n in sys.argv[1:] or CARDS:
    for th in THEMES: card(n, th)

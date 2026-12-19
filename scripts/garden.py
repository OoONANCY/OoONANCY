#!/usr/bin/env python3
"""A tiny pixel sunflower that grows on Nancy's GitHub commits.

Draws garden/garden-light.svg and garden/garden-dark.svg for the profile README.

  python scripts/garden.py                   # reads GitHub (needs GITHUB_TOKEN), then draws
  python scripts/garden.py --sample 12 4 46  # draws with sample numbers: week, streak, year

Standard library only, so the GitHub Action needs no installs.
"""
import datetime as dt
import json
import math
import os
import sys
import urllib.request

USER = "OoONANCY"
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "garden")

W, H = 830, 330
P = 6                 # one art pixel
CX, CY = 262, 126     # flower head centre
SOIL = 246            # top of the soil
T = 12                # loop length, seconds

THEMES = {
    "light": dict(
        card="#FFFDF7", card_line="#F0E4C6",
        sky=["#CFE5FF", "#DAEBFF", "#E6F2FF", "#F1F7FF"],
        frame="#0A0A0A", bar="#0A0A0A", bar_text="#FAFAFA",
        cloud="#FFFFFF", cloud_shade="#E3EEFB",
        sill="#EAD7B0", sill_line="#D6BD8B",
        label="#1F6FEB", key="#B7791F", value="#0A0A0A", cap="#6B6B6B",
        bubble="#FFFFFF", bubble_line="#0A0A0A", ink="#0A0A0A",
        meter_off="#E7DCC0", drop=["#9BE9A8", "#40C463", "#216E39"],
        plus="#1A7F37", shadow="#EADBB4", tile="#FFFFFF", pill="#FFF1C4",
        grass="#6CC27E", grass_dark="#3FA35B", spark="#FFFFFF", sub="#8C8C8C",
    ),
    "dark": dict(
        card="#0F0F0F", card_line="#262626",
        sky=["#0A1430", "#0D1A3B", "#112147", "#152853"],
        frame="#2A2A2A", bar="#171717", bar_text="#A1A1A1",
        cloud="#1E2E58", cloud_shade="#182649",
        sill="#3A2D20", sill_line="#4B3A29",
        label="#9ECBFF", key="#E0A93B", value="#FAFAFA", cap="#A1A1A1",
        bubble="#FAFAFA", bubble_line="#FAFAFA", ink="#0A0A0A",
        meter_off="#2B2B2B", drop=["#0E4429", "#26A641", "#39D353"],
        plus="#3FB950", shadow="#000000", tile="#151515", pill="#2A2111",
        grass="#2F7A45", grass_dark="#225C34", spark="#FFE7A3", sub="#7A7A7A",
    ),
}

FLOWER = dict(
    petal="#FFC531", petal_in="#F59E0B", petal_line="#B7791F",
    petal_dry="#E2B85C", petal_dry_in="#C98A2E",
    disc="#7A4A22", seed="#5C3517", eye="#141414", cheek="#FF8FA3",
    stem="#3FA35B", stem_dark="#2E7D45", leaf="#4CB86A", leaf_dark="#2E7D45",
    pot="#C8603A", pot_dark="#A84E2E", rim="#E07A4F", rim_light="#F29C74",
    soil="#4A2E17",
)

# --- 5x7 pixel font -------------------------------------------------------
FONT = {
    "a": [".....", ".....", ".###.", "....#", ".####", "#...#", ".####"],
    "b": ["#....", "#....", "#.##.", "##..#", "#...#", "#...#", "####."],
    "c": [".....", ".....", ".###.", "#....", "#....", "#...#", ".###."],
    "d": ["....#", "....#", ".##.#", "#..##", "#...#", "#...#", ".####"],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."],
    "f": ["..##.", ".#..#", ".#...", "###..", ".#...", ".#...", ".#..."],
    "g": [".....", ".####", "#...#", "#...#", ".####", "....#", ".###."],
    "h": ["#....", "#....", "#.##.", "##..#", "#...#", "#...#", "#...#"],
    "i": ["..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."],
    "j": ["...#.", ".....", "..##.", "...#.", "...#.", "#..#.", ".##.."],
    "k": ["#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."],
    "l": [".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#...#", "#...#"],
    "n": [".....", ".....", "#.##.", "##..#", "#...#", "#...#", "#...#"],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    "p": [".....", "####.", "#...#", "#...#", "####.", "#....", "#...."],
    "q": [".....", ".####", "#...#", "#...#", ".####", "....#", "....#"],
    "r": [".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    "t": [".#...", ".#...", "###..", ".#...", ".#...", ".#..#", "..##."],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"],
    "v": [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "w": [".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."],
    "x": [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "y": [".....", "#...#", "#...#", "#...#", ".####", "....#", ".###."],
    "z": [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    ",": [".....", ".....", ".....", ".....", ".....", "..#..", ".#..."],
    ".": [".....", ".....", ".....", ".....", ".....", ".....", "..#.."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    ":": [".....", ".....", "..#..", ".....", ".....", "..#..", "....."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    "@": [".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    " ": ["....."] * 7,
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def pixel_text(s, x, y, scale):
    """Path data for a string in the pixel font, top-left at x, y."""
    d = []
    for n, ch in enumerate(s.lower()):
        rows = FONT.get(ch, FONT["?"])
        ox = x + n * 6 * scale
        for r, row in enumerate(rows):
            c = 0
            while c < 5:
                if row[c] == "#":
                    start = c
                    while c < 5 and row[c] == "#":
                        c += 1
                    d.append(f"M{ox + start * scale} {y + r * scale}h{(c - start) * scale}v{scale}h-{(c - start) * scale}z")
                else:
                    c += 1
    return "".join(d)


def cells_path(cells, size=P):
    """Merge (x, y) pixel cells into horizontal runs, return path data."""
    rows = {}
    for x, y in cells:
        rows.setdefault(y, []).append(x)
    d = []
    for y in sorted(rows):
        xs = sorted(set(rows[y]))
        i = 0
        while i < len(xs):
            j = i
            while j + 1 < len(xs) and xs[j + 1] == xs[j] + size:
                j += 1
            d.append(f"M{xs[i]} {y}h{xs[j] - xs[i] + size}v{size}h-{xs[j] - xs[i] + size}z")
            i = j + 1
    return "".join(d)


def shape(rows, x, y, size=P, mark="#"):
    return [(x + c * size, y + r * size) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == mark]


# --- the flower --------------------------------------------------------------
def head_cells():
    """Return dict colour-key -> list of cell top-left points for the flower head."""
    out = {k: [] for k in ("line", "petal", "petal_in", "disc", "seed")}
    grid = {}
    for j in range(-10, 10):
        for i in range(-10, 10):
            x, y = i + 0.5, j + 0.5
            r = math.hypot(x, y)
            th = math.atan2(y, x)
            if r <= 3.6:
                grid[(i, j)] = "seed" if (i + j) % 2 == 0 and r > 2.9 else "disc"
            elif r <= 5.4 + 2.4 * abs(math.cos(6 * th)) ** 0.8:
                grid[(i, j)] = "petal_in" if r <= 4.9 else "petal"
    for (i, j), k in list(grid.items()):
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (i + di, j + dj) not in grid:
                grid.setdefault((i + di, j + dj), None)
    for (i, j), k in grid.items():
        out["line" if k is None else k].append((CX + i * P, CY + j * P))
    return out


def face():
    c = lambda i, j: (CX + i * P, CY + j * P)
    eyes = [c(-2, -2), c(-2, -1), c(1, -2), c(1, -1)]
    lids = [c(-2, -2), c(1, -2)]
    mouth = [c(-2, 1), c(1, 1), c(-1, 2), c(0, 2)]
    cheeks = [c(-3, 0), c(2, 0)]
    return eyes, lids, mouth, cheeks


LEAF_L = [
    ".....###",
    "...#####",
    ".#######",
    "########",
    ".####...",
]
LEAF_R = [r[::-1] for r in LEAF_L]
POT = [
    ".##############.",
    "################",
    ".##############.",
    ".##############.",
    "..############..",
    "..############..",
    "...##########...",
]

KEYFRAMES = """
@keyframes grow{0%,8%{transform:scaleY(0)}20%,86%{transform:scaleY(1)}96%,100%{transform:scaleY(0)}}
@keyframes leaf{0%,14%{transform:scale(0)}21%,84%{transform:scale(1)}90%,100%{transform:scale(0)}}
@keyframes bloom{0%,19%{transform:scale(0)}24%{transform:scale(1.18)}27%,82%{transform:scale(1)}88%,100%{transform:scale(0)}}
@keyframes sway{0%,30%{transform:rotate(0deg)}40%{transform:rotate(-5deg)}50%{transform:rotate(4deg)}60%{transform:rotate(-4deg)}70%{transform:rotate(3deg)}80%,100%{transform:rotate(0deg)}}
@keyframes hop{0%,27%{transform:translateY(0)}29%{transform:translateY(-8px)}31%{transform:translateY(0)}55%{transform:translateY(0)}57%{transform:translateY(-6px)}59%,100%{transform:translateY(0)}}
@keyframes blink{0%,39%{opacity:0}39.5%,41%{opacity:1}41.5%,64%{opacity:0}64.5%,66%{opacity:1}66.5%,100%{opacity:0}}
@keyframes b1{0%,29%{opacity:0;transform:scale(.6)}31%{opacity:1;transform:scale(1.05)}32%,47%{opacity:1;transform:scale(1)}48%,100%{opacity:0;transform:scale(1)}}
@keyframes b2{0%,48%{opacity:0;transform:scale(.6)}50%{opacity:1;transform:scale(1.05)}51%,65%{opacity:1;transform:scale(1)}66%,100%{opacity:0;transform:scale(1)}}
@keyframes b3{0%,66%{opacity:0;transform:scale(.6)}68%{opacity:1;transform:scale(1.05)}69%,82%{opacity:1;transform:scale(1)}83%,100%{opacity:0;transform:scale(1)}}
@keyframes drop{0%{opacity:1;transform:translateY(-200px)}8%{opacity:1;transform:translateY(0)}10%,100%{opacity:0;transform:translateY(0)}}
@keyframes plus{0%,8%{opacity:0;transform:translateY(0)}9%{opacity:1}20%,100%{opacity:0;transform:translateY(-26px)}}
@keyframes drift{from{transform:translateX(-14px)}to{transform:translateX(14px)}}
@keyframes fly{from{transform:translateX(0)}to{transform:translateX(620px)}}
@keyframes twinkle{0%,100%{opacity:1}50%{opacity:.25}}
@keyframes rays{0%,49.9%{opacity:1}50%,100%{opacity:0}}
@keyframes rays2{0%,49.9%{opacity:0}50%,100%{opacity:1}}
@keyframes fill{0%,22%{transform:scale(0)}26%,100%{transform:scale(1)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def bubble(lines, x, y, scale, theme, cls):
    tw = max(text_width(s, scale) for s in lines)
    lh = 9 * scale
    pad = 10
    w, h = tw + pad * 2, lh * len(lines) - 2 * scale + pad * 2
    t = THEMES[theme]
    # pixel bubble with notched corners and a tail toward the flower
    body = (f"M{x + 4} {y}h{w - 8}v4h4v{h - 8}h-4v4h-{w - 8}v-4h-4v-{h - 8}h4z")
    a = x + w - 44
    tail = f"M{a} {y + h}L{a + 16} {y + h}L{a + 32} {y + h + 16}Z"
    text = "".join(pixel_text(s, x + pad, y + pad + n * lh, scale) for n, s in enumerate(lines))
    origin = f"{x + w}px {y + h}px"
    return (f'<g class="{cls}" style="transform-origin:{origin}">'
            f'<path d="{body}" fill="{t["bubble"]}" stroke="{t["bubble_line"]}" stroke-width="3" shape-rendering="crispEdges"/>'
            f'<path d="{tail}" fill="{t["bubble"]}" stroke="{t["bubble_line"]}" stroke-width="3" stroke-linejoin="miter"/>'
            f'<rect x="{a + 2}" y="{y + h - 3}" width="13" height="5" fill="{t["bubble"]}"/>'
            f'<path d="{text}" fill="{t["ink"]}"/></g>')


def mood_of(week):
    if week == 0:
        return "droopy"
    if week < 10:
        return "happy"
    return "blooming"


def draw(theme, week, streak, year, updated):
    t = THEMES[theme]
    f = FLOWER
    mood = mood_of(week)
    dry = mood == "droopy"
    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
             f'aria-labelledby="t">')
    desc = (f"A tiny pixel sunflower that grows on Nancy's commits. It sprouts when a commit drops in, "
            f"says hi, I'm Nancy, I build AI agents, product owner at DataObserve. "
            f"It soaked up {week} contributions this week, is on a {streak} day streak, and is {year} cm tall.")
    o.append(f"<title id=\"t\">{desc}</title>")
    o.append("<style>"
             f".lbl{{font:700 11px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;letter-spacing:.16em;fill:{t['label']}}}"
             f".k{{font:600 10.5px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;letter-spacing:.12em;fill:{t['key']}}}"
             f".v{{font:400 13px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:{t['value']}}}"
             f".cap{{font:400 14px -apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;fill:{t['cap']}}}"
             f".big{{font:700 46px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:{t['value']}}}"
             f".mid{{font:700 22px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:{t['value']}}}"
             f".unit{{font:500 13px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:{t['cap']}}}"
             f".sub{{font:400 10.5px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:{t['sub']}}}"
             f".spk{{animation:twinkle 1.8s ease-in-out infinite}}"
             f".bird{{animation:fly 22s linear infinite}}"
             f".bar{{font:500 11px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:{t['bar_text']}}}"
             f".grow{{transform-origin:{CX}px {SOIL}px;animation:grow {T}s cubic-bezier(.3,.9,.4,1) infinite}}"
             f".leaf{{animation:leaf {T}s cubic-bezier(.3,1.6,.5,1) infinite}}"
             f".bloom{{transform-origin:{CX}px {CY}px;animation:bloom {T}s linear infinite}}"
             f".sway{{transform-origin:{CX}px {SOIL}px;animation:sway {T}s ease-in-out infinite}}"
             f".hop{{animation:hop {T}s ease-out infinite}}"
             f".blink{{opacity:0;animation:blink {T}s step-end infinite}}"
             f".b1{{animation:b1 {T}s ease-out infinite}}.b2{{opacity:0;animation:b2 {T}s ease-out infinite}}.b3{{opacity:0;animation:b3 {T}s ease-out infinite}}"
             f".drop{{opacity:0;animation:drop {T}s cubic-bezier(.5,0,.9,.6) infinite}}"
             f".plus{{opacity:0;animation:plus {T}s ease-out infinite}}"
             f".cl{{animation:drift 7s ease-in-out infinite alternate}}"
             f".tw{{animation:twinkle 2.4s ease-in-out infinite}}"
             f".r1{{animation:rays 1.6s step-end infinite}}.r2{{opacity:0;animation:rays2 1.6s step-end infinite}}"
             f".fill{{animation:fill {T}s cubic-bezier(.3,1.6,.5,1) infinite}}"
             + KEYFRAMES.replace("\n", "") + "</style>")

    # card
    o.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="{t["card"]}" stroke="{t["card_line"]}"/>')

    # window: title bar + sky
    wx, wy, ww, wh = 24, 24, 476, 282
    o.append(f'<rect x="{wx + 6}" y="{wy + 6}" width="{ww}" height="{wh}" fill="{t["shadow"]}"/>')
    o.append(f'<defs><clipPath id="win"><rect x="{wx}" y="{wy + 26}" width="{ww}" height="{wh - 26}"/></clipPath></defs>')
    band = (wh - 26) / len(t["sky"])
    for n, c in enumerate(t["sky"]):
        o.append(f'<rect x="{wx}" y="{wy + 26 + n * band:.0f}" width="{ww}" height="{band + 1:.0f}" fill="{c}"/>')
    for n in range(1, len(t["sky"])):
        yb = round(wy + 26 + n * band)
        dots = [(x, yb - 3) for x in range(wx, wx + ww, 6)] + [(x + 3, yb - 6) for x in range(wx, wx + ww, 12)]
        dots += [(x + 3, yb) for x in range(wx, wx + ww, 6)]
        dots = [(x, y) for x, y in dots if x + 3 <= wx + ww]
        up = [(x, y) for x, y in dots if y < yb]
        down = [(x, y) for x, y in dots if y >= yb]
        o.append(f'<path d="{cells_path(up, 3)}" fill="{t["sky"][n]}"/><path d="{cells_path(down, 3)}" fill="{t["sky"][n - 1]}"/>')
    o.append('<g clip-path="url(#win)" shape-rendering="crispEdges">')

    # sun or moon, top right
    sx, sy = 436, 70
    if theme == "light":
        sun = shape([".####.", "######", "######", "######", "######", ".####."], sx, sy)
        o.append(f'<path d="{cells_path(sun)}" fill="#FFD54A"/>')
        o.append(f'<path d="{cells_path(shape(["..###.", ".#####", ".#####"], sx, sy + 6))}" fill="#FFE07A"/>')
        r1 = [(sx + 15, sy - 12), (sx + 15, sy + 42), (sx - 12, sy + 15), (sx + 42, sy + 15)]
        r2 = [(sx - 9, sy - 9), (sx + 39, sy - 9), (sx - 9, sy + 39), (sx + 39, sy + 39)]
        o.append(f'<path class="r1" d="{cells_path(r1)}" fill="#FFD54A"/>')
        o.append(f'<path class="r2" d="{cells_path(r2)}" fill="#FFD54A"/>')
    else:
        moon = shape(["..###.", ".##...", "##....", "##....", ".##...", "..###."], sx, sy)
        o.append(f'<path d="{cells_path(moon)}" fill="#FFE7A3"/>')
        stars = [(60, 74), (120, 128), (196, 64), (330, 84), (392, 150), (470, 186), (300, 60), (84, 180)]
        for n, (x, y) in enumerate(stars):
            o.append(f'<rect class="tw" style="animation-delay:-{n * 0.37:.2f}s" x="{x}" y="{y}" width="3" height="3" fill="#FFFFFF"/>')

    # clouds
    cloud = ["..###...", ".######.", "########"]
    for n, (x, y) in enumerate(((56, 132), (330, 112))):
        cells = shape(cloud, x, y)
        shade = [(cx_, cy_) for cx_, cy_ in cells if cy_ == y + 2 * P]
        o.append(f'<g class="cl" style="animation-delay:-{n * 3.5}s"><path d="{cells_path(cells)}" fill="{t["cloud"]}"/>'
                 f'<path d="{cells_path(shade)}" fill="{t["cloud_shade"]}"/></g>')

    if theme == "light":
        bird = ["#...#", ".#.#."]
        for n, (x, y, d) in enumerate(((0, 96, 0), (22, 106, -0.6))):
            o.append(f'<g class="bird" style="animation-delay:{d - 4}s"><path d="{cells_path(shape(bird, wx - 60 + x, y, 3), 3)}" fill="#5B6B86"/></g>')

    # commit drops (GitHub contribution squares) and +1
    for n, (x, delay) in enumerate(((292, 0.0), (226, -5.3), (304, -8.6))):
        col = t["drop"][1 + n % 2]
        o.append(f'<g class="drop" style="animation-delay:{delay}s"><rect x="{x}" y="{SOIL - 12}" width="12" height="12" rx="2" fill="{col}"/></g>')
        o.append(f'<g class="plus" style="animation-delay:{delay}s"><path d="{pixel_text("+1", x + 16, SOIL - 30, 2)}" fill="{t["plus"]}"/></g>')

    # windowsill
    o.append(f'<rect x="{wx}" y="{SOIL + 42}" width="{ww}" height="{wh + wy - SOIL - 42}" fill="{t["sill"]}"/>')
    o.append(f'<rect x="{wx}" y="{SOIL + 42}" width="{ww}" height="3" fill="{t["sill_line"]}"/>')
    tuft = ["#.#", "###"]
    for x in (48, 96, 150, 372, 420, 466):
        o.append(f'<path d="{cells_path(shape(tuft, x, SOIL + 42 - 2 * 3, 3), 3)}" fill="{t["grass"]}"/>')

    # stem, leaves, head (all grow from the soil)
    sway_droop = f' transform="rotate(16 {CX} {CY + 8 * P})"' if dry else ""
    o.append('<g class="sway"><g class="grow">')
    stem = [(CX - P, y) for y in range(CY, SOIL, P)] + [(CX, y) for y in range(CY, SOIL, P)]
    o.append(f'<path d="{cells_path(stem)}" fill="{f["stem"]}"/>')
    o.append(f'<path d="{cells_path([(CX, y) for y in range(CY, SOIL, P)])}" fill="{f["stem_dark"]}"/>')
    ly1, ly2 = SOIL - 9 * P, SOIL - 14 * P
    leaf_l = shape(LEAF_L, CX - P - 8 * P, ly1)
    leaf_r = shape(LEAF_R, CX + P, ly2)
    droop = ' transform="translate(0 6)"' if dry else ""
    o.append(f'<g{droop}><g class="leaf" style="transform-origin:{CX - P}px {ly1 + 4 * P}px">'
             f'<path d="{cells_path(leaf_l)}" fill="{f["leaf"]}"/>'
             f'<path d="{cells_path([c for c in leaf_l if c[1] >= ly1 + 3 * P])}" fill="{f["leaf_dark"]}"/></g></g>')
    o.append(f'<g{droop}><g class="leaf" style="transform-origin:{CX + P}px {ly2 + 4 * P}px;animation-delay:.25s">'
             f'<path d="{cells_path(leaf_r)}" fill="{f["leaf"]}"/>'
             f'<path d="{cells_path([c for c in leaf_r if c[1] >= ly2 + 3 * P])}" fill="{f["leaf_dark"]}"/></g></g>')
    o.append("</g>")  # grow

    hc = head_cells()
    petal, petal_in = (f["petal_dry"], f["petal_dry_in"]) if dry else (f["petal"], f["petal_in"])
    o.append(f'<g{sway_droop}><g class="hop"><g class="bloom">')
    o.append(f'<path d="{cells_path(hc["line"])}" fill="{f["petal_line"]}"/>')
    o.append(f'<path d="{cells_path(hc["petal"])}" fill="{petal}"/>')
    o.append(f'<path d="{cells_path(hc["petal_in"])}" fill="{petal_in}"/>')
    o.append(f'<path d="{cells_path(hc["disc"])}" fill="{f["disc"]}"/>')
    o.append(f'<path d="{cells_path(hc["seed"])}" fill="{f["seed"]}"/>')
    eyes, lids, mouth, cheeks = face()
    if dry:
        mouth = [(CX - P, CY + 2 * P), (CX, CY + 2 * P)]
    o.append(f'<path d="{cells_path(cheeks)}" fill="{f["cheek"]}"/>')
    o.append(f'<path d="{cells_path(eyes + mouth)}" fill="{f["eye"]}"/>')
    o.append(f'<g class="blink"><path d="{cells_path(lids)}" fill="{f["disc"]}"/></g>')
    o.append("</g></g></g>")  # bloom, hop, droop
    o.append("</g>")  # sway

    # pot and soil, drawn over the stem base
    o.append(f'<path d="{cells_path(shape(["..############..", ".##############."], CX - 8 * P, SOIL - P))}" fill="{f["soil"]}"/>')
    pot = shape(POT, CX - 8 * P, SOIL + P - 6)
    o.append(f'<path d="{cells_path(pot)}" fill="{f["pot"]}"/>')
    o.append(f'<path d="{cells_path([c for c in pot if c[1] < SOIL + P - 6 + 2 * P])}" fill="{f["rim"]}"/>')
    o.append(f'<path d="{cells_path([c for c in pot if c[1] == SOIL + P - 6 and CX - 6 * P <= c[0] < CX - 2 * P])}" fill="{f["rim_light"]}"/>')
    o.append(f'<path d="{cells_path([c for c in pot if c[1] >= SOIL + P - 6 + 2 * P and c[0] >= CX + 3 * P])}" fill="{f["pot_dark"]}"/>')
    o.append(f'<path d="{pixel_text("ns", CX - 11, SOIL + P - 6 + 3 * P + 4, 2)}" fill="{f["rim_light"]}"/>')

    if not dry:
        spark = [".#.", "###", ".#."]
        for n, (x, y) in enumerate(((CX + 62, CY - 52), (CX - 74, CY + 30), (CX + 70, CY + 40), (CX + 34, CY - 72))):
            o.append(f'<path class="spk" style="animation-delay:-{n * 0.45:.2f}s" d="{cells_path(shape(spark, x, y, 3), 3)}" fill="{t["spark"]}"/>')

    # speech bubbles
    bx, by = 36, 60
    o.append(bubble(["hi, i'm", "nancy!"], bx, by, 2, theme, "b1"))
    o.append(bubble(["i build", "ai agents"], bx, by, 2, theme, "b2"))
    o.append(bubble(["product owner", "@ dataobserve"], bx, by, 2, theme, "b3"))
    o.append("</g>")  # clip

    # title bar and frame
    o.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="26" fill="{t["bar"]}" shape-rendering="crispEdges"/>')
    for n, c in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        o.append(f'<rect x="{wx + 12 + n * 14}" y="{wy + 10}" width="7" height="7" fill="{c}" shape-rendering="crispEdges"/>')
    o.append(f'<text class="bar" x="{wx + 62}" y="{wy + 17}">~/garden</text>')
    o.append(f'<text class="bar" x="{wx + ww - 12}" y="{wy + 17}" text-anchor="end">{updated}</text>')
    o.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="none" stroke="{t["frame"]}" stroke-width="3" shape-rendering="crispEdges"/>')

    # stats panel
    px, pw = 524, 282
    dot = "#C98A2E" if dry else "#3FA35B"
    mw = int(len(mood) * 7.8) + 38
    o.append(f'<rect x="{px}" y="24" width="{mw}" height="26" rx="13" fill="{t["pill"]}"/>'
             f'<circle cx="{px + 15}" cy="37" r="4" fill="{dot}"/>'
             f'<text class="v" x="{px + 26}" y="41.5">{mood}</text>')

    def tile(x, y, w, h):
        return (f'<rect x="{x + 5}" y="{y + 5}" width="{w}" height="{h}" fill="{t["shadow"]}" shape-rendering="crispEdges"/>'
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{t["tile"]}" stroke="{t["frame"]}" stroke-width="3" shape-rendering="crispEdges"/>')

    o.append(tile(px, 66, pw - 5, 110))
    o.append(f'<text class="k" x="{px + 16}" y="90">SUNSHINE THIS WEEK</text>')
    o.append(f'<text class="big" x="{px + 14}" y="136" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="46" font-weight="700">{week}</text>')
    o.append(f'<text class="unit" x="{px + 24 + len(str(week)) * 28}" y="136">contribution{"s" if week != 1 else ""}</text>')
    lit = min(10, week)
    mini = [".#.", "#.#", ".#."]
    for n in range(10):
        x0, y0 = px + 16 + n * 15, 150
        petals = shape(mini, x0, y0, 4)
        if n < lit:
            o.append(f'<g class="fill" style="transform-origin:{x0 + 6}px {y0 + 6}px;animation-delay:{n * 0.12:.2f}s" shape-rendering="crispEdges">'
                     f'<path d="{cells_path(petals, 4)}" fill="{FLOWER["petal"]}"/>'
                     f'<rect x="{x0 + 4}" y="{y0 + 4}" width="4" height="4" fill="{FLOWER["disc"]}"/></g>')
        else:
            o.append(f'<path d="{cells_path(petals, 4)}" fill="{t["meter_off"]}" shape-rendering="crispEdges"/>')

    sw = (pw - 5 - 16) // 2
    for n, (k, v, sub) in enumerate((("STREAK", f"{streak} day{'s' if streak != 1 else ''}", "days in a row"),
                                      ("HEIGHT", f"{year} cm", "1 cm each, this year"))):
        x = px + n * (sw + 16)
        o.append(tile(x, 192, sw, 76))
        o.append(f'<text class="k" x="{x + 14}" y="214">{k}</text>')
        o.append(f'<text class="mid" x="{x + 13}" y="243" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="22" font-weight="700">{v}</text>')
        o.append(f'<text class="sub" x="{x + 14}" y="259">{sub}</text>')
    o.append(f'<text class="cap" x="{px}" y="298">every commit is a little sunshine.</text>')
    o.append("</svg>")
    return "".join(o)


# --- data ----------------------------------------------------------------
def fetch(token):
    q = ("query($u:String!){user(login:$u){contributionsCollection{contributionCalendar"
         "{totalContributions weeks{contributionDays{date contributionCount}}}}}}")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = sorted((d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"])
    today = dt.date.today().isoformat()
    days = [d for d in days if d[0] <= today]
    week = sum(n for _, n in days[-7:])
    streak = 0
    seq = [n for _, n in days]
    if seq and seq[-1] == 0:      # today not yet watered: count from yesterday
        seq = seq[:-1]
    for n in reversed(seq):
        if n == 0:
            break
        streak += 1
    return week, streak, cal["totalContributions"]


def main():
    args = sys.argv[1:]
    if args[:1] == ["--sample"]:
        week, streak, year = (int(a) for a in args[1:4])
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            sys.exit("Set GITHUB_TOKEN, or run with --sample WEEK STREAK YEAR")
        week, streak, year = fetch(token)
    updated = "updated " + dt.date.today().strftime("%b %-d").lower()
    os.makedirs(OUT_DIR, exist_ok=True)
    for theme in THEMES:
        with open(os.path.join(OUT_DIR, f"garden-{theme}.svg"), "w") as fh:
            fh.write(draw(theme, week, streak, year, updated))
    print(f"week={week} streak={streak} year={year}")


if __name__ == "__main__":
    main()

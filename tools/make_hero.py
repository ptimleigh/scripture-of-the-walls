#!/usr/bin/env python3
"""Draws the home-screen backdrop: a stone wall (css/hero-wall.svg) and, over it, a carved sun-and-moon
sigil with rows of wedge-script (css/hero-sigil.svg). Both are used as CSS masks, so the app colours them
per theme. Deterministic (seeded): re-running gives identical files.   python3 tools/make_hero.py"""
import math, random, pathlib
OUT = pathlib.Path(__file__).resolve().parent.parent / "css"
W, H = 800, 640
f = lambda x: f"{x:.1f}"

def wall():
    r = random.Random(7)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">',
         '<defs><filter id="n" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="4"/>'
         '<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .5 -.12"/></filter>'
         '<radialGradient id="g" cx="50%" cy="46%" r="70%"><stop offset="0" stop-color="#fff"/><stop offset=".7" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
         f'<linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".72" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
         f'<mask id="m1"><rect width="{W}" height="{H}" fill="url(#g)"/></mask><mask id="m2"><rect width="{W}" height="{H}" fill="url(#b)"/></mask></defs>',
         '<g mask="url(#m2)"><g mask="url(#m1)">']
    ch = 64; y = -10; row = 0
    while y < H:
        x = -r.randint(0, 90)
        while x < W:
            bw = r.randint(96, 176)
            o.append(f'<rect x="{f(x+1)}" y="{f(y+1)}" width="{bw-2}" height="{ch-2}" rx="3" fill="#000" fill-opacity="{r.uniform(.02,.16):.3f}" stroke="#000" stroke-opacity=".55" stroke-width="2.2"/>')
            # chips and cracks on a few blocks
            if r.random() < .35:
                cx = x + r.uniform(12, bw - 12); cy = y + r.uniform(10, ch - 10)
                o.append(f'<path d="M{f(cx)} {f(cy)} l{f(r.uniform(-14,14))} {f(r.uniform(6,16))} l{f(r.uniform(-10,10))} {f(r.uniform(4,12))}" fill="none" stroke="#000" stroke-opacity=".35" stroke-width="1.2"/>')
            x += bw
        y += ch; row += 1
    o.append(f'</g><rect width="{W}" height="{H}" filter="url(#n)" mask="url(#m1)"/></g></svg>')
    (OUT / "hero-wall.svg").write_text("\n".join(o), encoding="utf-8")

def wedge(x, y, ang, ln, wd):
    """One wedge-shaped stroke (cuneiform-ish): a thin triangle starting at (x,y) pointing along ang."""
    ex, ey = x + ln * math.cos(ang), y + ln * math.sin(ang)
    nx, ny = -math.sin(ang) * wd / 2, math.cos(ang) * wd / 2
    return f'M{f(x+nx)} {f(y+ny)} L{f(x-nx)} {f(y-ny)} L{f(ex)} {f(ey)}Z'

def sigil():
    r = random.Random(11); cx, cy = W / 2, 300
    paths, strokes = [], []
    for rad, w in ((52, 1.6), (96, 1.2), (150, 1.2), (212, 1.8), (222, .8)):
        strokes.append(f'<circle cx="{cx}" cy="{cy}" r="{rad}" fill="none" stroke="#000" stroke-width="{w}"/>')
    # ring of glyph marks between r=158 and r=204
    n = 54
    for i in range(n):
        a = 2 * math.pi * i / n
        x0, y0 = cx + 160 * math.cos(a), cy + 160 * math.sin(a)
        for _ in range(r.choice((1, 2, 2, 3))):
            aa = a + r.choice((0, 0, math.pi / 2, -math.pi / 2)) * .5
            ln = r.uniform(8, 20)
            paths.append(wedge(x0 + r.uniform(-3, 3) * math.sin(a), y0 + r.uniform(-3, 3) * math.cos(a) + 0, a + r.uniform(-.5, .5), ln, 4.2))
            x0 += (ln * .6) * math.cos(a); y0 += (ln * .6) * math.sin(a)
    # sun: disc + alternating long/short rays
    paths.append("")  # spacer
    strokes.append(f'<circle cx="{cx}" cy="{cy}" r="22" fill="#000"/>')
    for i in range(24):
        a = 2 * math.pi * i / 24; ln = 30 if i % 2 == 0 else 17
        paths.append(wedge(cx + 30 * math.cos(a - .0), cy + 30 * math.sin(a), a, ln, 9 if i % 2 == 0 else 6))
    # crescent moon hanging at the top of the second ring
    mx, my, mr = cx, cy - 123, 21
    strokes.append(f'<path d="M{f(mx+mr*.2)} {f(my-mr)} A{mr} {mr} 0 1 0 {f(mx+mr*.2)} {f(my+mr)} A{mr*.78} {mr*.78} 0 1 1 {f(mx+mr*.2)} {f(my-mr)}Z" fill="#000"/>')
    # eight spokes between the inner rings
    for i in range(8):
        a = 2 * math.pi * i / 8 + math.pi / 8
        strokes.append(f'<line x1="{f(cx+58*math.cos(a))}" y1="{f(cy+58*math.sin(a))}" x2="{f(cx+94*math.cos(a))}" y2="{f(cy+94*math.sin(a))}" stroke="#000" stroke-width="1.2"/>')
    # rows of wedge script carved into the wall either side
    def column(x0, x1, rows):
        for k, y in enumerate(rows):
            x = x0 + r.uniform(0, 10)
            while x < x1 - 14:
                for _ in range(r.randint(2, 5)):
                    kind = r.random()
                    if kind < .5: paths.append(wedge(x, y + r.uniform(-4, 4), 0, r.uniform(7, 15), 4.4))
                    elif kind < .8: paths.append(wedge(x + r.uniform(0, 6), y - 8, math.pi / 2, r.uniform(9, 16), 4.4))
                    else: paths.append(wedge(x, y + 3, -math.pi / 4, r.uniform(8, 12), 4))
                    x += r.uniform(5, 9)
                x += r.uniform(10, 18)
    rows = [74, 108, 142, 176, 210, 244, 278, 312, 346, 380, 414, 448]
    column(18, 150, rows); column(W - 150, W - 18, rows[1:] + [482])
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">',
           '<defs><radialGradient id="g" cx="50%" cy="47%" r="62%"><stop offset="0" stop-color="#fff"/><stop offset=".75" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity=".15"/></radialGradient>'
           '<linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".74" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
           f'<mask id="m1"><rect width="{W}" height="{H}" fill="url(#g)"/></mask><mask id="m2"><rect width="{W}" height="{H}" fill="url(#b)"/></mask></defs>',
           '<g mask="url(#m2)"><g mask="url(#m1)">', *strokes, f'<path d="{" ".join(p for p in paths if p)}" fill="#000"/>', '</g></g></svg>']
    (OUT / "hero-sigil.svg").write_text("\n".join(svg), encoding="utf-8")

wall(); sigil(); print("wrote css/hero-wall.svg, css/hero-sigil.svg")

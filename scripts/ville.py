#!/usr/bin/env python3
"""Draws the city of the help in isometric perspective: site/images/ville.svg, one group per place.

    python3 scripts/ville.py

The colors are CSS variables of guide.css (--b1 --b2 --b3: top, left and right faces of the blue), so the night falls on
the city with the dark mode. A page takes a place with <use href="images/ville.svg#mairie"/>, in an <svg> that has the
viewBox printed here. x goes to the right and down, y to the left and down, z up. Draw from back to front.
"""
from math import cos, sin, pi
from pathlib import Path

S = 40


class Scene:
    def __init__(self):
        self.out, self.pts = [], []

    def p(self, x, y, z=0):
        q = ((x - y) * .866 * S, (x + y) * .5 * S - z * S)
        self.pts.append(q)
        return q

    def poly(self, fill, *points, extra=""):
        d = "".join(("M" if i == 0 else "L") + "%.4g %.4g" % self.p(*q) for i, q in enumerate(points))
        self.out.append(f'<path fill="var(--{fill})"{extra} d="{d}z"/>')

    def line(self, stroke, width, *points):
        d = "".join(("M" if i == 0 else "L") + "%.4g %.4g" % self.p(*q) for i, q in enumerate(points))
        self.out.append(f'<path fill="none" stroke="var(--{stroke})" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" d="{d}"/>')

    def top(self, fill, x, y, z, w, d):
        self.poly(fill, (x, y, z), (x + w, y, z), (x + w, y + d, z), (x, y + d, z))

    def left(self, fill, x0, x1, z0, z1, y):
        self.poly(fill, (x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))

    def right(self, fill, y0, y1, z0, z1, x):
        self.poly(fill, (x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1))

    def box(self, c, x, y, z, w, d, h):
        self.left(c + "2", x, x + w, z, z + h, y + d)
        self.right(c + "3", y, y + d, z, z + h, x + w)
        self.top(c + "1", x, y, z + h, w, d)

    def gable(self, c, wall, x, y, z, w, d, h, over=.15):
        """roof with its ridge along x: the slope looks to the left, the wall triangle to the right"""
        m = y + d / 2
        o, k = over, h * over / (d / 2)
        self.poly(c + "1", (x - o, y - o, z - k), (x + w + o, y - o, z - k), (x + w + o, m, z + h), (x - o, m, z + h))
        self.poly(wall + "3", (x + w, y, z), (x + w, y + d, z), (x + w, m, z + h))
        self.poly(c + "2", (x - o, y + d + o, z - k), (x + w + o, y + d + o, z - k), (x + w + o, m, z + h), (x - o, m, z + h))

    def pyramid(self, c, x, y, z, w, d, h, o=.12):
        a = (x + w / 2, y + d / 2, z + h)
        self.poly(c + "2", (x - o, y + d + o, z), (x + w + o, y + d + o, z), a)
        self.poly(c + "3", (x + w + o, y - o, z), (x + w + o, y + d + o, z), a)

    def disc(self, fill, x, y, z, r, n=36):
        self.poly(fill, *[(x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n), z) for i in range(n)])

    def cylinder(self, c, x, y, z, r, h, r2=None):
        r2 = r if r2 is None else r2
        a = [-pi / 4 + pi * i / 16 for i in range(17)]
        half = len(a) // 2
        for part, f in ((a[half:], "2"), (a[:half + 1], "3")):
            self.poly(c + f, *[(x + r * cos(t), y + r * sin(t), z) for t in part], *[(x + r2 * cos(t), y + r2 * sin(t), z + h) for t in reversed(part)])
        self.disc(c + "1", x, y, z + h, r2)

    def on_left(self, fill, cx, cz, y, r):
        self.poly(fill, *[(cx + r * cos(2 * pi * i / 30), y, cz + r * sin(2 * pi * i / 30)) for i in range(30)])

    def on_right(self, fill, cy, cz, x, r):
        self.poly(fill, *[(x, cy + r * cos(2 * pi * i / 30), cz + r * sin(2 * pi * i / 30)) for i in range(30)])

    def ball(self, c, x, y, z, r):
        a, b = self.p(x, y, z)
        R = r * S
        self.pts += [(a - R, b - R), (a + R, b + R)]
        self.out.append(f'<circle cx="{a:.4g}" cy="{b:.4g}" r="{R:.3g}" fill="var(--{c}2)"/>'
                        f'<path fill="var(--{c}1)" d="M{a - R * .92:.4g} {b - R * .38:.4g}A{R:.3g} {R:.3g} 0 0 1 {a + R * .7:.4g} {b - R * .7:.4g}A{R * 1.25:.3g} {R * 1.25:.3g} 0 0 1 {a - R * .92:.4g} {b - R * .38:.4g}z"/>')

    def tree(self, x, y, z=0, k=1):
        self.disc("shade", x, y, z, .34 * k)
        self.cylinder("t", x, y, z, .07 * k, .5 * k)
        self.ball("g", x, y, z + .95 * k, .5 * k)

    def lamp(self, x, y, z=0):
        self.cylinder("n", x, y, z, .05, 1.7)
        self.ball("lamp", x, y, z + 1.8, .15)

    def windows_left(self, y, xs, zs, w=.34, h=.42, lit="win win win2"):
        k = lit.split()
        for i, z in enumerate(zs):
            for j, x in enumerate(xs):
                self.left(k[(i * 2 + j) % len(k)], x, x + w, z, z + h, y)

    def windows_right(self, x, ys, zs, w=.34, h=.42, lit="win2 win win"):
        k = lit.split()
        for i, z in enumerate(zs):
            for j, y in enumerate(ys):
                self.right(k[(i + j * 2) % len(k)], y, y + w, z, z + h, x)

    # places: each one stands on a block of 5 x 5
    def hall(self, x, y):
        """town hall with its clock: the appointments"""
        self.box("w", x + 1.75, y + 1.0, 0, 1.3, 1.3, 5.1)
        self.windows_left(y + 2.3, [x + 2.22], [2.9], .36, .6)
        self.windows_right(x + 3.05, [y + 1.47], [2.9], .36, .6)
        self.on_left("white", x + 2.4, 4.45, y + 2.3, .46); self.on_right("white", y + 1.65, 4.45, x + 3.05, .46)
        self.line("dark", 2.4, (x + 2.4, y + 2.3, 4.75), (x + 2.4, y + 2.3, 4.45), (x + 2.62, y + 2.3, 4.33))
        self.line("dark", 2.4, (x + 3.05, y + 1.65, 4.75), (x + 3.05, y + 1.65, 4.45), (x + 3.05, y + 1.43, 4.33))
        self.pyramid("b", x + 1.75, y + 1.0, 5.1, 1.3, 1.3, 1.25)
        top = 6.3
        self.line("n2", 2.5, (x + 2.4, y + 1.65, top), (x + 2.4, y + 1.65, top + .95))
        self.poly("c1", (x + 2.4, y + 1.65, top + .95), (x + 3.15, y + 1.65, top + .8), (x + 2.4, y + 1.65, top + .5))
        self.box("w", x + .35, y + 1.5, .2, 4.1, 2.3, 2.1)
        self.box("b", x + .2, y + 1.35, 2.3, 4.4, 2.6, .28)
        self.windows_right(x + 4.45, [y + 1.85, y + 2.55, y + 3.2], [.65, 1.5], .34, .5)
        self.windows_left(y + 3.8, [x + .6, x + 3.75], [.65, 1.5], .38, .5)
        self.box("w", x + 1.25, y + 3.8, .2, 2.3, .75, .12)
        self.left("n2", x + 2.08, x + 2.72, .32, 1.35, y + 3.8)
        for cx in (1.4, 1.98, 2.82, 3.4):
            self.cylinder("w", x + cx, y + 4.35, .32, .1, 1.35)
        self.box("w", x + 1.15, y + 3.75, 1.67, 2.5, .85, .16)
        self.poly("b2", (x + 1.1, y + 4.62, 1.83), (x + 3.7, y + 4.62, 1.83), (x + 2.4, y + 4.62, 2.65))
        self.poly("b3", (x + 3.7, y + 4.62, 1.83), (x + 3.7, y + 3.8, 1.83), (x + 2.4, y + 3.8, 2.65), (x + 2.4, y + 4.62, 2.65))
        for i in (1, 0):
            self.box("w", x + 1.05 - i * 0 - (0 if i else .12), y + 4.55 + (0 if i else .0), 0 if not i else .1, 2.7 + (0 if i else .24), .22 + (0 if i else .22), .1)

    def desk(self, x, y):
        """counter with a large form on its wall: the online services"""
        self.box("y", x + .5, y + .5, 0, 3.7, 3.4, 3.1)
        self.box("w", x + .4, y + .4, 3.1, 3.9, 3.6, .2)
        self.box("n", x + 1.0, y + .9, 3.3, .8, .8, .35)
        self.box("w", x + 2.6, y + 1.2, 3.3, 1.0, .6, .25)
        X = x + 4.2
        self.right("white", y + 1.0, y + 3.4, .55, 2.85, X)                                   # the form
        for i, z in enumerate((2.3, 1.75, 1.2)):
            self.right("y2" if i < 2 else "paper", y + 2.85, y + 3.15, z, z + .3, X)
            if i < 2:
                self.line("dark", 2.6, (X, y + 3.08, z + .15), (X, y + 3.0, z + .07), (X, y + 2.89, z + .26))
            self.right("paper", y + (1.25 if i != 1 else 1.7), y + 2.65, z + .09, z + .21, X)
        self.right("b1", y + 1.25, y + 1.95, .68, .92, X)
        Y = y + 3.9
        self.left("win", x + .8, x + 2.0, 1.75, 2.6, Y); self.left("win2", x + 2.5, x + 3.7, 1.75, 2.6, Y)
        self.left("win", x + .85, x + 2.2, .1, 1.05, Y); self.left("n2", x + 2.75, x + 3.45, 0, 1.15, Y)
        for i in range(8):                                                                       # awning
            a, b = x + .7 + i * .4, x + 1.1 + i * .4
            self.poly("white" if i % 2 else "c2", (a, Y, 1.55), (b, Y, 1.55), (b, Y + .6, 1.22), (a, Y + .6, 1.22))
        self.tree(x + .55, y + 4.65, 0, .8)

    def house(self, c, x, y, w=2.2, d=1.9, h=1.35, door=True):
        self.box("w", x, y, 0, w, d, h)
        self.gable(c, "w", x, y, h, w, d, .85)
        self.right("win", y + d / 2 - .2, y + d / 2 + .2, h + .1, h + .5, x + w)
        self.right("win", y + .3, y + .75, .5, 1.05, x + w); self.right("win2", y + d - .75, y + d - .3, .5, 1.05, x + w)
        self.left("win", x + .3, x + .8, .5, 1.05, y + d)
        if door:
            self.left(c + "3", x + w - .85, x + w - .35, 0, 1.0, y + d)

    def home(self, x, y):
        """houses: the account"""
        self.box("n", x + .95, y + .6, 1.5, .3, .3, 1.0)
        self.house("b", x + .45, y + .35, 2.3, 1.8, 1.5)
        self.tree(x + 3.9, y + .9, 0, 1.15)
        self.tree(x + .75, y + 3.2, 0, .95)
        self.house("m", x + 2.35, y + 2.75, 2.2, 1.8, 1.2)
        self.box("c", x + 1.35, y + 4.2, .55, .22, .4, .28); self.cylinder("n", x + 1.46, y + 4.4, 0, .045, .55)

    def street(self, x, y, pin=True):
        """a square with a hole in the road: the reports"""
        self.top("r1", x + .5, y + 1.35, .01, 4.5, 2.0)
        for i in range(4):
            self.top("white", x + .75 + i * 1.12, y + 2.28, .02, .6, .13)
        self.tree(x + .8, y + .6, 0, .9); self.tree(x + 4.35, y + .55, 0, .75)
        self.box("t", x + 2.0, y + .5, .28, 1.3, .4, .1); self.box("t", x + 2.0, y + .45, .4, 1.3, .08, .32)
        self.disc("r3", x + 2.75, y + 2.75, .03, .62); self.disc("dark", x + 2.78, y + 2.79, .035, .5)
        for cx, cy in ((1.75, 2.35), (3.9, 3.05)):
            self.box("c", x + cx - .2, y + cy - .2, 0, .4, .4, .06)
            self.cylinder("c", x + cx, y + cy, .06, .15, .62, .03); self.cylinder("w", x + cx, y + cy, .26, .107, .16, .075)
        self.lamp(x + .75, y + 3.85)
        self.box("g", x + 2.6, y + 3.95, 0, 2.1, .5, .35)
        if pin:
            self.pin(x + 2.75, y + 2.75)

    def pin(self, x, y, z=.7):
        a, b = self.p(x, y, z)
        r = .78 * S
        cy = b - 1.95 * S
        self.pts += [(a - r, cy - r), (a + r, b)]
        k = .5
        lx, ly = r * cos(k), r * sin(k)
        self.out.append(f'<path fill="var(--c2)" d="M{a:.4g} {b:.4g}L{a - lx:.4g} {cy + ly:.4g}A{r:.4g} {r:.4g} 0 1 1 {a + lx:.4g} {cy + ly:.4g}z"/>'
                        f'<path fill="var(--c3)" d="M{a:.4g} {b:.4g}L{a + lx:.4g} {cy + ly:.4g}A{r:.4g} {r:.4g} 0 0 0 {a:.4g} {cy - r:.4g}A{r * 1.9:.4g} {r * 1.9:.4g} 0 0 1 {a:.4g} {b:.4g}z"/>'
                        f'<circle cx="{a:.4g}" cy="{cy:.4g}" r="{r * .42:.3g}" fill="var(--white)"/>')

    def office(self, x, y):
        """desk of a member of staff, planning on the screen"""
        self.box("v", x + .3, y + 1.2, 1.35, 4.3, 2.3, .16)
        for a, b in ((.45, 3.2), (4.25, 3.2), (4.25, 1.35)):
            self.box("n", x + a, y + b, 0, .18, .18, 1.35)
        # drawn after the legs: the board hides their top
        self.box("v", x + .3, y + 1.2, 1.35, 4.3, 2.3, .16)
        z = 1.51
        self.box("n", x + 1.9, y + 1.6, z, 1.0, .55, .07); self.box("n", x + 2.28, y + 1.78, z, .24, .14, .6)
        self.box("n", x + .75, y + 1.75, z + .5, 3.3, .16, 2.05)
        Y = y + 1.91
        self.left("white", x + .87, x + 3.93, z + .62, z + 2.43, Y)
        self.left("b1", x + .87, x + 3.93, z + 2.15, z + 2.43, Y)
        for i in range(5):
            for j in range(3):
                f = {(0, 1): "m1", (1, 0): "c1", (2, 2): "y1", (3, 1): "m1", (4, 0): "b1", (1, 2): "m1"}.get((i, j), "paper")
                self.left(f, x + 1.0 + i * .58, x + 1.48 + i * .58, z + .76 + j * .45, z + 1.1 + j * .45, Y)
        self.box("w", x + 1.1, y + 2.6, z, 1.7, .55, .06); self.box("w", x + 3.15, y + 2.65, z, .28, .4, .07)
        self.cylinder("c", x + 4.05, y + 2.4, z, .17, .36); self.disc("t3", x + 4.05, y + 2.4, z + .36, .12)
        self.cylinder("w", x + .75, y + 2.75, z, .17, .25); self.ball("g", x + .75, y + 2.75, z + .55, .3)

    def servers(self, x, y):
        """machines: the technical team"""
        for i, (a, b, h) in enumerate(((.5, .6, 3.5), (2.7, .6, 2.6), (1.7, 2.9, 2.0))):
            self.box("n", x + a, y + b, 0, 1.6, 1.6, h)
            n = int(h / .5)
            for k in range(n):
                z = .22 + k * .5
                self.left("slot", x + a + .15, x + a + 1.45, z, z + .32, y + b + 1.6)
                self.right("slot", y + b + .15, y + b + 1.45, z, z + .32, x + a + 1.6)
                self.left(("m1", "y1", "m1", "b1")[(k + i) % 4], x + a + .24, x + a + .4, z + .1, z + .22, y + b + 1.6)
                self.left(("m1", "m1", "c1", "m1", "m1")[(k * 2 + i) % 5], x + a + .5, x + a + .66, z + .1, z + .22, y + b + 1.6)
                self.right(("b1", "m1", "m1")[(k + i) % 3], y + b + .24, y + b + .7, z + .13, z + .2, x + a + 1.6)

    def switch(self, x, y):
        """a large switch: display and language"""
        def pill(c, z, r, a, b, h):
            n = 14
            ring = [(x + a + r * cos(t), y + 2.5 + r * sin(t)) for t in [pi / 2 + pi * i / n for i in range(n + 1)]] + [(x + b + r * cos(t), y + 2.5 + r * sin(t)) for t in [-pi / 2 + pi * i / n for i in range(n + 1)]]
            left = [q for q in ring]
            front = [(x + a + r * cos(t), y + 2.5 + r * sin(t)) for t in [3 * pi / 4 - pi / 4 * i / 6 for i in range(7)]] + [(x + b + r * cos(t), y + 2.5 + r * sin(t)) for t in [pi / 2 - pi / 4 * i / 6 for i in range(7)]]
            side = [(x + b + r * cos(t), y + 2.5 + r * sin(t)) for t in [pi / 4 - pi / 2 * i / 10 for i in range(11)]]
            for f, l in (("2", front), ("3", side)):
                self.poly(c + f, *[(u, v, z) for u, v in l], *[(u, v, z + h) for u, v in reversed(l)])
            self.poly(c + "1", *[(u, v, z + h) for u, v in left])
        pill("n", 0, 1.55, 1.75, 3.3, .7)
        pill("b", .7, 1.3, 1.75, 3.3, .02)
        self.cylinder("y", x + 3.3, y + 2.5, .72, 1.08, .75)
        cx, cy = x + 3.3, y + 2.5
        self.disc("white", cx, cy, 1.48, .34)
        for i in range(8):
            t = 2 * pi * i / 8
            self.line("white", 5, (cx + .52 * cos(t), cy + .52 * sin(t), 1.48), (cx + .74 * cos(t), cy + .74 * sin(t), 1.48))

    def ground(self, x, y, w, d, h=.55, grass=True):
        self.left("s2", x, x + w, -h, 0, y + d); self.right("s3", y, y + d, -h, 0, x + w)
        self.top("s1", x, y, 0, w, d)

    def view(self, m=8):
        a, b = [q[0] for q in self.pts], [q[1] for q in self.pts]
        return min(a) - m, min(b) - m, max(a) - min(a) + 2 * m, max(b) - min(b) + 2 * m


def group(name, scene, view):
    """drawn from the origin of its picture"""
    return f'<g id="{name}" transform="translate({-view[0]:.5g} {-view[1]:.5g})">\n' + "\n".join(scene.out) + "\n</g>\n"


def alone(draw):
    s = Scene()
    s.ground(0, 0, 5.2, 5.2)
    s.top("g1", .25, .25, .005, 4.7, 4.7)
    draw(s)
    return s


def city():
    """the whole city: four blocks around a crossroads, one group per place so that each one can move"""
    L, R = 12.4, 1.8
    a, b = .3, 6.9                 # start of the blocks
    g = Scene()
    g.ground(0, 0, L, L, .8)
    g.top("r1", 5.3, 0, .004, R, L); g.top("r1", 0, 5.3, .004, L, R)
    for i in range(9):
        t = .35 + i * 1.4
        if not 4.6 < t < 7.4:
            g.top("white", 6.13, t, .01, .13, .7); g.top("white", t, 6.13, .01, .7, .13)
    for i in range(5):
        g.top("white", 5.42 + i * .34, 7.2, .012, .2, .75); g.top("white", 7.2, 5.42 + i * .34, .012, .75, .2)
    for x in (a, b):
        for y in (a, b):
            g.box("k", x - .1, y - .1, 0, 5.0, 5.0, .08); g.top("g1", x + .1, y + .1, .085, 4.6, 4.6)
    parts = [("sol", g)]
    for name, f in (("mairie", lambda s: s.hall(a - .05, a - .1)), ("guichet", lambda s: s.desk(b + .1, a - .1)), ("maisons", lambda s: s.home(a, b)), ("rue", lambda s: s.street(b - .3, b))):
        s = Scene(); f(s); parts.append((name, s))
    s = Scene()
    for x, y in ((5.05, 1.2), (5.05, 4.1), (1.6, 5.05)):
        s.lamp(x, y, .08)
    bus = Scene()
    bx, by = 5.45, 8.9
    bus.disc("dark", bx + .72, by + .55, .2, .2); bus.disc("dark", bx + .72, by + 1.9, .2, .2)
    bus.box("c", bx, by, .16, .75, 2.5, 1.05); bus.box("w", bx + .04, by + .04, 1.21, .67, 2.42, .08)
    bus.windows_right(bx + .75, [by + .15 + i * .58 for i in range(4)], [.68], .48, .4, "win win win")
    bus.left("win", bx + .08, bx + .67, .62, 1.1, by + 2.5)
    parts += [("lampes", s), ("bus", bus)]
    pts = [q for _, s in parts for q in s.pts]
    x0, x1, y0, y1 = min(p[0] for p in pts) - 8, max(p[0] for p in pts) + 8, min(p[1] for p in pts) - 8, max(p[1] for p in pts) + 8
    v = (x0, y0, x1 - x0, y1 - y0)
    return "".join(group("ville-" + n, s, v) for n, s in parts), v


if __name__ == "__main__":
    out, v = city()
    views = {"ville": v}
    for name, f in (("mairie", lambda s: s.hall(.1, .1)), ("guichet", lambda s: s.desk(.2, .1)), ("maisons", lambda s: s.home(.1, .1)), ("rue", lambda s: s.street(.1, .1)),
                    ("bureau", lambda s: s.office(.1, .1)), ("serveurs", lambda s: s.servers(.2, .1)), ("reglage", lambda s: s.switch(.05, .1))):
        scene = alone(f)
        views[name] = scene.view()
        out += group(name, scene, views[name])
    target = Path(__file__).resolve().parent.parent / "site/images/ville.svg"
    target.write_text("<!-- drawn by scripts/ville.py, do not edit -->\n<svg xmlns=\"http://www.w3.org/2000/svg\">\n" + out + "</svg>\n")
    print(target.stat().st_size, "bytes")
    for k, w in views.items():
        print(f'<svg viewBox="0 0 {w[2]:.5g} {w[3]:.5g}"> for {k}')

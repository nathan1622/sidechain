#!/usr/bin/env python3
"""Draws the site's line graphics as SVG. Standard library only.

    python3 _tools/draw.py        (writes img/*.svg)

Everything here is computed or drawn from scratch, so the graphics are our
own. They are illustrations: no drawing shows data from a real project, and
none carries numbers.
"""
import math, os, random

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img')


def svg(name, w, h, body, title, keep=True):
    """keep: hold stroke widths in screen pixels, so thin lines survive at phone size."""
    s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" fill="none" '
         'stroke="#fff" stroke-linecap="round" stroke-linejoin="round">'
         '<title>%s</title>%s%s</svg>\n' % (w, h, title,
         '<style>*{vector-effect:non-scaling-stroke}</style>' if keep else '', ''.join(body)))
    with open(os.path.join(OUT, name), 'w') as f:
        f.write(s)
    print(name, len(s) // 1024, 'kB')


def P(pts, closed=False):
    d = 'M' + 'L'.join('%.1f %.1f' % p for p in pts)
    return d + ('Z' if closed else '')


# ── level field and contours ───────────────────────────────────────────

def level(x, y, sources):
    """Summed level in dB at (x, y). A source is (x, y, aim, gain, order);
    order 0 is omni, higher is a narrower forward lobe."""
    e = 0.0
    for sx, sy, aim, gain, order in sources:
        dx, dy = x - sx, y - sy
        r2 = dx * dx + dy * dy + 0.6
        d = 1.0
        if order:
            c = math.cos(math.atan2(dy, dx) - aim)
            d = (0.5 + 0.5 * c) ** order + 0.02
        e += 10 ** (gain / 10) * d / r2
    return 10 * math.log10(e)


def rdp(pts, tol):
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay = pts[a]; bx, by = pts[b]
        L = math.hypot(bx - ax, by - ay) or 1e-9
        worst, wi = 0, None
        for i in range(a + 1, b):
            d = abs((bx - ax) * (ay - pts[i][1]) - (ax - pts[i][0]) * (by - ay)) / L
            if d > worst:
                worst, wi = d, i
        if wi is not None and worst > tol:
            keep[wi] = True
            stack += [(a, wi), (wi, b)]
    return [p for p, k in zip(pts, keep) if k]


def contours(f, nx, ny, lv):
    """Marching squares over grid f[j][i]. Returns (points, closed) lists."""
    def cut(a, b):
        (i0, j0), (i1, j1) = a, b
        v0, v1 = f[j0][i0], f[j1][i1]
        t = (lv - v0) / (v1 - v0)
        return (i0 + (i1 - i0) * t, j0 + (j1 - j0) * t)

    pt, link = {}, {}
    for j in range(ny - 1):
        for i in range(nx - 1):
            n = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            b = [f[q[1]][q[0]] >= lv for q in n]
            edges = [k for k in range(4) if b[k] != b[(k + 1) % 4]]
            if len(edges) == 4:      # saddle: pair them one fixed way
                pairs = [(edges[0], edges[1]), (edges[2], edges[3])]
            elif len(edges) == 2:
                pairs = [tuple(edges)]
            else:
                continue
            for pair in pairs:
                ks = []
                for e in pair:
                    a, c = n[e], n[(e + 1) % 4]
                    k = (min(a, c), max(a, c))
                    pt[k] = cut(*k)
                    ks.append(k)
                link.setdefault(ks[0], []).append(ks[1])
                link.setdefault(ks[1], []).append(ks[0])
    lines, seen = [], set()
    for s in [k for k in link if len(link[k]) == 1] + list(link):
        if s in seen:
            continue
        line, k = [s], s
        seen.add(s)
        while True:
            nxt = [q for q in link[k] if q not in seen]
            if not nxt:
                break
            k = nxt[0]
            seen.add(k)
            line.append(k)
        closed = len(line) > 2 and s in link[k]
        lines.append(([pt[q] for q in line], closed))
    return lines


def contour_paths(sources, box, size, steps, drop, cell=4, top=None, heavy=None):
    """box = (x0, y0, x1, y1) in metres, size = (w, h) in px."""
    x0, y0, x1, y1 = box
    w, h = size
    nx, ny = w // cell + 1, h // cell + 1
    f = [[level(x0 + (x1 - x0) * i / (nx - 1), y0 + (y1 - y0) * j / (ny - 1), sources)
          for i in range(nx)] for j in range(ny)]
    if top is None:
        top = max(max(r) for r in f) - 9
    out = []
    for n in range(steps):
        lv = top - n * drop
        op = max(0.16, 0.95 - 0.8 * n / (steps - 1))
        sw = 1.1
        if heavy is not None and n == heavy:
            op, sw = 1, 2.4
        d = ''
        for line, closed in contours(f, nx, ny, lv):
            if len(line) < 6:
                continue
            d += P(rdp([(p[0] * cell, p[1] * cell) for p in line], 0.35), closed)
        if d:
            out.append('<path d="%s" stroke-opacity="%.2f" stroke-width="%s"/>' % (d, op, sw))
    return out


def rig(cx, cy, aim, spread):
    """Two hangs and a row of subs around a stage front at (cx, cy)."""
    ux, uy = math.cos(aim), math.sin(aim)
    px, py = -uy, ux
    s = []
    for side in (-1, 1):
        s.append((cx + px * spread * side, cy + py * spread * side, aim + 0.10 * side, 0, 7))
    for k in range(-3, 4):
        s.append((cx + ux * 1.5 + px * k * 2.2, cy + uy * 1.5 + py * k * 2.2, aim, -9, 1))
    return s


def coverage_plan():
    w = h = 800
    box = (-40, 74, 40, -6)            # y runs up the page: stage at the bottom
    src = rig(0, 0, math.pi / 2, 11)
    m = lambda x, y: ((x - box[0]) / (box[2] - box[0]) * w, (y - box[1]) / (box[3] - box[1]) * h)
    b = contour_paths(src, box, (w, h), 13, 2.5)
    a, c = m(-9, 0), m(9, -5)
    b.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" stroke-width="1.6"/>'
             % (a[0], a[1], c[0] - a[0], c[1] - a[1]))
    for side in (-1, 1):
        x, y = m(11 * side, 0)
        b.append('<rect x="%.1f" y="%.1f" width="14" height="8" fill="#fff" stroke="none"/>' % (x - 7, y - 4))
    a, c = m(-22, 52), m(22, 6)
    b.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" stroke-dasharray="3 7" '
             'stroke-opacity=".7"/>' % (a[0], a[1], c[0] - a[0], c[1] - a[1]))
    x, y = m(0, 34)
    b.append('<rect x="%.1f" y="%.1f" width="34" height="22" stroke-width="1.4"/>' % (x - 17, y - 11))
    svg('coverage-plan.svg', w, h, b, 'Level contours over an audience area, plan view')


def noise_plan():
    w, h = 1200, 640
    box = (-130, -128, 350, 128)
    src = rig(0, 0, 0, 12)
    m = lambda x, y: ((x - box[0]) / (box[2] - box[0]) * w, (y - box[1]) / (box[3] - box[1]) * h)
    b = contour_paths(src, box, (w, h), 12, 3, top=level(25, 0, src), heavy=6)
    site = [(-60, -70), (100, -85), (140, -15), (125, 70), (15, 85), (-70, 50)]
    b.append('<path d="%s" stroke-dasharray="10 6" stroke-opacity=".75" stroke-width="1.3"/>'
             % P([m(*p) for p in site], True))
    a, c = m(-16, -9), m(0, 9)
    b.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fff" stroke="none"/>'
             % (a[0], a[1], c[0] - a[0], c[1] - a[1]))
    rnd = random.Random(7)
    for gx, gy, n, rot in ((270, -70, 9, 12), (300, 55, 11, -8), (-95, -100, 4, 20),
                           (60, 108, 5, 4), (190, 104, 5, -15)):
        for _ in range(n):
            x, y = m(gx + rnd.uniform(-38, 38), gy + rnd.uniform(-18, 18))
            bw, bh = rnd.uniform(14, 26), rnd.uniform(10, 16)
            b.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" transform="rotate(%.0f %.1f %.1f)" '
                     'stroke-opacity=".85" stroke-width="1.2"/>'
                     % (x, y, bw, bh, rot + rnd.uniform(-6, 6), x, y))
    svg('noise-plan.svg', w, h, b, 'Level contours from a stage reaching houses around an event site', keep=False)


def section():
    w, h = 1200, 560
    plane = lambda x: 470 - (x - 330) * 162 / 830
    b = ['<path d="M40 500H330%s" stroke-width="1.6"/>' % ''.join('V%dH%d' % (500 - 18 * (k + 1), 330 + 92 * (k + 1)) for k in range(9)),
         '<path d="M330 470L1160 308" stroke-dasharray="3 7" stroke-opacity=".7"/>',
         '<path d="M60 500V380H270V500" stroke-width="1.4"/>',
         '<path d="M250 60H350" stroke-width="1.6"/><path d="M300 60V96" stroke-opacity=".7"/>']
    x, y, ang = 300.0, 96.0, 13.0
    for k, s in enumerate([1, 1, 1.5, 2, 3, 4, 5, 6, 7, 7]):
        ang += s
        a = math.radians(ang)
        dx, dy = math.cos(a), math.sin(a)       # box axis, towards the audience
        qx, qy = -dy, dx                        # down the hang
        hgt, dep = 21, 34
        p1 = (x + dx * dep, y + dy * dep)
        p2 = (p1[0] + qx * hgt, p1[1] + qy * hgt)
        p3 = (x + qx * (hgt - 3), y + qy * (hgt - 3))
        b.append('<path d="%s" stroke-width="1.3"/>' % P([(x, y), p1, p2, p3], True))
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        t = 0
        while t < 1400:
            rx, ry = mx + dx * t, my + dy * t
            if (rx > 330 and ry >= plane(rx)) or (rx <= 330 and ry >= 498):
                break
            t += 2
        if rx < w - 20:
            b.append('<path d="M%.1f %.1fL%.1f %.1f" stroke-opacity="%.2f" stroke-width=".9"/>'
                     % (mx, my, rx, ry, 0.3 + 0.045 * k))
        x, y = p3
    for k in range(3):
        b.append('<rect x="282" y="%d" width="46" height="30" stroke-width="1.3"/>' % (470 - 30 * k))
    svg('array-section.svg', w, h, b, 'Section of a flown loudspeaker array aimed at an audience plane')


def spectrum():
    w, h = 1200, 420
    rnd = random.Random(11)
    b = ['<path d="M30 370H1170" stroke-width="1.4"/>']
    for k in range(58):
        b.append('<path d="M%d 370v%d" stroke-opacity=".6"/>' % (30 + k * 20, 12 if k % 4 == 0 else 6))
    for x, bw, bh in ((130, 160, 150), (510, 160, 210), (990, 160, 120)):   # television channels
        b.append('<path d="M%d 370V%dH%dV370" stroke-width="1.3"/>' % (x, 370 - bh, x + bw))
        hat = ''
        for s in range(-bh, bw, 14):            # 45 degree hatch, clipped to the block
            x0, y0 = x + s, 370
            x1, y1 = x + s + bh, 370 - bh
            if x0 < x:
                y0 -= x - x0; x0 = x
            if x1 > x + bw:
                y1 += x1 - (x + bw); x1 = x + bw
            if x1 > x0:
                hat += 'M%d %dL%d %d' % (x0, y0, x1, y1)
        b.append('<path d="%s" stroke-opacity=".3"/>' % hat)

    def carriers(x0, x1, n, top):
        xs = []
        while len(xs) < n:
            x = rnd.uniform(x0, x1)
            if all(abs(x - q) > 9 for q in xs):
                xs.append(x)
        for x in xs:
            t = 370 - top - rnd.uniform(-14, 14)
            b.append('<path d="M%.1f 370C%.1f 370 %.1f %.1f %.1f %.1fC%.1f %.1f %.1f 370 %.1f 370" stroke-width="1.5"/>'
                     % (x - 5, x - 1.5, x - 1.5, t, x, t, x + 1.5, t, x + 1.5, x + 5))
    carriers(310, 495, 12, 250)
    carriers(690, 975, 16, 210)
    noise = [(30 + i * 6, 356 + rnd.uniform(-5, 5)) for i in range(191)]
    b.append('<path d="%s" stroke-opacity=".45" stroke-width=".9"/>' % P(noise))
    svg('rf-spectrum.svg', w, h, b, 'Wireless carriers placed in the gaps between television channels', keep=False)


def transfer():
    w, h = 1200, 460
    b = []
    for dec in range(3):                                   # 20 Hz to 20 kHz, log
        for m_ in range(2, 11):
            x = 40 + (math.log10(m_ * 10 * 10 ** dec) - math.log10(20)) / 3 * 1120
            b.append('<path d="M%.1f 40V420" stroke-opacity="%s" stroke-width=".8"/>'
                     % (x, '.34' if m_ == 10 else '.13'))
    for k in range(5):
        b.append('<path d="M40 %dH1160" stroke-opacity="%s" stroke-width=".8"/>'
                 % (60 + k * 85, '.34' if k == 2 else '.13'))
    rnd = random.Random(5)
    bumps = [(0.11, 9, 0.035), (0.2, -7, 0.02), (0.31, 6, 0.03), (0.47, -5, 0.05), (0.66, 4, 0.04), (0.8, -4, 0.06)]
    ripple = [(rnd.uniform(25, 90), rnd.uniform(0, 6.3), rnd.uniform(0.4, 1.3)) for _ in range(7)]
    roll = lambda t: -30 / (1 + math.exp((t - 0.045) * 160)) - 26 / (1 + math.exp((0.955 - t) * 110))
    raw, tuned = [], []
    for i in range(561):
        t = i / 560
        rp = sum(a * math.sin(fq * t + ph) for fq, ph, a in ripple)
        v = roll(t) + sum(a * math.exp(-((t - c) / s) ** 2) for c, a, s in bumps) + rp * (0.5 + t)
        u = roll(t) + sum(a * 0.12 * math.exp(-((t - c) / s) ** 2) for c, a, s in bumps) + rp * 0.18
        x = 40 + t * 1120
        raw.append((x, min(420, 230 - v * 7)))
        tuned.append((x, min(420, 230 - u * 7)))
    b.append('<path d="%s" stroke-opacity=".6" stroke-width="1.2" stroke-dasharray="5 4"/>' % P(raw))
    b.append('<path d="%s" stroke-width="2.2"/>' % P(tuned))
    svg('transfer.svg', w, h, b, 'Illustrative frequency response traces')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    coverage_plan(); noise_plan(); section(); spectrum(); transfer()

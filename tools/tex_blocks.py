"""Procedural block, item and portal textures."""
import math
import numpy as np

from pixel import (blank, noise_field, paint_palette, put, fill_rect, shade, mix, seed_of, from_ascii)


def stone(name, pal, vein=None):
    n = noise_field(seed_of(name), octaves=((3, 0.35), (6, 0.35), (16, 0.3)))
    rs = np.random.RandomState(seed_of(name + "dither"))
    n = np.clip(n + (rs.rand(16, 16) - 0.5) * 0.28, 0, 1)
    arr = paint_palette(n, pal)
    for _ in range(8):
        x, y = rs.randint(0, 16, 2)
        put(arr, x, y, shade(pal[3], 0.8))
    if vein:
        for _ in range(3):
            x, y = rs.randint(2, 14, 2)
            for step in range(rs.randint(3, 6)):
                put(arr, x, y, vein[0])
                if rs.rand() < 0.4:
                    put(arr, x + 1, y, vein[1])
                x += rs.choice([-1, 0, 1])
                y += rs.choice([0, 1])
    return arr


def _bevel(arr, x0, y0, w, h):
    for x in range(x0, x0 + w):
        c = tuple(arr[y0, x % 16][:3])
        put(arr, x % 16, y0, mix(c, (255, 255, 255), 0.16))
        c = tuple(arr[y0 + h - 1, x % 16][:3])
        put(arr, x % 16, y0 + h - 1, shade(c, 0.82))
    for y in range(y0, y0 + h):
        c = tuple(arr[y, x0 % 16][:3])
        put(arr, x0 % 16, y, mix(c, (255, 255, 255), 0.08))
        c = tuple(arr[y, (x0 + w - 1) % 16][:3])
        put(arr, (x0 + w - 1) % 16, y, shade(c, 0.88))


def bricks(name, pal, mortar, vein=None):
    """Three courses of five pixels with one pixel mortar lines and staggered joints."""
    arr = stone(name, pal)
    rs = np.random.RandomState(seed_of(name + "tone"))
    for y0, joint in ((0, 5), (5, 13), (10, 5)):
        h = 5
        j1, j2 = joint % 16, (joint + 9) % 16
        lo, hi = sorted((j1, j2))
        spans = [(lo + 1, hi - lo - 1), (hi + 1, 16 - hi + lo - 1)]
        for bx, bw in spans:
            f = 0.94 + rs.rand() * 0.12
            for yy in range(y0, y0 + h - 1):
                for xx in range(bx, bx + bw):
                    px = arr[yy, xx % 16]
                    px[:3] = np.clip(px[:3].astype(float) * f, 0, 255).astype(np.uint8)
            _bevel(arr, bx, y0, bw, h - 1)
        for x in range(16):
            put(arr, x, y0 + h - 1, mortar)
        for jx in (j1, j2):
            for yy in range(y0, y0 + h):
                put(arr, jx, yy, mortar)
    if vein:
        for _ in range(4):
            x, y = rs.randint(1, 15, 2)
            put(arr, x, y, vein[0])
    return arr


def comb(name, pal, mortar):
    arr = blank()
    centers = []
    for j, cy in enumerate((2, 10)):
        for i in range(2):
            cx = (i * 8 + (4 if j else 0)) % 16
            centers.append((cx, cy))
    n = noise_field(seed_of(name), octaves=((4, 0.5), (8, 0.5)))
    for y in range(16):
        for x in range(16):
            ds = []
            for cx, cy in centers:
                for ox in (-16, 0, 16):
                    for oy in (-16, 0, 16):
                        ds.append(math.hypot(x - (cx + ox), (y - (cy + oy)) * 1.15))
            ds.sort()
            edge = ds[1] - ds[0] < 0.9
            if edge:
                arr[y, x] = (*mortar, 255)
            else:
                t = n[y, x]
                c = pal[3] if t < 0.2 else pal[0] if t < 0.55 else pal[1] if t < 0.85 else pal[2]
                arr[y, x] = (*c, 255)
    return arr


def ore(name, host_arr, ore_pal):
    arr = host_arr.copy()
    rs = np.random.RandomState(seed_of(name))
    dark, bright, deep = ore_pal[0], ore_pal[1], ore_pal[2]
    for _ in range(4):
        cx, cy = rs.randint(2, 14), rs.randint(2, 14)
        cells = {(0, 0)}
        for _ in range(rs.randint(3, 6)):
            bx, by = list(cells)[rs.randint(len(cells))]
            cells.add((bx + rs.choice([-1, 0, 1]), by + rs.choice([-1, 0, 1])))
        for dx, dy in cells:
            outline = shade(deep, 0.7)
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (dx + ox, dy + oy) not in cells:
                    put(arr, cx + dx + ox, cy + dy + oy, shade(tuple(arr[(cy + dy + oy) % 16, (cx + dx + ox) % 16][:3]), 0.7))
        for dx, dy in cells:
            put(arr, cx + dx, cy + dy, dark)
            if (dx, dy + 1) not in cells:
                put(arr, cx + dx, cy + dy, deep)
            elif (dx - 1, dy) not in cells or (dx, dy - 1) not in cells:
                put(arr, cx + dx, cy + dy, bright)
    return arr


def soil(name, pal):
    n = noise_field(seed_of(name), octaves=((8, 0.5), (16, 0.5)))
    arr = paint_palette(n, pal)
    rs = np.random.RandomState(seed_of(name + "pebble"))
    for _ in range(7):
        x, y = rs.randint(0, 16, 2)
        put(arr, x, y, mix(pal[3], (150, 150, 150), 0.35))
    return arr


def grass_top(name, pal):
    n = noise_field(seed_of(name + "top"), octaves=((8, 0.4), (16, 0.6)))
    arr = paint_palette(n, pal)
    return arr


def grass_side(name, pal, soil_arr):
    arr = soil_arr.copy()
    rs = np.random.RandomState(seed_of(name + "side"))
    top = grass_top(name, pal)
    for x in range(16):
        depth = 3 + int(rs.rand() * 3)
        for y in range(depth):
            arr[y, x] = top[y, x]
        if depth > 3:
            c = tuple(top[depth - 1, x][:3])
            put(arr, x, depth, shade(c, 0.8))
    return arr


def log_side(name, pal, stripe=None):
    arr = blank()
    rs = np.random.RandomState(seed_of(name))
    cols = [rs.choice(4) for _ in range(16)]
    n = noise_field(seed_of(name + "n"), octaves=((8, 1.0),))
    for x in range(16):
        base = pal[cols[x] % 4]
        for y in range(16):
            f = 0.9 + 0.2 * n[y, x]
            put(arr, x, y, shade(base, f))
    if stripe:
        for _ in range(9):
            x, y = rs.randint(0, 16), rs.randint(0, 14)
            for k in range(2):
                put(arr, x, y + k, stripe[0])
    return arr


def log_top(name, pal, ring):
    arr = blank()
    for y in range(16):
        for x in range(16):
            d = max(abs(x - 7.5), abs(y - 7.5))
            if d > 6.2:
                c = shade(pal[3], 1.0)
            else:
                k = int(d)
                c = ring[k % len(ring)] if k % 2 == 0 else shade(ring[0], 1.1)
            put(arr, x, y, c)
    return arr


def planks(name, pal):
    arr = blank()
    rs = np.random.RandomState(seed_of(name))
    n = noise_field(seed_of(name + "g"), octaves=((16, 1.0),))
    for b in range(4):
        base = pal[b % 3]
        for y in range(b * 4, b * 4 + 4):
            for x in range(16):
                f = 0.93 + 0.14 * n[y, x]
                put(arr, x, y, shade(base, f))
        for x in range(16):
            put(arr, x, b * 4 + 3, pal[3])
        x0 = rs.randint(2, 14)
        put(arr, x0, b * 4 + 1, shade(pal[3], 1.1))
    return arr


def leaves(name, pal):
    arr = blank()
    n = noise_field(seed_of(name), octaves=((6, 0.55), (16, 0.45)))
    rs = np.random.RandomState(seed_of(name + "h"))
    n = np.clip(n + (rs.rand(16, 16) - 0.5) * 0.35, 0, 1)
    for y in range(16):
        for x in range(16):
            v = n[y, x]
            if v < 0.2 and rs.rand() < 0.55:
                continue
            c = pal[3] if v < 0.3 else pal[0] if v < 0.55 else pal[1] if v < 0.8 else pal[2]
            put(arr, x, y, c)
    return arr


def gem_block(name, pal):
    arr = blank()
    for y in range(16):
        for x in range(16):
            t = ((x + y) % 16) / 15.0
            band = (x + y) // 4 % 3
            c = pal[1] if band == 0 else pal[0] if band == 1 else pal[2]
            f = 0.88 + 0.24 * (1 - abs(t - 0.5) * 2)
            put(arr, x, y, shade(c, f))
    for i in range(16):
        for (x, y) in ((i, 0), (i, 15), (0, i), (15, i)):
            put(arr, x, y, shade(pal[3], 0.9))
    for i in range(1, 15):
        put(arr, i, 1, shade(pal[2], 1.1))
        put(arr, 1, i, shade(pal[2], 1.05))
    for (x, y) in ((4, 4), (5, 4), (4, 5), (11, 10), (10, 11)):
        put(arr, x, y, (255, 255, 255))
    return arr


def glow_block(name, pal):
    n = noise_field(seed_of(name), octaves=((4, 0.4), (8, 0.6)))
    arr = blank()
    for y in range(16):
        for x in range(16):
            v = n[y, x]
            c = pal[3] if v < 0.2 else pal[0] if v < 0.5 else pal[1] if v < 0.8 else pal[2]
            put(arr, x, y, c)
    rs = np.random.RandomState(seed_of(name + "dots"))
    for _ in range(6):
        x, y = rs.randint(1, 15, 2)
        put(arr, x, y, pal[2])
        put(arr, x + 1, y, pal[1])
    return arr


def cluster(name, pal):
    arr = blank()
    dark, mid, light, deep = pal[3], pal[0], pal[1], pal[2]
    # three spikes: (base_x, height, half_width)
    spikes = [(4, 9, 2), (8, 14, 3), (12, 7, 2)]
    for bx, h, hw in spikes:
        for y in range(h):
            yy = 15 - y
            t = y / h
            half = max(0.0, hw * (1 - max(0.0, t - 0.55) / 0.45)) if t > 0.55 else hw
            half = hw if t <= 0.55 else hw * (1 - (t - 0.55) / 0.45)
            left = int(round(bx - half))
            right = int(round(bx + half))
            for x in range(left, right + 1):
                if x == left:
                    c = dark
                elif x == right:
                    c = mid
                elif x == left + 1:
                    c = light
                else:
                    c = mid
                put(arr, x, yy, c)
        put(arr, bx, 15 - h + 1, deep)
        put(arr, bx, 15 - h, deep)
    for x in range(2, 15):
        put(arr, x, 15, dark)
    return arr


# --------------------------------------------------------------------------
ITEM_SHAPES = {
    "gem": [
        "................",
        "................",
        ".....######.....",
        "....#bcccca#....",
        "...#bccbbbaa#...",
        "..#bcbbbbbbaa#..",
        "..#cbbbaaaaaa#..",
        "...#bbbaaaaa#...",
        "....#bbaaaa#....",
        ".....#baaa#.....",
        "......#aa#......",
        ".......##.......",
        "................",
        "................",
        "................",
        "................",
    ],
    "shard": [
        "................",
        "..........##....",
        ".........#cb#...",
        "........#cbba#..",
        ".......#cbbba#..",
        "......#cbbbaa#..",
        ".....#cbbbaa#...",
        "....#cbbbaa#....",
        "...#cbbbaa#.....",
        "..#bbbaa#.......",
        "..#bbaa#........",
        "...#aa#.........",
        "....##..........",
        "................",
        "................",
        "................",
    ],
    "ball": [
        "................",
        "................",
        "................",
        ".....######.....",
        "....#cbbbba#....",
        "...#cbbbbbba#...",
        "..#cbbbbbbbba#..",
        "..#cbbbbbbbba#..",
        "..#bbbbbbbbaa#..",
        "..#bbbbbbbaaa#..",
        "...#bbbbbaaa#...",
        "....#aaaaaa#....",
        ".....######.....",
        "................",
        "................",
        "................",
    ],
    "feather": [
        "................",
        "..............##",
        ".............#cb",
        "............#cbb",
        "...........#cbba",
        "..........#cbbba",
        ".........#cbbbaa",
        "........#cbbbaa#",
        ".......#cbbbaa#.",
        "......#bbbaa#...",
        ".....#bbaa#.....",
        "....#baa#.......",
        "...#aa#.........",
        "..#a#...........",
        ".##.............",
        "................",
    ],
    "tart": [
        "................",
        "................",
        "................",
        "................",
        "....########....",
        "..##bccccccb##..",
        ".#bcccbccbcccb#.",
        ".#cccbccccbcccb#"[:16],
        ".#bcccccccccccb#"[:16],
        ".#aaaaaaaaaaaaa#"[:16],
        ".#aaaaaaaaaaaaa#"[:16],
        "..##aaaaaaaaa##.",
        "....#########...",
        "................",
        "................",
        "................",
    ],
    "tuft": [
        "................",
        "......#..#......",
        ".....#c##c#.....",
        "....#cbbcbb#....",
        "...#cbbbbbbb#...",
        "..#cbbbbbbbbb#..",
        "..#bbbaabbbbb#..",
        "...#bbaaabbb#...",
        "....#baaaab#....",
        ".....#aaaa#.....",
        "......#aa#......",
        ".......##.......",
        "................",
        "................",
        "................",
        "................",
    ],
    "fang": [
        "................",
        "................",
        "....########....",
        "....#cccccb#....",
        ".....#cccbb#....",
        ".....#ccbb#.....",
        "......#cbb#.....",
        "......#cbb#.....",
        ".......#bb#.....",
        ".......#ba#.....",
        "........#a#.....",
        "........##......",
        "................",
        "................",
        "................",
        "................",
    ],
}


def item_icon(shape, pal):
    rows = [r.ljust(16, ".")[:16] for r in ITEM_SHAPES[shape]]
    legend = {"#": shade(pal[0], 0.55), "a": pal[0], "b": pal[1], "c": pal[2]}
    return from_ascii(rows, legend)


def portal_frames(c1, c2, frames=32):
    """Tall animated sheet (16 x 16*frames): a rotating spiral over a speckled dark base, in the spirit of a portal."""
    sheet = blank(16, 16 * frames)
    a = tuple(int(c1.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    b = tuple(int(c2.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    tones = [shade(a, 0.28), shade(a, 0.5), shade(a, 0.78), a, mix(a, b, 0.55), b]
    base_noise = noise_field(seed_of("portal" + c1), octaves=((8, 0.5), (16, 0.5)))
    rs = np.random.RandomState(seed_of("portalspeck" + c1))
    flicker = rs.rand(frames, 16, 16)
    for f in range(frames):
        t = 2 * math.pi * f / frames
        for y in range(16):
            for x in range(16):
                dx, dy = x - 7.5, y - 7.5
                r = math.hypot(dx, dy)
                theta = math.atan2(dy, dx)
                spiral = math.sin(2 * theta + 0.55 * r - t)
                ring = math.sin(0.9 * r - 2 * t) * 0.35
                v = 0.5 + 0.32 * spiral + 0.12 * ring + (base_noise[y, x] - 0.5) * 0.45
                v += (flicker[f, y, x] - 0.5) * 0.18
                idx = int(max(0, min(len(tones) - 1, v * len(tones))))
                c = tones[idx]
                alpha = 210 if idx < 3 else 235
                sheet[f * 16 + y, x] = (*c, alpha)
    return sheet


def polished(name, host_arr):
    """Smooth, lighter variant of a stone with a bevelled border."""
    arr = host_arr.copy()
    rs = np.random.RandomState(seed_of(name))
    h = arr.shape[0]
    for y in range(h):
        for x in range(16):
            px = arr[y, x]
            c = mix(tuple(px[:3]), (px[:3].mean(),) * 3, 0.45)
            c = tuple(int(v) for v in c)
            px[:3] = np.array(shade(c, 1.05 + (rs.rand() - 0.5) * 0.05), dtype=np.uint8)
    _bevel(arr, 0, 0, 16, 16)
    for i in range(1, 15):
        c = tuple(arr[1, i][:3])
        put(arr, i, 1, mix(c, (255, 255, 255), 0.06))
    return arr


def pillar_side(name, host_arr):
    arr = polished(name, host_arr)
    for x in (3, 12):
        for y in range(16):
            c = tuple(arr[y, x][:3])
            put(arr, x, y, shade(c, 0.72))
            c2 = tuple(arr[y, x + 1][:3])
            put(arr, x + 1, y, mix(c2, (255, 255, 255), 0.14))
    return arr


def pillar_top(name, host_arr):
    arr = polished(name, host_arr)
    for y in range(16):
        for x in range(16):
            d = max(abs(x - 7.5), abs(y - 7.5))
            if 4.4 < d < 5.6:
                c = tuple(arr[y, x][:3])
                put(arr, x, y, shade(c, 0.75))
    return arr


def lamp(name, pal):
    arr = blank()
    n = noise_field(seed_of(name), octaves=((4, 0.6), (8, 0.4)))
    for y in range(16):
        for x in range(16):
            edge = min(x, y, 15 - x, 15 - y)
            if edge == 0:
                c = shade(pal[3], 0.55)
            elif edge == 1:
                c = pal[3]
            elif edge == 2:
                c = shade(pal[3], 1.15)
            else:
                v = n[y, x]
                c = pal[0] if v < 0.4 else pal[1] if v < 0.75 else pal[2]
            put(arr, x, y, c)
    for (x, y) in ((1, 1), (14, 1), (1, 14), (14, 14)):
        put(arr, x, y, shade(pal[3], 0.5))
    for i in range(3, 13):
        put(arr, i, 7, pal[2])
        put(arr, 7, i, pal[2])
    return arr


def glass(name, pal):
    arr = blank()
    for y in range(16):
        for x in range(16):
            edge = min(x, y, 15 - x, 15 - y)
            if edge == 0:
                put(arr, x, y, pal[3], 255)
            elif edge == 1:
                put(arr, x, y, pal[0], 210)
            else:
                put(arr, x, y, pal[1], 70)
    for i in range(3, 9):
        put(arr, i, 3 + (i - 3), pal[2], 200)
        put(arr, i + 1, 3 + (i - 3), pal[2], 130)
    for i in range(9, 12):
        put(arr, i, i, pal[2], 160)
    return arr

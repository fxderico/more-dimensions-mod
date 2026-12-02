"""Small pixel art toolkit used by the texture generators (numpy + Pillow)."""
import hashlib
import numpy as np
from PIL import Image


def seed_of(name):
    return int(hashlib.md5(name.encode()).hexdigest()[:8], 16)


def blank(w=16, h=16):
    return np.zeros((h, w, 4), dtype=np.uint8)


def to_image(arr):
    return Image.fromarray(arr, "RGBA")


def save(arr, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    to_image(arr).save(path)


def noise_field(seed, w=16, h=16, octaves=((4, 0.5), (8, 0.3), (16, 0.2))):
    """Smooth tiling-agnostic value noise in [0, 1]."""
    rs = np.random.RandomState(seed % (2 ** 32))
    out = np.zeros((h, w), dtype=float)
    total = 0.0
    for cells, weight in octaves:
        grid = rs.rand(cells + 1, cells + 1)
        ys = np.linspace(0, cells, h, endpoint=False)
        xs = np.linspace(0, cells, w, endpoint=False)
        y0 = ys.astype(int)
        x0 = xs.astype(int)
        fy = (ys - y0)[:, None]
        fx = (xs - x0)[None, :]
        a = grid[y0][:, x0]
        b = grid[y0][:, x0 + 1]
        c = grid[y0 + 1][:, x0]
        d = grid[y0 + 1][:, x0 + 1]
        layer = a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + d * fx * fy
        out += layer * weight
        total += weight
    out /= total
    lo, hi = out.min(), out.max()
    return (out - lo) / (hi - lo + 1e-9)


def shade(color, f):
    return tuple(int(max(0, min(255, c * f))) for c in color)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def paint_palette(noise, pal):
    """pal = [base, mid, light, dark]; maps noise to those colours."""
    base, mid, light, dark = pal[0], pal[1], pal[2], pal[3]
    h, w = noise.shape
    arr = blank(w, h)
    for y in range(h):
        for x in range(w):
            n = noise[y, x]
            c = dark if n < 0.18 else base if n < 0.55 else mid if n < 0.85 else light
            arr[y, x] = (*c, 255)
    return arr


def put(arr, x, y, color, alpha=255):
    h, w = arr.shape[:2]
    if 0 <= x < w and 0 <= y < h:
        arr[y, x] = (*color[:3], alpha)


def fill_rect(arr, x, y, w, h, color, alpha=255):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            put(arr, xx, yy, color, alpha)


def from_ascii(rows, legend):
    """rows: list of equal length strings; legend: char -> rgb. '.' is clear."""
    h = len(rows)
    w = len(rows[0])
    arr = blank(w, h)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != "." and ch in legend:
                arr[y, x] = (*legend[ch], 255)
    return arr


def quantize(arr, colors, desaturate=1.0):
    """Squeeze a texture into a vanilla sized palette (blocks use about 7 colours) and mute it a little."""
    rgb = Image.fromarray(arr[..., :3], "RGB")
    if desaturate != 1.0:
        gray = np.array(rgb.convert("L"))[..., None].astype(float)
        mixed = gray + (np.array(rgb).astype(float) - gray) * desaturate
        rgb = Image.fromarray(np.clip(mixed, 0, 255).astype(np.uint8), "RGB")
    q = np.array(rgb.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB"))
    out = arr.copy()
    out[..., :3] = q
    return out

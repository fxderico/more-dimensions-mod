"""Renders docs/blocks.png: every block texture with its name underneath."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spec

ROOT = Path(__file__).resolve().parent.parent
TEX = ROOT / "src/client/resources/assets/multiverse/textures/block"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

GROUP_OF = {}
order = ["aether", "honey", "magma", "mushroom", "warden", "frozen", "crystal", "slime"]
hints = {
    "sky_": "aether", "cloud": "aether", "azure_": "aether", "golden_": "aether", "zenith_": "aether",
    "honey": "honey", "amber": "honey", "nectar": "honey", "hive_": "honey",
    "magma_stone": "magma", "volcanic": "magma", "cinder": "magma", "ember": "magma",
    "mycelium": "mushroom", "spore": "mushroom", "fungal": "mushroom", "glowcap": "mushroom",
    "sculk": "warden", "ancient_sculk": "warden", "echo": "warden", "abyssal": "warden",
    "frost": "frozen", "glacier": "frozen", "frozen": "frozen", "rime": "frozen",
    "prism": "crystal", "jelly": "slime", "gel_": "slime", "gloop": "slime",
}


def realm_of(block_id, block=None):
    if block and block.get('realm'):
        return block['realm']
    for key, realm in hints.items():
        if block_id.startswith(key):
            return realm
    raise KeyError(block_id)


def render(out, cell=150, icon=96, cols=7):
    names = {r["id"]: r["name"] for r in spec.REALMS}
    groups = {k: [] for k in order}
    for b in spec.BLOCKS:
        groups[realm_of(b["id"], b)].append((b["name"], TEX / (f"{b['id']}_top.png" if b["kind"] == "grass" else f"{b['id']}.png")))
    for r in spec.REALMS:
        groups[r["id"]].append((r["name"].replace("The ", "") + " Portal", TEX / f"{r['id']}_portal.png"))

    f_name = ImageFont.truetype(FONT, 13)
    f_head = ImageFont.truetype(BOLD, 22)
    pad = 16
    rows_h = []
    for k in order:
        n = len(groups[k])
        rows_h.append(40 + ((n + cols - 1) // cols) * (cell + 8))
    W = cols * cell + pad * 2
    H = sum(rows_h) + pad * 2 + 50
    img = Image.new("RGBA", (W, H), (24, 26, 32, 255))
    d = ImageDraw.Draw(img)
    d.text((pad, pad), "Project: Multiverse  |  all blocks", font=ImageFont.truetype(BOLD, 28), fill=(255, 255, 255))
    y = pad + 50
    for k, h in zip(order, rows_h):
        d.text((pad, y), names[k], font=f_head, fill=(255, 214, 120))
        d.line((pad, y + 32, W - pad, y + 32), fill=(70, 74, 84), width=1)
        y0 = y + 40
        for i, (name, path) in enumerate(groups[k]):
            tex = Image.open(path).convert("RGBA")
            tex = tex.crop((0, 0, 16, 16))
            tex = tex.resize((icon, icon), Image.NEAREST)
            cx = pad + (i % cols) * cell + (cell - icon) // 2
            cy = y0 + (i // cols) * (cell + 8)
            bg = Image.new("RGBA", (icon + 8, icon + 8), (44, 47, 56, 255))
            img.alpha_composite(bg, (cx - 4, cy - 4))
            img.alpha_composite(tex, (cx, cy))
            words = name.split(" ")
            lines, cur = [], ""
            for w in words:
                t = (cur + " " + w).strip()
                if d.textlength(t, font=f_name) > cell - 8 and cur:
                    lines.append(cur)
                    cur = w
                else:
                    cur = t
            lines.append(cur)
            for j, ln in enumerate(lines):
                tw = d.textlength(ln, font=f_name)
                d.text((pad + (i % cols) * cell + (cell - tw) / 2, cy + icon + 8 + j * 16), ln, font=f_name, fill=(225, 228, 235))
        y += h
    img.convert("RGB").save(out)


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/blocks.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    render(out)
    print(out)

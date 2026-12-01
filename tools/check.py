"""Sanity checks for the generated resources. Run: python3 tools/check.py"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import spec  # noqa: E402

ASSETS = ROOT / "src/client/resources/assets/multiverse"
DATA = ROOT / "src/main/resources/data/multiverse"
errors = []


def err(msg):
    errors.append(msg)


# 1. every json parses
for f in list((ROOT / "src").rglob("*.json")) + list((ROOT / "src").rglob("*.mcmeta")):
    try:
        json.loads(f.read_text())
    except Exception as e:  # noqa: BLE001
        err(f"bad json {f}: {e}")

# 2. no dash characters that read as AI text anywhere in tracked sources
bad = (chr(0x2014), chr(0x2013))
for ext in ("java", "py", "json", "md", "yml", "gradle", "properties"):
    for f in list(ROOT.rglob(f"*.{ext}")):
        if any(p in f.parts for p in (".gradle", "build", "run", ".git")):
            continue
        text = f.read_text(errors="ignore")
        if any(b in text for b in bad):
            err(f"dash character in {f.relative_to(ROOT)}")

# 3. block assets exist
ids = []
for b in spec.BLOCKS:
    ids.append(b["id"])
    if b["kind"] in ("ore", "cluster") and not b.get("drop"):
        err(f"{b['id']} has no drop")
manifest = json.loads((ROOT / "src/main/resources/multiverse_manifest.json").read_text())
for b in manifest["blocks"]:
    ids.append(b["id"]) if b["id"] not in ids else None
    if b["stairs_slab"]:
        ids.extend([b["id"] + "_stairs", b["id"] + "_slab"])
for i in set(ids):
    for rel in (f"blockstates/{i}.json", f"items/{i}.json"):
        if not (ASSETS / rel).exists():
            err(f"missing {rel}")
    if not (DATA / f"loot_table/blocks/{i}.json").exists():
        err(f"missing loot table for {i}")

# 4. every texture a model references exists
tex_dir = ASSETS / "textures"
for f in (ASSETS / "models").rglob("*.json"):
    d = json.loads(f.read_text())
    for v in d.get("textures", {}).values():
        if v.startswith("multiverse:") and not (tex_dir / (v.split(":")[1] + ".png")).exists():
            err(f"{f.name} references missing texture {v}")

# 5. lang
lang = json.loads((ASSETS / "lang/en_us.json").read_text())
for b in manifest["blocks"]:
    if f"block.multiverse.{b['id']}" not in lang:
        err(f"no lang for block {b['id']}")
for r in manifest["realms"]:
    for key in (f"block.multiverse.{r['id']}_portal", f"realm.multiverse.{r['id']}"):
        if key not in lang:
            err(f"no lang {key}")
for m in manifest["mobs"]:
    for key in (f"entity.multiverse.{m}", f"item.multiverse.{m}_spawn_egg"):
        if key not in lang:
            err(f"no lang {key}")
    if not (ASSETS / f"entity_models/{m}.json").exists():
        err(f"no model for {m}")
    if not (DATA / f"loot_table/entities/{m}.json").exists():
        err(f"no loot for {m}")

# 6. worldgen cross references
placed = {p.stem for p in (DATA / "worldgen/placed_feature").glob("*.json")}
for f in (DATA / "worldgen/biome").glob("*.json"):
    d = json.loads(f.read_text())
    for step in d["features"]:
        for fid in step:
            if fid.startswith("multiverse:") and fid.split(":")[1] not in placed:
                err(f"{f.name} uses unknown feature {fid}")
for r in manifest["realms"]:
    for rel in (f"dimension/{r['id']}.json", f"dimension_type/{r['id']}.json", f"worldgen/noise_settings/{r['id']}.json",
                f"tags/block/frames/{r['id']}.json"):
        if not (DATA / rel).exists():
            err(f"missing {rel}")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print("all checks passed")

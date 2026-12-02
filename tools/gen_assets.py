"""Generates textures, models, blockstates, item definitions, lang and loot tables."""
import json
import re
import zipfile
import glob
from pathlib import Path

import numpy as np

import spec
import tex_blocks as tb
import mobs
from pixel import save as _save, blank, put, shade, to_image, quantize

ROOT = Path(__file__).resolve().parent.parent

# Colours per texture, measured from the vanilla textures: stone 4, planks 7, bricks 7, ores 9 to 10, glow blocks 8.
PALETTE = {"stone": 7, "bricks": 7, "soil": 7, "grass": 7, "log": 7, "planks": 7, "polished": 7, "pillar": 7, "ore": 10,
           "comb": 7, "gem": 8, "glow": 8, "lamp": 8, "leaves": 6, "cluster": 8}
MUTE = {"stone": 0.82, "bricks": 0.82, "soil": 0.85, "grass": 0.9, "log": 0.85, "planks": 0.85, "polished": 0.82, "pillar": 0.82,
        "ore": 0.85, "leaves": 0.9}


def save(arr, path):
    """Saves a block texture, squeezed into a vanilla sized palette. Glass and animated sheets keep their alpha untouched."""
    stem = path.stem
    for suffix in ("_top", "_side"):
        if stem.endswith(suffix):
            stem = stem[: -len(suffix)]
    kind = next((b["kind"] for b in spec.BLOCKS if b["id"] == stem), None)
    if kind in PALETTE and arr.shape[0] == 16:
        arr = quantize(arr, PALETTE[kind], MUTE.get(kind, 1.0))
    elif path.parent.name == "item" and arr.shape[0] == 16:
        arr = quantize(arr, 8)
    _save(arr, path)
ASSETS = ROOT / "src/client/resources/assets/multiverse"
DATA = ROOT / "src/main/resources/data/multiverse"
MCDATA = ROOT / "src/main/resources/data/minecraft"
NS = "multiverse"


def wjson(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n")


def vanilla_asset(rel):
    jar = glob.glob(str(ROOT / ".gradle/loom-cache/minecraftMaven/net/minecraft/minecraft-clientOnly-*/*/minecraft-clientOnly-*v2.jar"))[0]
    with zipfile.ZipFile(jar) as z:
        return z.read(rel).decode()


def block_by_id(i):
    return next(b for b in spec.BLOCKS if b["id"] == i)


# ---------------------------------------------------------------- textures
_tex_cache = {}


def base_texture(b):
    """16x16 main texture of a block (used as host for ores and stairs)."""
    i = b["id"]
    if i in _tex_cache:
        return _tex_cache[i]
    k = b["kind"]
    pal = b.get("pal")
    if k == "stone":
        arr = tb.stone(i, pal, b.get("vein"))
    elif k == "bricks":
        arr = tb.bricks(i, pal, b["mortar"], b.get("vein"))
    elif k == "comb":
        arr = tb.comb(i, pal, b["mortar"])
    elif k == "soil":
        arr = tb.soil(i, pal)
    elif k == "planks":
        arr = tb.planks(i, pal)
    elif k == "leaves":
        arr = tb.leaves(i, pal)
    elif k == "gem":
        arr = tb.gem_block(i, pal)
    elif k == "glow":
        arr = tb.glow_block(i, pal)
    elif k == "cluster":
        arr = tb.cluster(i, pal)
    elif k == "ore":
        arr = tb.ore(i, base_texture(block_by_id(b["host"])), b["ore"])
    elif k == "polished":
        arr = tb.polished(i, base_texture(block_by_id(b["host"])))
    elif k == "pillar":
        arr = tb.pillar_side(i, base_texture(block_by_id(b["host"])))
    elif k == "lamp":
        arr = tb.lamp(i, pal)
    elif k == "glass":
        arr = tb.glass(i, pal)
    elif k == "grass":
        arr = tb.grass_top(i, pal)
    elif k == "log":
        arr = tb.log_side(i, pal, b.get("stripe"))
    else:
        raise ValueError(k)
    _tex_cache[i] = arr
    return arr


def gen_block_textures():
    tdir = ASSETS / "textures/block"
    for b in spec.BLOCKS:
        i, k = b["id"], b["kind"]
        if k == "grass":
            save(tb.grass_top(i, b["pal"]), tdir / f"{i}_top.png")
            save(tb.grass_side(i, b["pal"], base_texture(block_by_id(b["soil"]))), tdir / f"{i}_side.png")
        elif k == "log":
            save(tb.log_side(i, b["pal"], b.get("stripe")), tdir / f"{i}.png")
            save(tb.log_top(i, b["pal"], b["ring"]), tdir / f"{i}_top.png")
        elif k == "pillar":
            save(base_texture(b), tdir / f"{i}.png")
            save(tb.pillar_top(i, base_texture(block_by_id(b["host"]))), tdir / f"{i}_top.png")
        else:
            save(base_texture(b), tdir / f"{i}.png")
    vanilla = ASSETS.parent / "minecraft/textures/block"
    save(tb.portal_frames("#8a2be2", "#e6b0ff"), vanilla / "nether_portal.png")
    (vanilla / "nether_portal.png.mcmeta").write_text(json.dumps({"animation": {"frametime": 2, "interpolate": True}}) + "\n")
    for r in spec.REALMS:
        c1, c2 = r["portal"]
        sheet = tb.portal_frames(c1, c2)
        save(sheet, tdir / f"{r['id']}_portal.png")
        (tdir / f"{r['id']}_portal.png.mcmeta").write_text(json.dumps({"animation": {"frametime": 2, "interpolate": True}}) + "\n")


EGG = [
    "................",
    "......####......",
    ".....#AAAA#.....",
    "....#AAAAAA#....",
    "...#AABBAAAA#...",
    "...#ABBBAAAA#...",
    "..#AAABAAABBA#..",
    "..#AAAAAABBBA#..",
    "..#AABBAAAABA#..",
    "..#ABBBAAAAAA#..",
    "..#AABAAAABBA#..",
    "...#AAAAAABBA#..",
    "...#AAAAAAAA#...",
    "....#AAAAAA#....",
    ".....######.....",
    "................",
]


def spawn_egg(c1, c2):
    rows = [r.ljust(16, ".")[:16] for r in EGG]
    from pixel import from_ascii
    a, b = mobs.hx(c1), mobs.hx(c2)
    return from_ascii(rows, {"#": shade(a, 0.45), "A": a, "B": b})


def gen_item_textures():
    idir = ASSETS / "textures/item"
    for it in spec.ITEMS:
        save(tb.item_icon(it["shape"], it["pal"]), idir / f"{it['id']}.png")
    for m in spec.MOBS:
        save(spawn_egg(*m["eggs"]), idir / f"{m['id']}_spawn_egg.png")


def gen_mob_assets():
    for mid, sp in mobs.SPECS.items():
        mobs.export_spec(mid, sp, ASSETS / "entity_models", ASSETS / "textures/entity")


# ---------------------------------------------------------------- models
def item_def(model):
    return {"model": {"type": "minecraft:model", "model": model}}


def block_model(parent, textures, **extra):
    d = {"parent": parent, "textures": textures}
    d.update(extra)
    return d


def variants(model, **rot):
    d = {"model": model}
    d.update(rot)
    return d


def has_slab_stairs(b):
    return b.get("slab") or b["kind"] in ("bricks", "comb", "planks", "polished") or b["id"] in ("cloudstone", "honey_stone", "volcanic_rock",
                                                                  "magma_stone", "mycelium_stone", "sculkstone",
                                                                  "froststone", "prism_stone", "jelly_stone")


def stair_slab_ids(b):
    return [f"{b['id']}_stairs", f"{b['id']}_slab"] if has_slab_stairs(b) else []


def full_texture(b):
    k = b["kind"]
    if k == "log":
        return f"{NS}:block/{b['id']}"
    return f"{NS}:block/{b['id']}"


def gen_models():
    bm = ASSETS / "models/block"
    im = ASSETS / "models/item"
    st = ASSETS / "blockstates"
    it = ASSETS / "items"
    for b in spec.BLOCKS:
        i, k = b["id"], b["kind"]
        tex = f"{NS}:block/{i}"
        if k == "grass":
            soil = block_by_id(b["soil"])
            wjson(bm / f"{i}.json", block_model("minecraft:block/cube_bottom_top", {
                "top": f"{NS}:block/{i}_top", "side": f"{NS}:block/{i}_side", "bottom": f"{NS}:block/{b['soil']}"}))
            wjson(st / f"{i}.json", {"variants": {"": variants(f"{NS}:block/{i}")}})
        elif k in ("log", "pillar"):
            wjson(bm / f"{i}.json", block_model("minecraft:block/cube_column", {"end": f"{tex}_top", "side": tex}))
            wjson(bm / f"{i}_horizontal.json", block_model("minecraft:block/cube_column_horizontal", {"end": f"{tex}_top", "side": tex}))
            wjson(st / f"{i}.json", {"variants": {
                "axis=y": variants(f"{NS}:block/{i}"),
                "axis=z": variants(f"{NS}:block/{i}_horizontal", x=90),
                "axis=x": variants(f"{NS}:block/{i}_horizontal", x=90, y=90)}})
        elif k == "cluster":
            wjson(bm / f"{i}.json", block_model("minecraft:block/cross", {"cross": tex}))
            wjson(st / f"{i}.json", {"variants": {
                "facing=up": variants(f"{NS}:block/{i}"),
                "facing=down": variants(f"{NS}:block/{i}", x=180),
                "facing=north": variants(f"{NS}:block/{i}", x=90),
                "facing=east": variants(f"{NS}:block/{i}", x=90, y=90),
                "facing=south": variants(f"{NS}:block/{i}", x=90, y=180),
                "facing=west": variants(f"{NS}:block/{i}", x=90, y=270)}})
        else:
            wjson(bm / f"{i}.json", block_model("minecraft:block/cube_all", {"all": tex}))
            wjson(st / f"{i}.json", {"variants": {"": variants(f"{NS}:block/{i}")}})
        if k == "cluster":
            wjson(im / f"{i}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": tex}})
            wjson(it / f"{i}.json", item_def(f"{NS}:item/{i}"))
        else:
            wjson(it / f"{i}.json", item_def(f"{NS}:block/{i}"))
        if has_slab_stairs(b):
            sides = {"bottom": tex, "side": tex, "top": tex}
            if k == "log":
                pass
            for part, parent in (("stairs", "minecraft:block/stairs"), ("stairs_inner", "minecraft:block/inner_stairs"),
                                 ("stairs_outer", "minecraft:block/outer_stairs"), ("slab", "minecraft:block/slab"),
                                 ("slab_top", "minecraft:block/slab_top")):
                wjson(bm / f"{i}_{part}.json", block_model(parent, sides))
            s_txt = vanilla_asset("assets/minecraft/blockstates/oak_stairs.json")
            s_txt = s_txt.replace("minecraft:block/oak_stairs_inner", f"{NS}:block/{i}_stairs_inner") \
                .replace("minecraft:block/oak_stairs_outer", f"{NS}:block/{i}_stairs_outer") \
                .replace("minecraft:block/oak_stairs", f"{NS}:block/{i}_stairs")
            (st / f"{i}_stairs.json").write_text(s_txt)
            wjson(st / f"{i}_slab.json", {"variants": {
                "type=bottom": variants(f"{NS}:block/{i}_slab"),
                "type=top": variants(f"{NS}:block/{i}_slab_top"),
                "type=double": variants(f"{NS}:block/{i}")}})
            wjson(it / f"{i}_stairs.json", item_def(f"{NS}:block/{i}_stairs"))
            wjson(it / f"{i}_slab.json", item_def(f"{NS}:block/{i}_slab"))
    # portals
    for r in spec.REALMS:
        pid = f"{r['id']}_portal"
        tex = f"{NS}:block/{pid}"
        for suffix in ("ns", "ew"):
            txt = vanilla_asset(f"assets/minecraft/models/block/nether_portal_{suffix}.json")
            txt = txt.replace('"block/nether_portal"', f'"{tex}"')
            (bm / f"{pid}_{suffix}.json").write_text(txt)
        wjson(st / f"{pid}.json", {"variants": {
            "axis=x": variants(f"{NS}:block/{pid}_ns"), "axis=z": variants(f"{NS}:block/{pid}_ew")}})
    # items
    for t in spec.ITEMS:
        i = t["id"]
        wjson(im / f"{i}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{i}"}})
        wjson(it / f"{i}.json", item_def(f"{NS}:item/{i}"))
    for m in spec.MOBS:
        i = f"{m['id']}_spawn_egg"
        wjson(im / f"{i}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{i}"}})
        wjson(it / f"{i}.json", item_def(f"{NS}:item/{i}"))


# ---------------------------------------------------------------- lang
def gen_lang():
    lang = {"itemGroup.multiverse.main": "Project: Multiverse", "itemGroup.multiverse.mobs": "Project: Multiverse Mobs"}
    for b in spec.BLOCKS:
        lang[f"block.{NS}.{b['id']}"] = b["name"]
        if has_slab_stairs(b):
            lang[f"block.{NS}.{b['id']}_stairs"] = b["name"].replace("Bricks", "Brick") + " Stairs" if b["kind"] in ("bricks", "comb") else b["name"] + " Stairs"
            lang[f"block.{NS}.{b['id']}_slab"] = b["name"].replace("Bricks", "Brick") + " Slab" if b["kind"] in ("bricks", "comb") else b["name"] + " Slab"
    for r in spec.REALMS:
        lang[f"block.{NS}.{r['id']}_portal"] = r["name"].replace("The ", "") + " Portal"
        lang[f"realm.{NS}.{r['id']}"] = r["name"]
    for t in spec.ITEMS:
        lang[f"item.{NS}.{t['id']}"] = t["name"]
    for m in spec.MOBS:
        lang[f"entity.{NS}.{m['id']}"] = m["name"]
        lang[f"item.{NS}.{m['id']}_spawn_egg"] = f"{m['name']} Spawn Egg"
    lang.update({
        "multiverse.portal.no_return": "The way back is lost, so the portal sends you home.",
        "multiverse.command.portal_built": "Built a %s portal at %s.",
        "multiverse.command.unknown_realm": "Unknown realm: %s",
        "multiverse.command.travelled": "Travelled to %s.",
        "multiverse.command.where": "You are in %s. Previous dimensions: %s.",
        "multiverse.command.realm_list": "Realms: %s",
        "multiverse.tooltip.portal_hint": "Light the frame with flint and steel",
    })
    wjson(ASSETS.parent / "multiverse/lang/en_us.json", dict(sorted(lang.items())))


# ---------------------------------------------------------------- loot
def silk():
    return [{"condition": "minecraft:match_tool", "predicate": {"predicates": {"minecraft:enchantments": [
        {"enchantments": "minecraft:silk_touch", "levels": {"min": 1}}]}}}]


def loot_self(bid):
    return {"type": "minecraft:block", "random_sequence": f"{NS}:blocks/{bid}", "pools": [{"rolls": 1.0, "bonus_rolls": 0.0,
            "conditions": [{"condition": "minecraft:survives_explosion"}],
            "entries": [{"type": "minecraft:item", "name": f"{NS}:{bid}"}]}]}


def loot_drop(bid, drop, lo=1, hi=2, ore=True):
    fns = [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}]
    if ore:
        fns.append({"function": "minecraft:apply_bonus", "enchantment": "minecraft:fortune", "formula": "minecraft:ore_drops"})
    fns.append({"function": "minecraft:explosion_decay"})
    return {"type": "minecraft:block", "random_sequence": f"{NS}:blocks/{bid}", "pools": [{"rolls": 1.0, "bonus_rolls": 0.0,
            "entries": [{"type": "minecraft:alternatives", "children": [
                {"type": "minecraft:item", "name": f"{NS}:{bid}", "conditions": silk()},
                {"type": "minecraft:item", "name": f"{NS}:{drop}", "functions": fns}]}]}]}


def loot_silk_or(bid, other):
    return {"type": "minecraft:block", "random_sequence": f"{NS}:blocks/{bid}", "pools": [{"rolls": 1.0, "bonus_rolls": 0.0,
            "entries": [{"type": "minecraft:alternatives", "children": [
                {"type": "minecraft:item", "name": f"{NS}:{bid}", "conditions": silk()},
                {"type": "minecraft:item", "name": f"{NS}:{other}", "conditions": [{"condition": "minecraft:survives_explosion"}]}]}]}]}


def loot_leaves(bid):
    shears = [{"condition": "minecraft:any_of", "terms": [
        {"condition": "minecraft:match_tool", "predicate": {"items": "minecraft:shears"}},
        {"condition": "minecraft:match_tool", "predicate": {"predicates": {"minecraft:enchantments": [
            {"enchantments": "minecraft:silk_touch", "levels": {"min": 1}}]}}}]}]
    return {"type": "minecraft:block", "random_sequence": f"{NS}:blocks/{bid}", "pools": [
        {"rolls": 1.0, "bonus_rolls": 0.0, "entries": [{"type": "minecraft:item", "name": f"{NS}:{bid}", "conditions": shears}]},
        {"rolls": 1.0, "bonus_rolls": 0.0, "conditions": [{"condition": "minecraft:inverted", "term": {"condition": "minecraft:any_of", "terms": [
            {"condition": "minecraft:match_tool", "predicate": {"items": "minecraft:shears"}},
            {"condition": "minecraft:match_tool", "predicate": {"predicates": {"minecraft:enchantments": [
                {"enchantments": "minecraft:silk_touch", "levels": {"min": 1}}]}}}]}}],
         "entries": [{"type": "minecraft:item", "name": "minecraft:stick", "conditions": [
             {"condition": "minecraft:table_bonus", "enchantment": "minecraft:fortune", "chances": [0.02, 0.022, 0.025, 0.033, 0.1]}],
             "functions": [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": 1, "max": 2}}]}]}]}


def loot_slab(bid):
    return {"type": "minecraft:block", "random_sequence": f"{NS}:blocks/{bid}", "pools": [{"rolls": 1.0, "bonus_rolls": 0.0,
            "entries": [{"type": "minecraft:item", "name": f"{NS}:{bid}", "functions": [
                {"function": "minecraft:set_count", "count": 2.0, "add": False, "conditions": [
                    {"condition": "minecraft:block_state_property", "block": f"{NS}:{bid}", "properties": {"type": "double"}}]},
                {"function": "minecraft:explosion_decay"}]}]}]}


def gen_loot():
    ld = DATA / "loot_table/blocks"
    for b in spec.BLOCKS:
        i, k = b["id"], b["kind"]
        if k in ("ore",):
            wjson(ld / f"{i}.json", loot_drop(i, b["drop"], 1, 3))
        elif k == "cluster":
            wjson(ld / f"{i}.json", loot_drop(i, b["drop"], 1, 3))
        elif k == "leaves":
            wjson(ld / f"{i}.json", loot_leaves(i))
        elif k == "grass":
            wjson(ld / f"{i}.json", loot_silk_or(i, b["soil"]))
        else:
            wjson(ld / f"{i}.json", loot_self(i))
        if has_slab_stairs(b):
            wjson(ld / f"{i}_stairs.json", loot_self(f"{i}_stairs"))
            wjson(ld / f"{i}_slab.json", loot_slab(f"{i}_slab"))

    # mob loot
    ed = DATA / "loot_table/entities"

    def mob(mid, entries):
        pools = []
        for item, lo, hi, chance in entries:
            pool = {"rolls": 1.0, "bonus_rolls": 0.0, "entries": [{"type": "minecraft:item", "name": item, "functions": [
                {"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}},
                {"function": "minecraft:enchanted_count_increase", "enchantment": "minecraft:looting",
                 "count": {"type": "minecraft:uniform", "min": 0, "max": 1}}]}]}
            if chance < 1.0:
                pool["conditions"] = [{"condition": "minecraft:random_chance", "chance": chance}]
            pools.append(pool)
        wjson(ed / f"{mid}.json", {"type": "minecraft:entity", "random_sequence": f"{NS}:entities/{mid}", "pools": pools})

    mob("sky_moa", [("minecraft:feather", 0, 2, 1.0), (f"{NS}:moa_feather", 0, 1, 0.6), ("minecraft:chicken", 1, 1, 1.0)])
    mob("zephyr", [("minecraft:snowball", 1, 3, 1.0), (f"{NS}:zenith_gem", 0, 1, 0.25)])
    mob("honey_golem", [("minecraft:honeycomb", 2, 5, 1.0), (f"{NS}:amber", 0, 2, 0.5), ("minecraft:honey_bottle", 0, 1, 0.3)])
    mob("magma_hound", [(f"{NS}:hound_fang", 0, 2, 0.7), (f"{NS}:cinder_shard", 0, 2, 0.5), ("minecraft:blaze_powder", 0, 1, 0.2)])
    mob("sporeling", [("minecraft:brown_mushroom", 1, 3, 1.0), (f"{NS}:spore_shard", 0, 1, 0.45)])
    mob("sculk_stalker", [(f"{NS}:echo_fragment", 0, 2, 0.6), ("minecraft:sculk", 0, 2, 0.4), ("minecraft:echo_shard", 0, 1, 0.05)])
    mob("frost_yeti", [(f"{NS}:yeti_fur", 1, 3, 1.0), (f"{NS}:frost_shard", 0, 2, 0.5), ("minecraft:snowball", 2, 6, 1.0)])
    mob("crystal_beetle", [(f"{NS}:prism_shard", 0, 2, 0.8), ("minecraft:amethyst_shard", 0, 2, 0.5)])
    mob("nectar_wasp", [("minecraft:honeycomb", 0, 2, 0.8), (f"{NS}:amber", 0, 1, 0.3), ("minecraft:honey_bottle", 0, 1, 0.1)])
    mob("glow_stag", [("minecraft:leather", 0, 2, 1.0), (f"{NS}:spore_shard", 0, 2, 0.6), ("minecraft:glow_berries", 0, 2, 0.4)])
    mob("ember_wraith", [("minecraft:blaze_powder", 0, 2, 0.6), (f"{NS}:cinder_shard", 1, 3, 1.0), ("minecraft:coal", 0, 2, 0.5)])
    mob("prism_moth", [(f"{NS}:prism_shard", 0, 1, 0.5), ("minecraft:glowstone_dust", 0, 2, 0.5)])
    mob("frost_hare", [("minecraft:rabbit_hide", 0, 2, 0.8), ("minecraft:rabbit", 0, 1, 0.6), (f"{NS}:frost_shard", 0, 1, 0.2)])
    mob("jelly_hopper", [(f"{NS}:gloop_ball", 1, 2, 1.0), ("minecraft:slime_ball", 0, 1, 0.4)])


# ---------------------------------------------------------------- tags
def tag(path, values, replace=False):
    wjson(path, {"replace": replace, "values": values})


def gen_tags():
    mc = ROOT / "src/main/resources/data/minecraft/tags/block"
    ours = DATA / "tags/block"
    pickaxe, axe, shovel, hoe = [], [], [], []
    logs, leaves, planks, stairs, slabs = [], [], [], [], []
    carver = []
    for b in spec.BLOCKS:
        i, k = b["id"], b["kind"]
        full = f"{NS}:{i}"
        if k in ("stone", "bricks", "comb", "ore", "gem", "cluster", "polished", "pillar", "lamp", "glass"):
            pickaxe.append(full)
        elif k == "glow":
            pickaxe.append(full)
        elif k in ("soil", "grass"):
            shovel.append(full)
        elif k == "log" or k == "planks":
            axe.append(full)
        elif k == "leaves":
            hoe.append(full)
        if k == "log":
            logs.append(full)
        if k == "leaves":
            leaves.append(full)
        if k == "planks":
            planks.append(full)
        if k in ("stone", "ore", "soil", "grass"):
            carver.append(full)
        if has_slab_stairs(b):
            (axe if k == "planks" else pickaxe).extend([f"{NS}:{i}_stairs", f"{NS}:{i}_slab"])
            stairs.append(f"{NS}:{i}_stairs")
            slabs.append(f"{NS}:{i}_slab")
    tag(mc / "mineable/pickaxe.json", pickaxe)
    tag(mc / "mineable/axe.json", axe)
    tag(mc / "mineable/shovel.json", shovel)
    tag(mc / "mineable/hoe.json", hoe)
    tag(mc / "logs.json", logs)
    tag(mc / "logs_that_burn.json", logs)
    tag(mc / "leaves.json", leaves)
    tag(mc / "planks.json", planks)
    tag(mc / "stairs.json", stairs)
    tag(mc / "wooden_stairs.json", [s for s in stairs if any(w in s for w in ("azure", "fungal", "hive", "frost"))])
    tag(mc / "slabs.json", slabs)
    tag(mc / "wooden_slabs.json", [s for s in slabs if any(w in s for w in ("azure", "fungal", "hive", "frost"))])
    tag(mc / "overworld_carver_replaceables.json", carver)
    tag(mc / "needs_stone_tool.json", [f"{NS}:{b['id']}" for b in spec.BLOCKS if b["kind"] in ("ore", "cluster")])
    tag(mc / "sword_efficient.json", leaves)
    # also mark soil like blocks
    tag(mc / "dirt.json", [f"{NS}:{b['id']}" for b in spec.BLOCKS if b["kind"] in ("soil", "grass")])
    tag(mc / "base_stone_overworld.json", [f"{NS}:{r['base'].split(':')[1]}" for r in spec.REALMS])
    # frames
    for r in spec.REALMS:
        tag(ours / f"frames/{r['id']}.json", [f"minecraft:{f}" for f in r["frame"]])
    tag(ours / "portals.json", [f"{NS}:{r['id']}_portal" for r in spec.REALMS])
    tag(mc / "portals.json", [f"{NS}:{r['id']}_portal" for r in spec.REALMS])
    # items tags
    mci = ROOT / "src/main/resources/data/minecraft/tags/item"
    tag(mci / "logs.json", logs)
    tag(mci / "logs_that_burn.json", logs)
    tag(mci / "planks.json", planks)
    tag(mci / "leaves.json", leaves)
    tag(mci / "stairs.json", stairs)
    tag(mci / "slabs.json", slabs)
    tag(mci / "wooden_stairs.json", [s for s in stairs if any(w in s for w in ("azure", "fungal", "hive", "frost"))])
    tag(mci / "wooden_slabs.json", [s for s in slabs if any(w in s for w in ("azure", "fungal", "hive", "frost"))])
    tag(mci / "stone_crafting_materials.json", [f"{NS}:{r['base'].split(':')[1]}" for r in spec.REALMS])
    tag(mci / "stone_tool_materials.json", [f"{NS}:{r['base'].split(':')[1]}" for r in spec.REALMS])
    # beacons: copper and every realm gem work, and the gem blocks can build the pyramid
    copper = ["copper_block", "exposed_copper", "weathered_copper", "oxidized_copper", "waxed_copper_block",
              "waxed_exposed_copper", "waxed_weathered_copper", "waxed_oxidized_copper"]
    tag(mc / "beacon_base_blocks.json", [f"minecraft:{c}" for c in copper] +
        [f"{NS}:{b['id']}" for b in spec.BLOCKS if b["kind"] == "gem"])
    tag(mci / "beacon_payment_items.json", ["minecraft:copper_ingot"] + [f"{NS}:{i}" for i in (
        "zenith_gem", "amber", "cinder_shard", "spore_shard", "echo_fragment", "frost_shard", "prism_shard", "gloop_ball")])
    # entity tags
    ent = ROOT / "src/main/resources/data/minecraft/tags/entity_type"
    tag(ent / "powder_snow_walkable_mobs.json", [f"{NS}:frost_yeti"])
    tag(ent / "freeze_immune_entity_types.json", [f"{NS}:frost_yeti"])
    tag(ent / "fall_damage_immune.json", [f"{NS}:zephyr", f"{NS}:sky_moa", f"{NS}:jelly_hopper"])


# ---------------------------------------------------------------- recipes
def shaped(pattern, key, result, count=1, category="building"):
    return {"type": "minecraft:crafting_shaped", "category": category, "pattern": pattern, "key": key,
            "result": {"id": result, "count": count}}


def shapeless(ings, result, count=1, category="misc"):
    return {"type": "minecraft:crafting_shapeless", "category": category, "ingredients": ings,
            "result": {"id": result, "count": count}}


def gen_recipes():
    rd = DATA / "recipe"
    for b in spec.BLOCKS:
        i, k = b["id"], b["kind"]
        me = f"{NS}:{i}"
        if has_slab_stairs(b):
            wjson(rd / f"{i}_stairs.json", shaped(["#  ", "## ", "###"], {"#": me}, f"{me}_stairs", 4))
            wjson(rd / f"{i}_slab.json", shaped(["###"], {"#": me}, f"{me}_slab", 6))
        if k == "log":
            wood = i[:-4]
            wjson(rd / f"{wood}_planks.json", shapeless([me], f"{NS}:{wood}_planks", 4, "building"))
        if k == "gem":
            drop = {"zenith_block": "zenith_gem", "amber_block": "amber", "cinder_block": "cinder_shard"}[i]
            wjson(rd / f"{i}.json", shaped(["###", "###", "###"], {"#": f"{NS}:{drop}"}, me))
            wjson(rd / f"{drop}_from_{i}.json", shapeless([me], f"{NS}:{drop}", 9))
    brick_src = {"cloudstone_bricks": "cloudstone", "honey_stone_bricks": "honey_stone", "volcanic_bricks": "volcanic_rock",
                 "mycelium_stone_bricks": "mycelium_stone", "ancient_sculk_bricks": "sculkstone", "glacier_bricks": "froststone",
                 "prism_bricks": "prism_stone", "jelly_bricks": "jelly_stone"}
    for out, src in brick_src.items():
        wjson(rd / f"{out}.json", shaped(["##", "##"], {"#": f"{NS}:{src}"}, f"{NS}:{out}", 4))
    wjson(rd / "honeycomb_bricks.json", shaped(["##", "##"], {"#": "minecraft:honeycomb"}, f"{NS}:honeycomb_bricks", 4))
    wjson(rd / "honey_tart.json", shaped(["ABA", "CCC"], {"A": "minecraft:honey_bottle", "B": f"{NS}:amber", "C": "minecraft:wheat"},
                                         f"{NS}:honey_tart", 2, "misc"))
    wjson(rd / "moa_feather_to_arrow.json", shaped(["F", "S", "#"], {"F": f"{NS}:moa_feather", "S": "minecraft:stick", "#": "minecraft:flint"},
                                                   "minecraft:arrow", 8, "equipment"))
    for r in spec.REALMS:
        pass


# ---------------------------------------------------------------- manifest
def gen_manifest():
    """Registry manifest read by the Java side so ids can never drift from the assets."""
    blocks = []
    for b in spec.BLOCKS:
        blocks.append({"id": b["id"], "kind": b["kind"], "light": b.get("light", 0), "stairs_slab": has_slab_stairs(b),
                       "drop": b.get("drop")})
    items = [t["id"] for t in spec.ITEMS]
    realms = [{"id": r["id"], "name": r["name"], "base": r["base"], "color": int(r["portal"][0].lstrip("#"), 16),
               "default_frame": "minecraft:" + r.get("default_frame", r["frame"][0])} for r in spec.REALMS]
    mobs_ = [m["id"] for m in spec.MOBS]
    wjson(ROOT / "src/main/resources/multiverse_manifest.json", {"blocks": blocks, "items": items, "realms": realms, "mobs": mobs_})


# ---------------------------------------------------------------- main
def run():
    gen_block_textures()
    gen_item_textures()
    gen_mob_assets()
    gen_models()
    gen_lang()
    gen_loot()
    gen_tags()
    gen_recipes()
    gen_manifest()

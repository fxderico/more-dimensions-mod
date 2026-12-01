"""Single source of truth for blocks, items, realms and mobs.

Everything under src/main/resources/assets and src/main/resources/data that is
mechanical (textures, models, blockstates, loot tables, lang, worldgen) is
produced from this file by tools/generate.py. The Java side registers the same
ids by name and tools/check.py verifies both stay in sync.
"""

MOD = "multiverse"


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ramp(*hexes):
    return [rgb(h) for h in hexes]


# ----------------------------------------------------------------------------
# Realms: one entry per dimension.  "frame" lists vanilla blocks that can build
# the portal, "portal" is the colour of the animated portal sheet.
# ----------------------------------------------------------------------------
REALMS = [
    dict(id="aether", name="The Aether", frame=["glowstone"], portal=("#7fd4ff", "#ffffff"),
         base="multiverse:cloudstone"),
    dict(id="honey", name="The Honey Hive", frame=["honey_block"], portal=("#ffb81c", "#fff1a8"),
         base="multiverse:honey_stone"),
    dict(id="magma", name="The Magma Depths", frame=["magma_block"], portal=("#ff4a12", "#ffd36b"),
         base="multiverse:magma_stone"),
    dict(id="mushroom", name="The Mycelium Wilds", frame=["brown_mushroom_block", "red_mushroom_block", "mushroom_stem"],
         default_frame="red_mushroom_block",
         portal=("#b04bff", "#ffb3f2"), base="multiverse:mycelium_stone"),
    dict(id="warden", name="The Sculk Abyss", frame=["sculk"], portal=("#06404a", "#2fe0e8"),
         base="multiverse:sculkstone"),
    dict(id="frozen", name="The Frozen Reach", frame=["packed_ice"], portal=("#9fe8ff", "#ffffff"),
         base="multiverse:froststone"),
    dict(id="crystal", name="The Prism Caverns", frame=["amethyst_block"], portal=("#c27bff", "#7affd8"),
         base="multiverse:prism_stone"),
    dict(id="slime", name="The Gel Marsh", frame=["slime_block"], portal=("#5cff4a", "#d6ffb0"),
         base="multiverse:jelly_stone"),
]

# ----------------------------------------------------------------------------
# Ore realms: a portal frame made of an ore block leads to a dimension that is one huge deposit of
# that ore. id, name, frame blocks, vanilla ore, colour, portal colours, sky, fog, mobs
# ----------------------------------------------------------------------------
ORE_REALMS = [
    ("coal", "The Coal Seams", ["coal_block"], "coal_ore", "#3a3a3a", ("#2a2a2a", "#8a8a8a"), "#a0a0a8", "#7a7a80",
     {"monster": [("magma_hound", 40, 2, 3), ("crystal_beetle", 20, 1, 2)]}),
    ("iron", "The Iron Ridge", ["iron_block"], "iron_ore", "#d8af93", ("#c9a58a", "#f0e0d0"), "#d8c8bc", "#c0a898",
     {"monster": [("frost_yeti", 25, 1, 2), ("crystal_beetle", 30, 2, 3)]}),
    ("copper", "The Copper Basin", ["copper_block", "exposed_copper", "weathered_copper", "oxidized_copper"], "copper_ore", "#c4693f",
     ("#c4693f", "#4fd1a0"), "#e8b898", "#d09070",
     {"monster": [("jelly_hopper", 35, 2, 3), ("crystal_beetle", 20, 1, 2)], "creature": [("sky_moa", 8, 1, 2)]}),
    ("gold", "The Golden Wastes", ["gold_block"], "gold_ore", "#fcee4b", ("#f5c518", "#fff2a0"), "#fff0a0", "#f0d060",
     {"monster": [("ember_wraith", 25, 1, 2), ("magma_hound", 25, 2, 3)]}),
    ("redstone", "The Redstone Circuit", ["redstone_block"], "redstone_ore", "#e02020", ("#c01010", "#ff6060"), "#e89090", "#c04040",
     {"monster": [("sculk_stalker", 40, 1, 2), ("ember_wraith", 20, 1, 2)]}),
    ("lapis", "The Lapis Grotto", ["lapis_block"], "lapis_ore", "#2a56c6", ("#1c3fa0", "#6a9aff"), "#8aa8f0", "#5070c0",
     {"monster": [("crystal_beetle", 30, 2, 3)], "ambient": [("prism_moth", 10, 3, 5)], "creature": [("sky_moa", 8, 1, 2)]}),
    ("diamond", "The Diamond Vault", ["diamond_block"], "diamond_ore", "#4aedd9", ("#2fd6c4", "#d0fff8"), "#a0f0f0", "#70d8d0",
     {"monster": [("frost_yeti", 25, 1, 2), ("crystal_beetle", 30, 2, 3)], "ambient": [("prism_moth", 10, 3, 5)],
      "creature": [("frost_hare", 12, 2, 3)]}),
    ("emerald", "The Emerald Highlands", ["emerald_block"], "emerald_ore", "#17dd62", ("#10b850", "#a0ffc0"), "#a0f0b8", "#60c080",
     {"monster": [("jelly_hopper", 30, 2, 3), ("sporeling", 30, 2, 3)], "creature": [("glow_stag", 12, 2, 4)]}),
]


def _tint(gray, color, amount=0.16):
    g, c = rgb(gray), rgb(color)
    return tuple(int(g[i] + (c[i] - g[i]) * amount) for i in range(3))


for _o in ORE_REALMS:
    REALMS.append(dict(id=_o[0], name=_o[1], frame=_o[2], portal=_o[5], base=f"multiverse:{_o[0]}_stone", ore_realm=True))

# ----------------------------------------------------------------------------
# Blocks.  kind decides texture + model + class on the Java side.
#   stone   cube, speckled
#   bricks  cube, brick pattern (+ stairs and slab)
#   ore     cube, ore blobs on host stone
#   soil    cube, dirt like
#   grass   top/side/bottom cube
#   log     axis pillar
#   planks  cube
#   leaves  cutout cube
#   gem     cube, glossy
#   glow    cube, emits light
#   cluster crystal cluster (cross model, facing)
# ----------------------------------------------------------------------------
BLOCKS = [
    # --- Aether
    dict(id="sky_dirt", kind="soil", name="Sky Dirt", pal=ramp("#7a5a3c", "#8b6a47", "#9c7a55", "#6a4c31")),
    dict(id="sky_grass_block", kind="grass", name="Sky Grass Block", soil="sky_dirt",
         pal=ramp("#5fd68a", "#74e69c", "#8df0b0", "#46b872")),
    dict(id="cloudstone", kind="stone", name="Cloudstone", pal=ramp("#dfe6ee", "#cfd8e3", "#eef2f7", "#bcc7d6")),
    dict(id="cloudstone_bricks", kind="bricks", name="Cloudstone Bricks", pal=ramp("#d6dee9", "#c4cedc", "#e6ecf4", "#b2bece"),
         mortar=rgb("#9aa8bb")),
    dict(id="azure_log", kind="log", name="Azure Log", pal=ramp("#4f6fa8", "#5b7dba", "#6a8fcf", "#3f5a8c"),
         ring=ramp("#8fb0e6", "#7aa0da")),
    dict(id="azure_planks", kind="planks", name="Azure Planks", pal=ramp("#7ea0d8", "#8cb0e6", "#9bbcee", "#6d8fc6")),
    dict(id="azure_leaves", kind="leaves", name="Azure Leaves", pal=ramp("#3fc8c0", "#52d8cf", "#6ee6dd", "#2fa9a2")),
    dict(id="golden_leaves", kind="leaves", name="Golden Leaves", pal=ramp("#f2c230", "#ffd54a", "#ffe273", "#d9a81f")),
    dict(id="zenith_ore", kind="ore", name="Zenith Ore", host="cloudstone", ore=ramp("#35e0ff", "#9af3ff", "#1aa6c9"),
         drop="zenith_gem"),
    dict(id="zenith_block", kind="gem", name="Block of Zenith", pal=ramp("#35e0ff", "#6aeaff", "#9af3ff", "#1aa6c9")),

    # --- Honey
    dict(id="honey_stone", kind="stone", name="Honey Stone", pal=ramp("#c98a1d", "#d99a2b", "#e8ac3f", "#b17713")),
    dict(id="honey_stone_bricks", kind="bricks", name="Honey Stone Bricks", pal=ramp("#c48419", "#d29326", "#e0a43a", "#ae7311"),
         mortar=rgb("#7a4f0a")),
    dict(id="honeycomb_bricks", kind="comb", name="Honeycomb Bricks", pal=ramp("#f0a81c", "#ffbf2e", "#ffd25a", "#c9810d"),
         mortar=rgb("#8a5200")),
    dict(id="amber_ore", kind="ore", name="Amber Ore", host="honey_stone", ore=ramp("#ff9a1a", "#ffd04a", "#c8620a"),
         drop="amber"),
    dict(id="amber_block", kind="gem", name="Block of Amber", pal=ramp("#ff9a1a", "#ffb43a", "#ffd04a", "#d97a0c")),
    dict(id="nectar_grass_block", kind="grass", name="Nectar Grass Block", soil="hive_soil",
         pal=ramp("#d6b53a", "#e6c850", "#f2da6e", "#b8982a")),
    dict(id="hive_soil", kind="soil", name="Hive Soil", pal=ramp("#8f5a1c", "#a06a28", "#b27a36", "#7a4a12")),

    dict(id="hive_log", kind="log", name="Hive Log", pal=ramp("#b07a22", "#c28a2e", "#d49c3c", "#8f5f14"),
         ring=ramp("#f0c060", "#e0b050"), stripe=ramp("#6a4308")),
    dict(id="hive_planks", kind="planks", name="Hive Planks", pal=ramp("#e0b04a", "#ecc05e", "#f6d070", "#c0902e")),
    dict(id="nectar_leaves", kind="leaves", name="Nectar Leaves", pal=ramp("#e8c030", "#f6d44c", "#ffe670", "#c8a020")),

    # --- Magma
    dict(id="magma_stone", kind="stone", name="Magma Stone", pal=ramp("#4a2a26", "#5a332e", "#6b3d36", "#3a1f1c"),
         vein=ramp("#ff6a1a", "#ffb02e")),
    dict(id="volcanic_rock", kind="stone", name="Volcanic Rock", pal=ramp("#2a2a30", "#34343b", "#40404a", "#1f1f24")),
    dict(id="volcanic_bricks", kind="bricks", name="Volcanic Bricks", pal=ramp("#2e2e35", "#3a3a42", "#46464f", "#222228"),
         mortar=rgb("#121216")),
    dict(id="cinder_ore", kind="ore", name="Cinder Ore", host="volcanic_rock", ore=ramp("#ff5a14", "#ffb23a", "#b83208"),
         drop="cinder_shard"),
    dict(id="cinder_soil", kind="soil", name="Cinder Soil", pal=ramp("#3b2b28", "#483431", "#57403c", "#2d201e")),
    dict(id="cinder_block", kind="gem", name="Block of Cinder", pal=ramp("#ff5a14", "#ff7a28", "#ffb23a", "#c93a08")),

    # --- Mushroom
    dict(id="mycelium_stone", kind="stone", name="Mycelium Stone", pal=ramp("#6d5a78", "#7b6788", "#8a7599", "#5b4966")),
    dict(id="mycelium_stone_bricks", kind="bricks", name="Mycelium Stone Bricks", pal=ramp("#675470", "#745f7f", "#836c90", "#564560"),
         mortar=rgb("#3a2d42")),
    dict(id="spore_soil", kind="grass", name="Spore Soil", soil="mycelium_stone",
         pal=ramp("#9a6fd0", "#ab82e0", "#bd96ec", "#8559b8")),
    dict(id="fungal_log", kind="log", name="Fungal Log", pal=ramp("#d9cfc0", "#e6ddd0", "#f1eadf", "#c4b9a8"),
         ring=ramp("#b09c80", "#9d8a6e"), stripe=ramp("#7a6a55")),
    dict(id="fungal_planks", kind="planks", name="Fungal Planks", pal=ramp("#c9a883", "#d6b794", "#e2c6a5", "#b8966f")),
    dict(id="glowcap_block", kind="glow", name="Glowcap Block", pal=ramp("#46e6c0", "#6af2d2", "#a0fae6", "#28b896"), light=13),
    dict(id="spore_crystals", kind="cluster", name="Spore Crystals", pal=ramp("#d46bff", "#e996ff", "#fbd0ff", "#a73ad6"),
         drop="spore_shard", light=6),
    dict(id="spore_ore", kind="ore", name="Spore Ore", host="mycelium_stone", ore=ramp("#e063ff", "#f7b0ff", "#a02ccc"),
         drop="spore_shard"),

    # --- Warden
    dict(id="sculkstone", kind="stone", name="Sculkstone", pal=ramp("#0f2a33", "#143642", "#1b4452", "#0a1d24"),
         vein=ramp("#1fd6e0", "#7af2f7")),
    dict(id="ancient_sculk_bricks", kind="bricks", name="Ancient Sculk Bricks", pal=ramp("#12313b", "#183c49", "#204b5a", "#0c2229"),
         mortar=rgb("#061418"), vein=ramp("#1fd6e0")),
    dict(id="echo_crystals", kind="cluster", name="Echo Crystals", pal=ramp("#2fe0e8", "#7af2f7", "#d2fdff", "#128f9a"),
         drop="echo_fragment", light=7),
    dict(id="echo_ore", kind="ore", name="Echo Ore", host="sculkstone", ore=ramp("#2fe0e8", "#bff9fc", "#128f9a"),
         drop="echo_fragment"),
    dict(id="abyssal_soil", kind="soil", name="Abyssal Soil", pal=ramp("#0c1c22", "#11262e", "#173038", "#08141a")),

    # --- Frozen
    dict(id="froststone", kind="stone", name="Froststone", pal=ramp("#a9c7dd", "#b9d3e6", "#cbe0f0", "#97b6ce")),
    dict(id="glacier_bricks", kind="bricks", name="Glacier Bricks", pal=ramp("#9fd0ee", "#b2dcf5", "#c6e8fa", "#8bbfe0"),
         mortar=rgb("#6c9bbd")),
    dict(id="frozen_crystals", kind="cluster", name="Frozen Crystals", pal=ramp("#8fe3ff", "#c2f1ff", "#f2fcff", "#4fb6dd"),
         drop="frost_shard", light=4),
    dict(id="frost_ore", kind="ore", name="Frost Ore", host="froststone", ore=ramp("#58d8ff", "#c9f4ff", "#2a96c4"),
         drop="frost_shard"),
    dict(id="frozen_soil", kind="grass", name="Frozen Soil", soil="froststone",
         pal=ramp("#f4fbff", "#e3f3fb", "#d2e8f4", "#c0dcec")),

    dict(id="frost_log", kind="log", name="Frost Log", pal=ramp("#8fb4c8", "#a2c4d6", "#b6d4e4", "#7aa0b6"),
         ring=ramp("#d8f0fa", "#c4e4f2"), stripe=ramp("#e8f8ff")),
    dict(id="frost_planks", kind="planks", name="Frost Planks", pal=ramp("#b9d8ea", "#cae6f4", "#daf1fb", "#9cc2d8")),
    dict(id="frost_leaves", kind="leaves", name="Frost Leaves", pal=ramp("#cfeaf8", "#e2f4fc", "#f4fcff", "#a9d2e8")),

    # --- Crystal
    dict(id="prism_stone", kind="stone", name="Prism Stone", pal=ramp("#7a5aa8", "#8a68ba", "#9b78cc", "#684a94")),
    dict(id="prism_bricks", kind="bricks", name="Prism Bricks", pal=ramp("#7352a0", "#825fb2", "#936ec4", "#614388"),
         mortar=rgb("#47306a")),
    dict(id="prism_crystals", kind="cluster", name="Prism Crystals", pal=ramp("#ff7ad8", "#ffa8e8", "#ffe0f6", "#c445a4"),
         drop="prism_shard", light=8),
    dict(id="prism_ore", kind="ore", name="Prism Ore", host="prism_stone", ore=ramp("#7affd8", "#d0fff0", "#2fb892"),
         drop="prism_shard"),

    # --- Slime
    dict(id="jelly_stone", kind="stone", name="Jelly Stone", pal=ramp("#3f9a3a", "#4aab44", "#5bbd54", "#348530")),
    dict(id="jelly_bricks", kind="bricks", name="Jelly Bricks", pal=ramp("#3b9136", "#46a240", "#55b44e", "#307c2c"),
         mortar=rgb("#1f5a1c")),
    dict(id="gel_soil", kind="grass", name="Gel Soil", soil="jelly_stone",
         pal=ramp("#8dff6a", "#a4ff86", "#bcffa4", "#72dc52")),
    dict(id="gloop_ore", kind="ore", name="Gloop Ore", host="jelly_stone", ore=ramp("#b8ff3a", "#e8ffa0", "#7cc20a"),
         drop="gloop_ball"),
]

# ----------------------------------------------------------------------------
# Decorative extras per realm: polished stone, pillar, lamp (glow) and glass.
#   polished  cube + stairs + slab, built from a host stone
#   pillar    axis block (log style model)
#   lamp      framed light source
#   glass     translucent
# ----------------------------------------------------------------------------
def _extras():
    rows = [
        ("aether", "cloudstone", "Cloudstone", "sunstone", "Sunstone", ramp("#ffe9a0", "#fff4c8", "#ffffff", "#e0b84a"), 15),
        ("honey", "honey_stone", "Honey Stone", "honey_lamp", "Honey Lamp", ramp("#ffc83a", "#ffdc6a", "#fff0a8", "#c9810d"), 15),
        ("magma", "magma_stone", "Magma Stone", "magma_lamp", "Magma Lamp", ramp("#ff7a1a", "#ffa03a", "#ffd070", "#a83a08"), 14),
        ("mushroom", "mycelium_stone", "Mycelium Stone", "spore_lantern", "Spore Lantern", ramp("#e07aff", "#f0a8ff", "#ffd8ff", "#9a3cc8"), 13),
        ("warden", "sculkstone", "Sculkstone", "echo_lamp", "Echo Lamp", ramp("#2fe0e8", "#7af2f7", "#d2fdff", "#128f9a"), 12),
        ("frozen", "froststone", "Froststone", "frost_lamp", "Frost Lamp", ramp("#9fe8ff", "#c8f4ff", "#f0fcff", "#4fb6dd"), 14),
        ("crystal", "prism_stone", "Prism Stone", "prism_lamp", "Prism Lamp", ramp("#ff9ae8", "#ffbcf0", "#ffe6fa", "#c445a4"), 15),
        ("slime", "jelly_stone", "Jelly Stone", "jelly_lamp", "Jelly Lamp", ramp("#9cff6a", "#bcff90", "#e0ffc4", "#4fc22c"), 14),
    ]
    out = []
    for realm, host, host_name, lamp_id, lamp_name, pal, light in rows:
        out.append(dict(id=f"polished_{host}", kind="polished", name=f"Polished {host_name}", host=host, realm=realm))
        out.append(dict(id=f"{host}_pillar", kind="pillar", name=f"{host_name} Pillar", host=host, realm=realm))
        out.append(dict(id=lamp_id, kind="lamp", name=lamp_name, pal=pal, light=light, realm=realm))
    out.append(dict(id="prism_glass", kind="glass", name="Prism Glass", pal=ramp("#d8a8ff", "#ecd0ff", "#ffffff", "#9a5ad0"), realm="crystal"))
    out.append(dict(id="frost_glass", kind="glass", name="Frost Glass", pal=ramp("#b8e8ff", "#d8f4ff", "#ffffff", "#78c0e8"), realm="frozen"))
    out.append(dict(id="jelly_glass", kind="glass", name="Jelly Glass", pal=ramp("#a8ff88", "#c8ffb0", "#f0ffe8", "#5ccc3c"), realm="slime"))
    out.append(dict(id="amber_glass", kind="glass", name="Amber Glass", pal=ramp("#ffc040", "#ffd878", "#fff4cc", "#c88414"), realm="honey"))
    return out


BLOCKS += _extras()


def _ore_blocks():
    out = []
    for oid, name, _frame, _ore, color, _portal, _sky, _fog, _mobs in ORE_REALMS:
        stone = [_tint(g, color) for g in ("#7d7d7d", "#8c8c8c", "#9d9d9d", "#666666")]
        out.append(dict(id=f"{oid}_stone", kind="stone", name=f"{oid.capitalize()} Stone", pal=stone, vein=ramp(color, "#ffffff"),
                        realm=oid, slab=True))
        out.append(dict(id=f"{oid}_stone_bricks", kind="bricks", name=f"{oid.capitalize()} Stone Bricks",
                        pal=[_tint(g, color, 0.2) for g in ("#767676", "#858585", "#959595", "#606060")],
                        mortar=_tint("#3a3a3a", color, 0.25), realm=oid))
    return out


BLOCKS += _ore_blocks()

# ----------------------------------------------------------------------------
# Plain items.  shape picks the 16x16 silhouette in tools/textures.py
# ----------------------------------------------------------------------------
ITEMS = [
    dict(id="zenith_gem", name="Zenith Gem", shape="gem", pal=ramp("#1aa6c9", "#35e0ff", "#9af3ff")),
    dict(id="amber", name="Amber", shape="gem", pal=ramp("#c8620a", "#ff9a1a", "#ffd04a")),
    dict(id="cinder_shard", name="Cinder Shard", shape="shard", pal=ramp("#b83208", "#ff5a14", "#ffb23a")),
    dict(id="spore_shard", name="Spore Shard", shape="shard", pal=ramp("#a02ccc", "#e063ff", "#f7b0ff")),
    dict(id="echo_fragment", name="Echo Fragment", shape="shard", pal=ramp("#128f9a", "#2fe0e8", "#bff9fc")),
    dict(id="frost_shard", name="Frost Shard", shape="shard", pal=ramp("#2a96c4", "#58d8ff", "#c9f4ff")),
    dict(id="prism_shard", name="Prism Shard", shape="shard", pal=ramp("#2fb892", "#7affd8", "#ffa8e8")),
    dict(id="gloop_ball", name="Gloop Ball", shape="ball", pal=ramp("#7cc20a", "#b8ff3a", "#e8ffa0")),
    dict(id="moa_feather", name="Moa Feather", shape="feather", pal=ramp("#c9a227", "#f2d04a", "#fff0a0")),
    dict(id="honey_tart", name="Honey Tart", shape="tart", pal=ramp("#8a5200", "#ffbf2e", "#ffe38a")),
    dict(id="yeti_fur", name="Yeti Fur", shape="tuft", pal=ramp("#cfe6f2", "#f4fbff", "#9fc4d8")),
    dict(id="hound_fang", name="Hound Fang", shape="fang", pal=ramp("#7a2a10", "#ff7a2a", "#ffe0a0")),
]

# ----------------------------------------------------------------------------
# Mobs.  Model geometry lives in tools/models/<id>.json (shared by Java and the
# texture painter).  eggs are the two spawn egg colours.
# ----------------------------------------------------------------------------
MOBS = [
    dict(id="sky_moa", name="Sky Moa", eggs=("#f2d04a", "#4f6fa8")),
    dict(id="zephyr", name="Zephyr", eggs=("#f2f6ff", "#7fd4ff")),
    dict(id="honey_golem", name="Honey Golem", eggs=("#ffbf2e", "#8a5200")),
    dict(id="magma_hound", name="Magma Hound", eggs=("#3a1f1c", "#ff6a1a")),
    dict(id="sporeling", name="Sporeling", eggs=("#d46bff", "#f1eadf")),
    dict(id="sculk_stalker", name="Sculk Stalker", eggs=("#0f2a33", "#2fe0e8")),
    dict(id="frost_yeti", name="Frost Yeti", eggs=("#f4fbff", "#58d8ff")),
    dict(id="crystal_beetle", name="Crystal Beetle", eggs=("#ff7ad8", "#684a94")),
    dict(id="jelly_hopper", name="Jelly Hopper", eggs=("#8dff6a", "#348530")),
    dict(id="nectar_wasp", name="Nectar Wasp", eggs=("#ffcf2e", "#2a1a05")),
    dict(id="glow_stag", name="Glow Stag", eggs=("#8a6a98", "#46e6c0")),
    dict(id="ember_wraith", name="Ember Wraith", eggs=("#2a2a30", "#ff7a1a")),
    dict(id="prism_moth", name="Prism Moth", eggs=("#ffa8e8", "#7affd8")),
    dict(id="frost_hare", name="Frost Hare", eggs=("#eaf6ff", "#58d8ff")),
]

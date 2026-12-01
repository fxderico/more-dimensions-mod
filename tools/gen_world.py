"""Generates dimension types, dimensions, noise settings, biomes and features."""
import copy
import json
import zipfile
import glob
from pathlib import Path

import spec

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "src/main/resources/data/multiverse"
MC = ROOT / "src/main/resources/data/minecraft"
NS = "multiverse"


def wjson(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n")


def vanilla_data(rel):
    jar = glob.glob(str(ROOT / ".gradle/loom-cache/minecraftMaven/net/minecraft/minecraft-common-*/*/minecraft-common-*v2.jar"))[0]
    with zipfile.ZipFile(jar) as z:
        return json.loads(z.read("data/minecraft/" + rel).decode())


def st(name, **props):
    ns = name if ":" in name else f"{NS}:{name}"
    d = {"Name": ns}
    if props:
        d["Properties"] = {k: str(v).lower() if isinstance(v, bool) else str(v) for k, v in props.items()}
    return d


def vst(name, **props):
    return st("minecraft:" + name, **props)


def leaves(name):
    return st(name, distance=7, persistent=False, waterlogged=False)


def log(name):
    return st(name, axis="y")


def cluster(name):
    return st(name, facing="up", waterlogged=False)


# ---------------------------------------------------------------------------
# dimension types
# ---------------------------------------------------------------------------
def overworld_type(**over):
    d = vanilla_data("dimension_type/overworld.json")
    attrs = d["attributes"]
    attrs.pop("minecraft:gameplay/nether_portal_spawns_piglin", None)
    for k, v in over.pop("attributes", {}).items():
        if v is None:
            attrs.pop(k, None)
        else:
            attrs[k] = v
    d.update(over)
    return d


TYPES = {}
TYPES["aether"] = overworld_type(
    min_y=0, height=256, logical_height=256, ambient_light=0.1,
    attributes={"minecraft:visual/sky_color": "#8fd2ff", "minecraft:visual/fog_color": "#dff3ff",
                "minecraft:visual/cloud_color": "#ffffffff", "minecraft:visual/cloud_height": 176.0})
TYPES["honey"] = overworld_type(
    ambient_light=0.05,
    attributes={"minecraft:visual/sky_color": "#ffd37a", "minecraft:visual/fog_color": "#f7bf55",
                "minecraft:visual/cloud_color": "#ccfff0c0", "minecraft:visual/cloud_height": 200.0})
TYPES["mushroom"] = overworld_type(
    ambient_light=0.05,
    attributes={"minecraft:visual/sky_color": "#c9a2ff", "minecraft:visual/fog_color": "#a07ad8",
                "minecraft:visual/cloud_color": "#ccf0d8ff"})
TYPES["frozen"] = overworld_type(
    ambient_light=0.05,
    attributes={"minecraft:visual/sky_color": "#bfe4ff", "minecraft:visual/fog_color": "#e8f6ff",
                "minecraft:visual/cloud_color": "#ccffffff"})
TYPES["slime"] = overworld_type(
    ambient_light=0.05,
    attributes={"minecraft:visual/sky_color": "#a8ff8a", "minecraft:visual/fog_color": "#7ee05c",
                "minecraft:visual/cloud_color": "#ccd8ffc8"})
_caves = vanilla_data("dimension_type/overworld_caves.json")
_caves["attributes"].pop("minecraft:gameplay/nether_portal_spawns_piglin", None)
_caves["attributes"].update({"minecraft:visual/sky_color": "#6a3cc8", "minecraft:visual/fog_color": "#4a2890"})
_caves["ambient_light"] = 0.08
TYPES["crystal"] = _caves
_warden = overworld_type(
    has_skylight=False, has_fixed_time=True, ambient_light=0.04, skybox="none",
    attributes={"minecraft:visual/sky_color": "#000608", "minecraft:visual/fog_color": "#020c10",
                "minecraft:visual/cloud_color": None, "minecraft:visual/cloud_height": None},
    timelines="#minecraft:in_nether")
_warden["monster_spawn_light_level"] = 15
_warden["monster_spawn_block_light_limit"] = 15
_warden["attributes"]["minecraft:gameplay/bed_rule"] = {"can_set_spawn": "always", "can_sleep": "always"}
TYPES["warden"] = _warden
_magma = vanilla_data("dimension_type/the_nether.json")
_magma["coordinate_scale"] = 1.0
_magma["attributes"]["minecraft:gameplay/respawn_anchor_works"] = True
_magma["attributes"]["minecraft:visual/fog_end_distance"] = 128.0
_magma["attributes"]["minecraft:visual/sky_light_color"] = "#ff7a40"
TYPES["magma"] = _magma


# ---------------------------------------------------------------------------
# noise settings
# ---------------------------------------------------------------------------
def bedrock_floor():
    return {"type": "minecraft:condition", "if_true": {
        "type": "minecraft:vertical_gradient", "random_name": "minecraft:bedrock_floor",
        "true_at_and_below": {"above_bottom": 0}, "false_at_and_above": {"above_bottom": 5}},
        "then_run": {"type": "minecraft:block", "result_state": vst("bedrock")}}


def bedrock_roof():
    return {"type": "minecraft:condition", "if_true": {"type": "minecraft:not", "invert": {
        "type": "minecraft:vertical_gradient", "random_name": "minecraft:bedrock_roof",
        "true_at_and_below": {"below_top": 5}, "false_at_and_above": {"below_top": 0}}},
        "then_run": {"type": "minecraft:block", "result_state": vst("bedrock")}}


def floor_rule(top, under, underwater=None, depth_water=True):
    """Top block, then a couple of blocks of filler underneath."""
    top_block = {"type": "minecraft:block", "result_state": top}
    if depth_water:
        top_rule = {"type": "minecraft:sequence", "sequence": [
            {"type": "minecraft:condition", "if_true": {
                "type": "minecraft:water", "offset": -1, "surface_depth_multiplier": 0, "add_stone_depth": False},
             "then_run": top_block},
            {"type": "minecraft:block", "result_state": underwater or under}]}
    else:
        top_rule = top_block
    return {"type": "minecraft:sequence", "sequence": [
        {"type": "minecraft:condition", "if_true": {
            "type": "minecraft:stone_depth", "offset": 0, "surface_type": "floor",
            "add_surface_depth": False, "secondary_depth_range": 0}, "then_run": top_rule},
        {"type": "minecraft:condition", "if_true": {
            "type": "minecraft:stone_depth", "offset": 0, "surface_type": "floor",
            "add_surface_depth": True, "secondary_depth_range": 0},
         "then_run": {"type": "minecraft:block", "result_state": under}}]}


def by_biome(biomes, rule):
    return {"type": "minecraft:condition", "if_true": {
        "type": "minecraft:biome", "biome_is": [f"{NS}:{b}" for b in biomes]}, "then_run": rule}


def surface_rule(biome_rules, default, floor=True, roof=False):
    seq = []
    if floor:
        seq.append(bedrock_floor())
    if roof:
        seq.append(bedrock_roof())
    inner = [by_biome(bs, r) for bs, r in biome_rules] + ([default] if default else [])
    seq.append({"type": "minecraft:condition", "if_true": {"type": "minecraft:above_preliminary_surface"},
                "then_run": {"type": "minecraft:sequence", "sequence": inner}})
    return {"type": "minecraft:sequence", "sequence": seq}


def noise_settings(base, default_block, surface, **over):
    d = vanilla_data(f"worldgen/noise_settings/{base}.json")
    d["default_block"] = default_block
    d["surface_rule"] = surface
    d.update(over)
    return d


# ---------------------------------------------------------------------------
# features
# ---------------------------------------------------------------------------
FEATURES = {}  # id -> (configured, placement)


def add_feature(fid, configured, placement=None):
    FEATURES[fid] = (configured, placement)


def inb(host):
    return {"predicate_type": "minecraft:block_match", "block": host if ":" in host else f"{NS}:{host}"}


def ore(fid, state, host, size, count, lo, hi, trapezoid=False, discard=0.0, rarity=None):
    add_feature(fid, {"type": "minecraft:ore", "config": {
        "size": size, "discard_chance_on_air_exposure": discard,
        "targets": [{"target": inb(host), "state": state}]}},
        ([{"type": "minecraft:rarity_filter", "chance": rarity}] if rarity else []) +
        [{"type": "minecraft:count", "count": count}, {"type": "minecraft:in_square"},
         {"type": "minecraft:height_range", "height": {
             "type": "minecraft:trapezoid" if trapezoid else "minecraft:uniform",
             "min_inclusive": lo, "max_inclusive": hi}}, {"type": "minecraft:biome"}])


def A(y):
    return {"absolute": y}


def AB(y):
    return {"above_bottom": y}


def BT(y):
    return {"below_top": y}


def tree(fid, trunk, foliage, dirt, trunk_placer, foliage_placer, size, count, decorators=None, heightmap="OCEAN_FLOOR",
         sapling_check=None, extra_filters=None):
    cfg = {"type": "minecraft:tree", "config": {
        "decorators": decorators or [], "dirt_provider": {"type": "minecraft:simple_state_provider", "state": dirt},
        "foliage_placer": foliage_placer, "foliage_provider": {"type": "minecraft:simple_state_provider", "state": foliage},
        "force_dirt": False, "ignore_vines": True, "minimum_size": size, "trunk_placer": trunk_placer,
        "trunk_provider": {"type": "minecraft:simple_state_provider", "state": trunk}}}
    place = [{"type": "minecraft:count", "count": count}, {"type": "minecraft:in_square"},
             {"type": "minecraft:surface_water_depth_filter", "max_water_depth": 0},
             {"type": "minecraft:heightmap", "heightmap": heightmap}]
    if sapling_check:
        place.append({"type": "minecraft:block_predicate_filter", "predicate": {
            "type": "minecraft:matching_blocks", "offset": [0, -1, 0], "blocks": sapling_check}})
    place.append({"type": "minecraft:biome"})
    add_feature(fid, cfg, place)


TWO_LAYERS = {"type": "minecraft:two_layers_feature_size", "limit": 1, "lower_size": 0, "upper_size": 1}
FANCY_SIZE = {"type": "minecraft:two_layers_feature_size", "limit": 0, "lower_size": 0, "min_clipped_height": 4, "upper_size": 0}
SPRUCE_SIZE = {"type": "minecraft:two_layers_feature_size", "limit": 2, "lower_size": 0, "upper_size": 2}


def tree_dense(fid, count):
    """A second placed feature for the same tree with a higher count, for forest biomes."""
    cfg, placement = FEATURES[fid]
    dense = copy.deepcopy(placement)
    dense[0] = {"type": "minecraft:count", "count": count}
    add_feature(fid + "_dense", cfg, dense)


def patch(fid, states, tries, count, rarity=None, heightmap="WORLD_SURFACE_WG", on=None, xz=7, y=3):
    to_place = ({"type": "minecraft:simple_state_provider", "state": states[0][0]} if len(states) == 1 else
                {"type": "minecraft:weighted_state_provider", "entries": [{"data": s, "weight": w} for s, w in states]})
    preds = [{"type": "minecraft:matching_blocks", "blocks": "minecraft:air"}]
    if on:
        preds.append({"type": "minecraft:matching_blocks", "offset": [0, -1, 0], "blocks": on})
    pred = preds[0] if len(preds) == 1 else {"type": "minecraft:all_of", "predicates": preds}
    add_feature(fid, {"type": "minecraft:random_patch", "config": {
        "tries": tries, "xz_spread": xz, "y_spread": y,
        "feature": {"feature": {"type": "minecraft:simple_block", "config": {"to_place": to_place}},
                    "placement": [{"type": "minecraft:block_predicate_filter", "predicate": pred}]}}},
        ([{"type": "minecraft:rarity_filter", "chance": rarity}] if rarity else []) +
        [{"type": "minecraft:count", "count": count}, {"type": "minecraft:in_square"},
         {"type": "minecraft:heightmap", "heightmap": heightmap}, {"type": "minecraft:biome"}])


def cave_patch(fid, state, floor_blocks, count, lo, hi, tries=24, steps=24, direction="down"):
    """Crystal clusters growing on solid floors inside caves (facing up) or ceilings (facing down)."""
    state = dict(state)
    if direction == "up":
        state["Properties"] = dict(state["Properties"], facing="down")
    add_feature(fid, {"type": "minecraft:random_patch", "config": {
        "tries": tries, "xz_spread": 4, "y_spread": 2,
        "feature": {"feature": {"type": "minecraft:simple_block", "config": {
            "to_place": {"type": "minecraft:simple_state_provider", "state": state}}},
            "placement": [{"type": "minecraft:block_predicate_filter", "predicate": {
                "type": "minecraft:all_of", "predicates": [
                    {"type": "minecraft:matching_blocks", "blocks": ["minecraft:air", "minecraft:cave_air"]},
                    {"type": "minecraft:matching_blocks", "offset": [0, 1 if direction == "up" else -1, 0],
                     "blocks": floor_blocks}]}}]}}},
        [{"type": "minecraft:count", "count": count}, {"type": "minecraft:in_square"},
         {"type": "minecraft:height_range", "height": {"type": "minecraft:uniform", "min_inclusive": lo, "max_inclusive": hi}},
         {"type": "minecraft:environment_scan", "direction_of_search": direction, "max_steps": steps,
          "target_condition": {"type": "minecraft:solid"},
          "allowed_search_condition": {"type": "minecraft:matching_blocks", "blocks": ["minecraft:air", "minecraft:cave_air"]}},
         {"type": "minecraft:random_offset", "xz_spread": 0, "y_spread": 1}, {"type": "minecraft:biome"}])


def blob(fid, state, host, size, count, lo, hi, rarity=None):
    ore(fid, state, host, size, count, lo, hi, rarity=rarity)


def lake(fid, fluid, barrier, rarity):
    add_feature(fid, {"type": "minecraft:lake", "config": {
        "fluid": {"type": "minecraft:simple_state_provider", "state": fluid},
        "barrier": {"type": "minecraft:simple_state_provider", "state": barrier}}},
        [{"type": "minecraft:rarity_filter", "chance": rarity}, {"type": "minecraft:in_square"},
         {"type": "minecraft:heightmap", "heightmap": "WORLD_SURFACE_WG"}, {"type": "minecraft:biome"}])


def spring(fid, state, valid, count, lo, hi):
    add_feature(fid, {"type": "minecraft:spring_feature", "config": {
        "hole_count": 1, "requires_block_below": True, "rock_count": 4, "state": state, "valid_blocks": valid}},
        [{"type": "minecraft:count", "count": count}, {"type": "minecraft:in_square"},
         {"type": "minecraft:height_range", "height": {"type": "minecraft:uniform", "min_inclusive": lo, "max_inclusive": hi}},
         {"type": "minecraft:biome"}])


def disk(fid, state, targets, radius=(2, 4), rarity=None):
    add_feature(fid, {"type": "minecraft:disk", "config": {
        "half_height": 1, "radius": {"type": "minecraft:uniform", "min_inclusive": radius[0], "max_inclusive": radius[1]},
        "state_provider": {"fallback": {"type": "minecraft:simple_state_provider", "state": state}, "rules": []},
        "target": {"type": "minecraft:matching_blocks", "blocks": targets}}},
        ([{"type": "minecraft:rarity_filter", "chance": rarity}] if rarity else []) +
        [{"type": "minecraft:in_square"}, {"type": "minecraft:heightmap", "heightmap": "OCEAN_FLOOR_WG"},
         {"type": "minecraft:biome"}])


# ---------------------------------------------------------------------------
# biomes
# ---------------------------------------------------------------------------
STEPS = ["raw_generation", "lakes", "local_modifications", "underground_structures", "surface_structures", "strongholds",
         "underground_ores", "underground_decoration", "fluid_springs", "vegetal_decoration", "top_layer_modification"]
STEP = {n: i for i, n in enumerate(STEPS)}
OVERWORLD_CARVERS = ["minecraft:cave", "minecraft:cave_extra_underground", "minecraft:canyon"]
BIOMES = {}
FEATURE_ORDER = [[] for _ in range(11)]


def biome(bid, temp, down, sky=None, fog=None, water="#3f76e4", water_fog=None, foliage=None, grass=None,
          features=None, spawners=None, carvers=None, precip=True, particles=None, music=None, temp_mod=None,
          spawn_prob=None, extra_attrs=None, ambient=None):
    attrs = {}
    if sky:
        attrs["minecraft:visual/sky_color"] = sky
    if fog:
        attrs["minecraft:visual/fog_color"] = fog
    if water_fog:
        attrs["minecraft:visual/water_fog_color"] = water_fog
    if particles:
        attrs["minecraft:visual/ambient_particles"] = particles
    if music:
        attrs["minecraft:audio/background_music"] = {"default": {"min_delay": 12000, "max_delay": 24000, "sound": music}}
    if ambient:
        attrs["minecraft:audio/ambient_sounds"] = ambient
    if extra_attrs:
        attrs.update(extra_attrs)
    effects = {"water_color": water}
    if foliage:
        effects["foliage_color"] = foliage
    if grass:
        effects["grass_color"] = grass
    steps = [[] for _ in STEPS]
    for step, fid in (features or []):
        if fid not in steps[STEP[step]]:
            steps[STEP[step]].append(fid)
    # Vanilla needs every biome of a dimension to agree on feature order inside a step, so sort by one global order.
    for i, names in enumerate(steps):
        for fid in names:
            if fid not in FEATURE_ORDER[i]:
                FEATURE_ORDER[i].append(fid)
        names.sort(key=FEATURE_ORDER[i].index)
    sp = {k: [] for k in ("monster", "creature", "ambient", "axolotls", "underground_water_creature", "water_creature",
                          "water_ambient", "misc")}
    for cat, entries in (spawners or {}).items():
        sp[cat] = [{"type": t, "weight": w, "minCount": lo, "maxCount": hi} for t, w, lo, hi in entries]
    d = {"attributes": attrs, "carvers": carvers if carvers is not None else OVERWORLD_CARVERS, "downfall": down,
         "effects": effects, "features": steps, "has_precipitation": precip, "spawn_costs": {}, "spawners": sp,
         "temperature": temp}
    if temp_mod:
        d["temperature_modifier"] = temp_mod
    if spawn_prob is None and sp["creature"]:
        spawn_prob = 0.35  # creatures only appear while a chunk generates, so give them a fair chance
    if spawn_prob is not None:
        d["creature_spawn_probability"] = spawn_prob
    BIOMES[bid] = d


def mob(name):
    return f"{NS}:{name}"


def realm_ambient_particles(kind, prob):
    return [{"particle": {"type": kind}, "probability": prob}]


# ---------------------------------------------------------------------------
# realm definitions
# ---------------------------------------------------------------------------
def define_features():
    # ---------------- Aether
    ore("ore_zenith", st("zenith_ore"), "cloudstone", 7, 22, A(8), A(240), trapezoid=True)
    ore("ore_sky_dirt", st("sky_dirt"), "cloudstone", 33, 8, A(8), A(240))
    ore("ore_sunstone", st("sunstone"), "cloudstone", 5, 3, A(8), A(240), rarity=2)
    tree("azure_tree", log("azure_log"), leaves("azure_leaves"), st("sky_dirt"),
         {"type": "minecraft:straight_trunk_placer", "base_height": 5, "height_rand_a": 2, "height_rand_b": 1},
         {"type": "minecraft:blob_foliage_placer", "height": 3, "offset": 0, "radius": 2}, TWO_LAYERS,
         {"type": "minecraft:weighted_list", "distribution": [{"data": 1, "weight": 3}, {"data": 3, "weight": 1}]},
         sapling_check=[f"{NS}:sky_grass_block"])
    tree("golden_tree", log("azure_log"), leaves("golden_leaves"), st("sky_dirt"),
         {"type": "minecraft:fancy_trunk_placer", "base_height": 4, "height_rand_a": 8, "height_rand_b": 0},
         {"type": "minecraft:fancy_foliage_placer", "height": 4, "offset": 4, "radius": 2}, FANCY_SIZE,
         {"type": "minecraft:weighted_list", "distribution": [{"data": 0, "weight": 3}, {"data": 2, "weight": 1}]},
         sapling_check=[f"{NS}:sky_grass_block"])
    patch("sky_flowers", [(vst("blue_orchid"), 3), (vst("cornflower"), 3), (vst("azure_bluet"), 2), (vst("oxeye_daisy"), 2)],
          24, 2, rarity=2, on=[f"{NS}:sky_grass_block"])
    patch("sky_grass", [(vst("short_grass"), 1)], 32, 4, on=[f"{NS}:sky_grass_block"])

    # ---------------- Honey
    ore("ore_amber", st("amber_ore"), "honey_stone", 9, 22, A(-60), A(150), trapezoid=True)
    ore("ore_honeycomb", vst("honeycomb_block"), "honey_stone", 33, 6, A(-60), A(120))
    ore("ore_amber_block", st("amber_block"), "honey_stone", 4, 1, A(-60), A(40), rarity=8)
    ore("ore_hive_soil", st("hive_soil"), "honey_stone", 33, 8, A(-30), A(130))
    tree("hive_tree", log("hive_log"), leaves("nectar_leaves"), st("hive_soil"),
         {"type": "minecraft:straight_trunk_placer", "base_height": 6, "height_rand_a": 3, "height_rand_b": 0},
         {"type": "minecraft:blob_foliage_placer", "height": 3, "offset": 0, "radius": 3}, TWO_LAYERS,
         {"type": "minecraft:weighted_list", "distribution": [{"data": 0, "weight": 1}, {"data": 4, "weight": 3}]},
         decorators=[{"type": "minecraft:beehive", "probability": 0.08}],
         sapling_check=[f"{NS}:nectar_grass_block"])
    tree_dense("hive_tree", 7)
    patch("honey_flowers", [(vst("dandelion"), 4), (vst("allium"), 2), (vst("oxeye_daisy"), 2), (vst("sunflower", half="lower"), 2)],
          28, 2, rarity=1, on=[f"{NS}:nectar_grass_block"])
    patch("honey_grass", [(vst("short_grass"), 1)], 32, 3, on=[f"{NS}:nectar_grass_block"])
    lake("honey_pool", vst("honey_block"), vst("honeycomb_block"), 40)

    # ---------------- Magma
    ore("ore_cinder", st("cinder_ore"), "volcanic_rock", 8, 22, A(4), A(120), trapezoid=True)
    ore("ore_cinder_magma", st("cinder_ore"), "magma_stone", 8, 14, A(4), A(120))
    ore("ore_cinder_block", st("cinder_block"), "magma_stone", 4, 1, A(4), A(60), rarity=8)
    blob("volcanic_blobs", st("volcanic_rock"), "magma_stone", 33, 12, A(4), A(120))
    blob("magma_pockets", vst("magma_block"), "magma_stone", 20, 8, A(4), A(110))
    blob("cinder_soil_blobs", st("cinder_soil"), "magma_stone", 40, 6, A(10), A(100))
    spring("magma_spring", vst("lava", falling=True), [f"{NS}:magma_stone", f"{NS}:volcanic_rock"], 40, A(6), A(118))
    patch("ember_fire", [(vst("fire", age=0, up=False, north=False, south=False, east=False, west=False), 1)], 10, 8,
          heightmap="MOTION_BLOCKING", on=[f"{NS}:cinder_soil", f"{NS}:magma_stone", "minecraft:magma_block"])
    add_feature("lava_pool_underground", {"type": "minecraft:lake", "config": {
        "fluid": {"type": "minecraft:simple_state_provider", "state": vst("lava", level=0)},
        "barrier": {"type": "minecraft:simple_state_provider", "state": st("volcanic_rock")}}},
        [{"type": "minecraft:rarity_filter", "chance": 9}, {"type": "minecraft:in_square"},
         {"type": "minecraft:height_range", "height": {"type": "minecraft:uniform", "min_inclusive": A(0), "max_inclusive": BT(8)}},
         {"type": "minecraft:biome"}])

    # ---------------- Mushroom
    ore("ore_spore", st("spore_ore"), "mycelium_stone", 9, 20, A(-60), A(150), trapezoid=True)
    ore("ore_glowcap", st("glowcap_block"), "mycelium_stone", 12, 6, A(-50), A(100))
    blob("spore_blobs", st("mycelium_stone_bricks"), "mycelium_stone", 14, 2, A(-40), A(60), rarity=3)
    tree("fungal_tree", log("fungal_log"), st("glowcap_block"), st("mycelium_stone"),
         {"type": "minecraft:straight_trunk_placer", "base_height": 5, "height_rand_a": 3, "height_rand_b": 1},
         {"type": "minecraft:blob_foliage_placer", "height": 2, "offset": 0, "radius": 2}, TWO_LAYERS,
         {"type": "minecraft:weighted_list", "distribution": [{"data": 0, "weight": 1}, {"data": 3, "weight": 3}]},
         sapling_check=[f"{NS}:spore_soil"])
    add_feature("huge_mushrooms", {"type": "minecraft:random_boolean_selector", "config": {
        "feature_false": {"feature": "minecraft:huge_brown_mushroom", "placement": []},
        "feature_true": {"feature": "minecraft:huge_red_mushroom", "placement": []}}},
        [{"type": "minecraft:count", "count": {"type": "minecraft:weighted_list", "distribution": [
            {"data": 2, "weight": 3}, {"data": 4, "weight": 1}]}},
         {"type": "minecraft:in_square"}, {"type": "minecraft:heightmap", "heightmap": "MOTION_BLOCKING"},
         {"type": "minecraft:biome"}])
    tree_dense("fungal_tree", 5)
    patch("spore_shrooms", [(vst("brown_mushroom"), 1), (vst("red_mushroom"), 1)], 40, 3, on=[f"{NS}:spore_soil"])
    patch("spore_crystal_patch", [(cluster("spore_crystals"), 1)], 12, 1, rarity=2, on=[f"{NS}:spore_soil"], xz=4, y=2)

    # ---------------- Warden
    ore("ore_echo", st("echo_ore"), "sculkstone", 8, 18, A(-60), A(120), trapezoid=True)
    ore("ore_abyssal", st("abyssal_soil"), "sculkstone", 33, 8, A(-60), A(120))
    blob("abyssal_bricks", st("ancient_sculk_bricks"), "sculkstone", 14, 2, A(-60), A(40), rarity=3)
    ore("ore_sculk", vst("sculk"), "sculkstone", 24, 6, A(-60), A(100))
    cave_patch("echo_crystal_floor", cluster("echo_crystals"), [f"{NS}:sculkstone", "minecraft:sculk"], 16, A(-56), A(90))
    cave_patch("echo_crystal_ceiling", cluster("echo_crystals"), [f"{NS}:sculkstone", "minecraft:sculk"], 12, A(-56), A(90),
               direction="up")
    # ---------------- Frozen
    ore("ore_frost", st("frost_ore"), "froststone", 9, 22, A(-60), A(200), trapezoid=True)
    ore("ore_packed_ice", vst("packed_ice"), "froststone", 33, 8, A(-30), A(200))
    ore("ore_blue_ice", vst("blue_ice"), "froststone", 20, 4, A(-30), A(150))
    tree("frost_tree", log("frost_log"), leaves("frost_leaves"), st("frozen_soil"),
         {"type": "minecraft:straight_trunk_placer", "base_height": 6, "height_rand_a": 3, "height_rand_b": 1},
         {"type": "minecraft:spruce_foliage_placer", "offset": {"type": "minecraft:uniform", "min_inclusive": 0, "max_inclusive": 2},
          "radius": {"type": "minecraft:uniform", "min_inclusive": 2, "max_inclusive": 3},
          "trunk_height": {"type": "minecraft:uniform", "min_inclusive": 1, "max_inclusive": 2}}, SPRUCE_SIZE,
         {"type": "minecraft:weighted_list", "distribution": [{"data": 1, "weight": 2}, {"data": 5, "weight": 1}]},
         sapling_check=[f"{NS}:frozen_soil"])
    tree_dense("frost_tree", 6)
    patch("frozen_crystal_patch", [(cluster("frozen_crystals"), 1)], 14, 1, rarity=3, on=[f"{NS}:frozen_soil"], xz=4, y=2)
    cave_patch("frozen_crystal_floor", cluster("frozen_crystals"), [f"{NS}:froststone"], 10, A(-56), A(80))

    # ---------------- Crystal
    ore("ore_prism", st("prism_ore"), "prism_stone", 9, 30, A(-60), A(126), trapezoid=True)
    blob("prism_bricks_blobs", st("prism_bricks"), "prism_stone", 16, 3, A(-60), A(120), rarity=2)
    blob("prism_glass_pockets", st("prism_glass"), "prism_stone", 10, 3, A(-60), A(120), rarity=2)
    cave_patch("prism_floor", cluster("prism_crystals"), [f"{NS}:prism_stone"], 40, A(-60), A(120), tries=32)
    cave_patch("prism_ceiling", cluster("prism_crystals"), [f"{NS}:prism_stone"], 40, A(-60), A(120), tries=32, direction="up")

    # ---------------- Slime
    ore("ore_gloop", st("gloop_ore"), "jelly_stone", 8, 24, A(-60), A(150), trapezoid=True)
    ore("ore_slime_block", vst("slime_block"), "jelly_stone", 25, 6, A(-50), A(100))
    ore("ore_gel_soil", st("gel_soil"), "jelly_stone", 33, 6, A(-30), A(100))
    disk("gel_disk", st("gel_soil"), [f"{NS}:jelly_stone", f"{NS}:gel_soil"], (2, 5))
    patch("marsh_flowers", [(vst("blue_orchid"), 1)], 20, 1, rarity=2, on=[f"{NS}:gel_soil"])
    patch("marsh_grass", [(vst("short_grass"), 3), (vst("tall_grass", half="lower"), 1)], 30, 4, on=[f"{NS}:gel_soil"])
    add_feature("marsh_lilies", {"type": "minecraft:random_patch", "config": {
        "tries": 10, "xz_spread": 7, "y_spread": 3, "feature": {"feature": {"type": "minecraft:simple_block", "config": {
            "to_place": {"type": "minecraft:simple_state_provider", "state": vst("lily_pad")}}},
            "placement": [{"type": "minecraft:block_predicate_filter", "predicate": {
                "type": "minecraft:matching_blocks", "blocks": "minecraft:air"}}]}}},
        [{"type": "minecraft:count", "count": 3}, {"type": "minecraft:in_square"},
         {"type": "minecraft:heightmap", "heightmap": "WORLD_SURFACE_WG"}, {"type": "minecraft:biome"}])


def feature_ref(fid):
    return fid if ":" in fid else f"{NS}:{fid}"


def surf(*fids):
    return [("vegetal_decoration", feature_ref(f)) for f in fids]


def ores(*fids):
    return [("underground_ores", feature_ref(f)) for f in fids]


def define_biomes():
    SKY_MUSIC = "minecraft:music.overworld.meadow"

    # ------------------------- Aether
    biome("sky_meadow", 0.6, 0.4, sky="#8fd2ff", fog="#dff3ff", water="#5fc8ff", foliage="#6fe8a0", grass="#6fe8a0",
          music=SKY_MUSIC, features=ores("ore_zenith", "ore_sky_dirt", "ore_sunstone") + surf("azure_tree", "sky_flowers", "sky_grass"),
          spawners={"creature": [(mob("sky_moa"), 14, 2, 4)], "monster": [(mob("zephyr"), 20, 1, 2)]},
          precip=False, carvers=[], spawn_prob=0.45, particles=realm_ambient_particles("minecraft:end_rod", 0.0008))
    biome("golden_grove", 0.9, 0.4, sky="#a8dcff", fog="#fff3d0", water="#5fc8ff", foliage="#ffd54a", grass="#7ff0a8",
          music=SKY_MUSIC, features=ores("ore_zenith", "ore_sky_dirt", "ore_sunstone") + surf("golden_tree", "azure_tree", "sky_flowers", "sky_grass"),
          spawners={"creature": [(mob("sky_moa"), 14, 2, 4)], "monster": [(mob("zephyr"), 16, 1, 2)]},
          precip=False, carvers=[], spawn_prob=0.45, particles=realm_ambient_particles("minecraft:end_rod", 0.0012))
    biome("cloud_highlands", 0.2, 0.4, sky="#7ec0ff", fog="#f4fbff", water="#5fc8ff", foliage="#6fe8a0", grass="#8af0b0",
          music=SKY_MUSIC, features=ores("ore_zenith", "ore_sky_dirt", "ore_sunstone") + surf("azure_tree", "sky_grass"),
          spawners={"creature": [(mob("sky_moa"), 10, 1, 3)], "monster": [(mob("zephyr"), 28, 1, 3)]},
          precip=False, carvers=[], spawn_prob=0.45)

    # ------------------------- Honey
    honey_spawn = {"creature": [(mob("honey_golem"), 10, 1, 2), ("minecraft:bee", 4, 2, 3), (mob("nectar_wasp"), 8, 1, 3)]}
    hm = "minecraft:music.overworld.flower_forest"
    biome("nectar_meadows", 0.7, 0.6, sky="#ffd37a", fog="#f7bf55", water="#f0b030", water_fog="#6b4a08", foliage="#e8c030",
          grass="#d8b830", music=hm,
          features=[("lakes", "multiverse:honey_pool")] + ores("ore_amber", "ore_honeycomb", "ore_amber_block", "ore_hive_soil") +
          surf("honey_flowers", "honey_grass", "hive_tree"), spawners=honey_spawn, spawn_prob=0.4)
    biome("hive_forest", 0.8, 0.8, sky="#ffcb6b", fog="#eeb040", water="#f0b030", water_fog="#6b4a08", foliage="#f0c840",
          grass="#d0b030", music=hm,
          features=ores("ore_amber", "ore_honeycomb", "ore_amber_block", "ore_hive_soil") + surf("hive_tree_dense", "honey_flowers", "honey_grass"),
          spawners=honey_spawn, spawn_prob=0.4)
    biome("honeycomb_hills", 0.9, 0.3, sky="#ffdc8a", fog="#f8c860", water="#f0b030", water_fog="#6b4a08", foliage="#e0b828",
          grass="#d0a828", music=hm,
          features=[("lakes", "multiverse:honey_pool")] + ores("ore_amber", "ore_honeycomb", "ore_amber_block", "ore_hive_soil") + surf("honey_grass"),
          spawners=honey_spawn)

    # ------------------------- Magma
    magma_spawn = {"monster": [(mob("magma_hound"), 60, 2, 4), ("minecraft:magma_cube", 24, 2, 4),
                               ("minecraft:blaze", 8, 1, 2), (mob("ember_wraith"), 14, 1, 2)],
                   "creature": [("minecraft:strider", 40, 1, 2)]}
    mm = "minecraft:music.nether.basalt_deltas"
    for bid, fog, parts, extra in (
            ("ashen_wastes", "#3a1008", realm_ambient_particles("minecraft:ash", 0.006), []),
            ("ember_caldera", "#4a1204", realm_ambient_particles("minecraft:ash", 0.01),
             surf("ember_fire")),
            ("scorched_deltas", "#2a1c1c", realm_ambient_particles("minecraft:white_ash", 0.04), [])):
        biome(bid, 2.0, 0.0, fog=fog, particles=parts, music=mm, precip=False, carvers="minecraft:nether_cave",
              features=[("lakes", "multiverse:lava_pool_underground")] + ores("ore_cinder", "ore_cinder_magma", "ore_cinder_block") +
              [("underground_decoration", "multiverse:volcanic_blobs"), ("underground_decoration", "multiverse:magma_pockets"),
               ("underground_decoration", "multiverse:cinder_soil_blobs"), ("fluid_springs", "multiverse:magma_spring")] + extra,
              spawners=magma_spawn)

    # ------------------------- Mushroom
    mush_spawn = {"monster": [(mob("sporeling"), 50, 2, 4)],
                  "creature": [("minecraft:mooshroom", 10, 3, 6), (mob("glow_stag"), 14, 2, 4)]}
    mus = "minecraft:music.overworld.lush_caves"
    biome("spore_fields", 0.9, 1.0, sky="#c9a2ff", fog="#a07ad8", water="#b06aff", water_fog="#2a0a50", foliage="#c07aff",
          grass="#b06aff", music=mus, features=ores("ore_spore", "ore_glowcap") + surf("huge_mushrooms", "spore_shrooms", "spore_crystal_patch"),
          spawners=mush_spawn, particles=realm_ambient_particles("minecraft:spore_blossom_air", 0.003))
    biome("fungal_forest", 0.8, 1.0, sky="#b890f0", fog="#9068c8", water="#b06aff", water_fog="#2a0a50", foliage="#a0e0d0",
          grass="#a870f0", music=mus, features=ores("ore_spore", "ore_glowcap") + surf("fungal_tree_dense", "huge_mushrooms", "spore_shrooms"),
          spawners=mush_spawn, particles=realm_ambient_particles("minecraft:spore_blossom_air", 0.004))
    biome("glowcap_grove", 0.7, 1.0, sky="#a888e8", fog="#8860c0", water="#b06aff", water_fog="#2a0a50", foliage="#80ffd8",
          grass="#9060e0", music=mus, features=ores("ore_spore", "ore_glowcap") + surf("fungal_tree", "spore_crystal_patch", "spore_shrooms"),
          spawners=mush_spawn, particles=realm_ambient_particles("minecraft:glow", 0.002))

    # ------------------------- Warden
    ward_spawn = {"monster": [(mob("sculk_stalker"), 60, 1, 3), ("minecraft:warden", 2, 1, 1)]}
    wm = "minecraft:music.overworld.deep_dark"
    sculk_feats = ores("ore_echo", "ore_abyssal", "ore_sculk") + [
        ("underground_decoration", "minecraft:sculk_vein"), ("underground_decoration", "minecraft:sculk_patch_deep_dark"),
        ("underground_decoration", "multiverse:echo_crystal_floor"), ("underground_decoration", "multiverse:echo_crystal_ceiling")]
    biome("sculk_depths", 0.8, 0.4, sky="#000608", fog="#020c10", water="#0a3a44", water_fog="#010a0c", music=wm,
          features=sculk_feats, spawners=ward_spawn, particles=realm_ambient_particles("minecraft:sculk_soul", 0.002))
    biome("echo_caverns", 0.6, 0.4, sky="#000608", fog="#04181c", water="#0a3a44", water_fog="#010a0c", music=wm,
          features=sculk_feats + [("underground_decoration", "multiverse:abyssal_bricks")], spawners=ward_spawn,
          particles=realm_ambient_particles("minecraft:sculk_soul", 0.003))
    biome("warden_barrens", 0.4, 0.4, sky="#000608", fog="#020a0e", water="#0a3a44", water_fog="#010a0c", music=wm,
          features=sculk_feats, spawners=ward_spawn)

    # ------------------------- Frozen
    frozen_spawn = {"monster": [(mob("frost_yeti"), 40, 1, 2), ("minecraft:stray", 30, 2, 4)],
                    "creature": [("minecraft:polar_bear", 4, 1, 2), ("minecraft:rabbit", 8, 2, 3), (mob("frost_hare"), 14, 2, 4)]}
    fm = "minecraft:music.overworld.frozen_peaks"
    frozen_common = ores("ore_frost", "ore_packed_ice", "ore_blue_ice") + [("top_layer_modification", "minecraft:freeze_top_layer")]
    biome("glacier_plains", -0.4, 0.5, sky="#bfe4ff", fog="#e8f6ff", water="#5ab8ff", water_fog="#0a3a5a", foliage="#d0f0ff",
          grass="#e0f6ff", music=fm, features=frozen_common[:-1] + surf("frost_tree", "frozen_crystal_patch") + frozen_common[-1:],
          spawners=frozen_spawn, particles=realm_ambient_particles("minecraft:snowflake", 0.001))
    biome("frost_forest", -0.2, 0.6, sky="#b0d8f8", fog="#d8eefc", water="#5ab8ff", water_fog="#0a3a5a", foliage="#c8ecff",
          grass="#d8f2ff", music=fm, features=frozen_common[:-1] + surf("frost_tree_dense", "frozen_crystal_patch") + frozen_common[-1:],
          spawners=frozen_spawn, particles=realm_ambient_particles("minecraft:snowflake", 0.002))
    biome("crystal_peaks", -0.8, 0.3, sky="#a8d0f0", fog="#d0e8f8", water="#5ab8ff", water_fog="#0a3a5a", music=fm,
          features=frozen_common[:-1] + [("underground_decoration", "multiverse:frozen_crystal_floor")] +
          surf("frozen_crystal_patch") + frozen_common[-1:], spawners=frozen_spawn, particles=realm_ambient_particles("minecraft:snowflake", 0.003))

    # ------------------------- Crystal
    cry_spawn = {"monster": [(mob("crystal_beetle"), 50, 2, 4)],
                 "ambient": [(mob("prism_moth"), 10, 3, 6)],
                 "underground_water_creature": [("minecraft:glow_squid", 10, 4, 6)]}
    cm = "minecraft:music.overworld.lush_caves"
    cry_feats = ores("ore_prism") + [("underground_decoration", "multiverse:prism_floor"),
                                     ("underground_decoration", "multiverse:prism_ceiling"),
                                     ("underground_decoration", "multiverse:prism_bricks_blobs"),
                                     ("underground_decoration", "multiverse:prism_glass_pockets"),
                                     ("underground_decoration", "minecraft:glow_lichen")]
    biome("prism_caverns", 0.5, 0.5, sky="#6a3cc8", fog="#4a2890", water="#c27bff", water_fog="#2a0a60", music=cm,
          features=cry_feats, spawners=cry_spawn, particles=realm_ambient_particles("minecraft:end_rod", 0.0006))
    biome("amethyst_garden", 0.3, 0.5, sky="#7a4bd6", fog="#5a30a0", water="#d09bff", water_fog="#2a0a60", music=cm,
          features=cry_feats[:1] + [("underground_decoration", "minecraft:amethyst_geode")] + cry_feats[1:], spawners=cry_spawn)
    biome("glimmer_depths", 0.7, 0.5, sky="#5a2cb0", fog="#3a1c78", water="#7affd8", water_fog="#0a3a30", music=cm,
          features=cry_feats, spawners=cry_spawn, particles=realm_ambient_particles("minecraft:glow", 0.001))

    # ------------------------- Slime
    slime_spawn = {"monster": [(mob("jelly_hopper"), 50, 2, 4), ("minecraft:slime", 20, 2, 4)],
                   "creature": [("minecraft:frog", 14, 2, 4)]}
    sm = "minecraft:music.overworld.swamp"
    slime_common = ores("ore_gloop", "ore_slime_block", "ore_gel_soil") + [("underground_decoration", "multiverse:gel_disk")]
    biome("gel_marsh", 0.8, 0.9, sky="#a8ff8a", fog="#7ee05c", water="#58ff62", water_fog="#0a4a10", foliage="#7cf050", grass="#7cff50",
          music=sm, features=slime_common + surf("marsh_lilies", "marsh_grass", "marsh_flowers"), spawners=slime_spawn,
          particles=realm_ambient_particles("minecraft:happy_villager", 0.0008))
    biome("jelly_hills", 0.7, 0.9, sky="#98f87a", fog="#6ed44c", water="#58ff62", water_fog="#0a4a10", foliage="#6ce040", grass="#6cf040",
          music=sm, features=slime_common + surf("marsh_grass", "marsh_flowers"), spawners=slime_spawn)
    biome("bouncy_bog", 0.9, 0.9, sky="#b4ff98", fog="#8af068", water="#58ff62", water_fog="#0a4a10", foliage="#8cf860", grass="#8cff60",
          music=sm, features=slime_common + surf("marsh_lilies", "marsh_grass"), spawners=slime_spawn)


# ---------------------------------------------------------------------------
# dimensions
# ---------------------------------------------------------------------------
ORE_NOISE = {}


def define_ore_realms():
    """One dimension per ore: rolling stone country packed with that ore and pockets of its block."""
    for oid, _name, frames, ore_block, color, _portal, sky, fog, mobs_ in spec.ORE_REALMS:
        TYPES[oid] = overworld_type(ambient_light=0.05, attributes={
            "minecraft:visual/sky_color": sky, "minecraft:visual/fog_color": fog, "minecraft:visual/cloud_color": "#ccffffff"})
        stone = f"{oid}_stone"
        ore(f"ore_{oid}_veins", vst(ore_block), stone, 17, 36, A(-60), A(200), trapezoid=True)
        ore(f"ore_{oid}_pockets", vst(frames[0]), stone, 5, 2, A(-60), A(120), rarity=4)
        blob(f"{oid}_bricks_blobs", st(f"{oid}_stone_bricks"), stone, 14, 2, A(-60), A(120), rarity=3)
        entries = {cat: [(mob(m), w, lo, hi) for m, w, lo, hi in lst] for cat, lst in mobs_.items()}
        biome(f"{oid}_lands", 0.6, 0.4, sky=sky, fog=fog, water="#3f76e4", foliage=sky, grass=sky,
              music="minecraft:music.overworld.stony_peaks",
              features=ores(f"ore_{oid}_veins", f"ore_{oid}_pockets") + [("underground_decoration", feature_ref(f"{oid}_bricks_blobs"))],
              spawners=entries, spawn_prob=0.35)
        rule = surface_rule([([f"{oid}_lands"], floor_rule(st(stone), st(stone), depth_water=False))], None)
        ns = noise_settings("overworld", st(stone), rule, aquifers_enabled=False, ore_veins_enabled=False, sea_level=-64)
        ORE_NOISE[oid] = (ns, multi_noise([mn(f"{oid}_lands", rng(-1, 1), rng(-1, 1))]))


def rng(lo, hi):
    return [lo, hi]


def mn(bid, temperature, humidity, offset=0.0):
    return {"biome": f"{NS}:{bid}", "parameters": {
        "temperature": temperature, "humidity": humidity, "continentalness": rng(-1.2, 1.2), "erosion": rng(-1.2, 1.2),
        "depth": rng(-1.2, 1.2), "weirdness": rng(-1.2, 1.2), "offset": offset}}


def multi_noise(entries):
    return {"type": "minecraft:multi_noise", "biomes": entries}


def build_dimensions():
    out = {}
    # ----- aether
    aether_rule = surface_rule(
        [(["cloud_highlands"], floor_rule(st("cloudstone"), st("cloudstone"), depth_water=False)),
         (["sky_meadow", "golden_grove"], floor_rule(st("sky_grass_block"), st("sky_dirt"), depth_water=False))], None,
        floor=False)
    ns = noise_settings("floating_islands", st("cloudstone"), aether_rule)
    ns["default_fluid"] = vst("water", level=0)
    out["aether"] = (ns, multi_noise([
        mn("cloud_highlands", rng(-1, -0.25), rng(-1, 1)), mn("sky_meadow", rng(-0.25, 0.25), rng(-1, 1)),
        mn("golden_grove", rng(0.25, 1), rng(-1, 1))]))
    # ----- honey
    honey_rule = surface_rule(
        [(["honeycomb_hills"], floor_rule(vst("honeycomb_block"), st("honey_stone"), depth_water=False)),
         (["nectar_meadows", "hive_forest"], floor_rule(st("nectar_grass_block"), st("hive_soil"), depth_water=False))], None)
    ns = noise_settings("overworld", st("honey_stone"), honey_rule, aquifers_enabled=False, ore_veins_enabled=False, sea_level=-64)
    out["honey"] = (ns, multi_noise([
        mn("nectar_meadows", rng(-1, -0.2), rng(-1, 1)), mn("hive_forest", rng(-0.2, 0.35), rng(-1, 1)),
        mn("honeycomb_hills", rng(0.35, 1), rng(-1, 1))]))
    # ----- magma
    mag_rule = surface_rule(
        [(["ashen_wastes"], floor_rule(st("cinder_soil"), st("magma_stone"), depth_water=False)),
         (["ember_caldera"], floor_rule(st("magma_stone"), st("magma_stone"), depth_water=False)),
         (["scorched_deltas"], floor_rule(st("volcanic_rock"), st("volcanic_rock"), depth_water=False))], None, roof=True)
    ns = noise_settings("nether", st("magma_stone"), mag_rule, default_fluid=vst("lava", level=0))
    out["magma"] = (ns, multi_noise([
        mn("ashen_wastes", 0.0, 0.0), mn("ember_caldera", 0.4, 0.0), mn("scorched_deltas", -0.5, 0.0, 0.175)]))
    # ----- mushroom
    mush_rule = surface_rule([(["fungal_forest", "spore_fields", "glowcap_grove"],
                               floor_rule(st("spore_soil"), st("mycelium_stone"), depth_water=False))], None)
    ns = noise_settings("overworld", st("mycelium_stone"), mush_rule, aquifers_enabled=False, ore_veins_enabled=False, sea_level=-64)
    out["mushroom"] = (ns, multi_noise([
        mn("spore_fields", rng(-1, -0.2), rng(-1, 1)), mn("fungal_forest", rng(-0.2, 0.4), rng(-1, 1)),
        mn("glowcap_grove", rng(0.4, 1), rng(-1, 1))]))
    # ----- warden
    ward_rule = surface_rule(
        [(["warden_barrens"], floor_rule(st("abyssal_soil"), st("sculkstone"), depth_water=False)),
         (["sculk_depths", "echo_caverns"], floor_rule(vst("sculk"), st("abyssal_soil"), depth_water=False))], None)
    ns = noise_settings("overworld", st("sculkstone"), ward_rule, aquifers_enabled=True, ore_veins_enabled=False)
    out["warden"] = (ns, multi_noise([
        mn("warden_barrens", rng(-1, -0.3), rng(-1, 1)), mn("sculk_depths", rng(-0.3, 0.4), rng(-1, 1)),
        mn("echo_caverns", rng(0.4, 1), rng(-1, 1))]))
    # ----- frozen
    froz_rule = surface_rule(
        [(["crystal_peaks"], floor_rule(vst("packed_ice"), st("froststone"), depth_water=False)),
         (["glacier_plains", "frost_forest"], floor_rule(st("frozen_soil"), st("froststone"), depth_water=False))], None)
    ns = noise_settings("amplified", st("froststone"), froz_rule, aquifers_enabled=False, ore_veins_enabled=False, sea_level=-64)
    out["frozen"] = (ns, multi_noise([
        mn("crystal_peaks", rng(-1, -0.55), rng(-1, 1)), mn("glacier_plains", rng(-0.55, 0.1), rng(-1, 1)),
        mn("frost_forest", rng(0.1, 1), rng(-1, 1))]))
    # ----- crystal
    cry_rule = {"type": "minecraft:sequence", "sequence": [bedrock_floor(), bedrock_roof()]}
    ns = noise_settings("caves", st("prism_stone"), cry_rule)
    out["crystal"] = (ns, multi_noise([
        mn("prism_caverns", rng(-1, -0.2), rng(-1, 1)), mn("amethyst_garden", rng(-0.2, 0.4), rng(-1, 1)),
        mn("glimmer_depths", rng(0.4, 1), rng(-1, 1))]))
    # ----- slime
    slime_rule = surface_rule([(["gel_marsh", "jelly_hills", "bouncy_bog"],
                                floor_rule(st("gel_soil"), st("jelly_stone"), underwater=st("jelly_stone")))], None)
    ns = noise_settings("overworld", st("jelly_stone"), slime_rule, aquifers_enabled=True, ore_veins_enabled=False)
    out["slime"] = (ns, multi_noise([
        mn("gel_marsh", rng(-1, -0.2), rng(-1, 1)), mn("jelly_hills", rng(-0.2, 0.4), rng(-1, 1)),
        mn("bouncy_bog", rng(0.4, 1), rng(-1, 1))]))
    out.update(ORE_NOISE)
    return out


def run():
    define_features()
    define_biomes()
    define_ore_realms()
    for realm, t in TYPES.items():
        wjson(DATA / f"dimension_type/{realm}.json", t)
    for realm, (ns, source) in build_dimensions().items():
        wjson(DATA / f"worldgen/noise_settings/{realm}.json", ns)
        wjson(DATA / f"dimension/{realm}.json", {
            "type": f"{NS}:{realm}", "generator": {"type": "minecraft:noise", "settings": f"{NS}:{realm}", "biome_source": source}})
    for bid, b in BIOMES.items():
        wjson(DATA / f"worldgen/biome/{bid}.json", b)
    for fid, (cfg, placement) in FEATURES.items():
        if cfg is None:
            continue
        wjson(DATA / f"worldgen/configured_feature/{fid}.json", cfg)
        wjson(DATA / f"worldgen/placed_feature/{fid}.json", {"feature": f"{NS}:{fid}", "placement": placement})
    # tags that let vanilla systems work in our biomes
    all_biomes = [f"{NS}:{b}" for b in BIOMES]
    warden_biomes = [f"{NS}:{b}" for b in ("sculk_depths", "echo_caverns", "warden_barrens")]
    slime_biomes = [f"{NS}:{b}" for b in ("gel_marsh", "jelly_hills", "bouncy_bog")]
    wjson(MC / "tags/worldgen/biome/has_structure/ancient_city.json", {"replace": False, "values": warden_biomes})
    wjson(MC / "tags/worldgen/biome/allows_surface_slime_spawns.json", {"replace": False, "values": slime_biomes})
    wjson(DATA / "tags/worldgen/biome/realm_biomes.json", {"values": all_biomes})
    carver_blocks = [f"{NS}:{b['id']}" for b in spec.BLOCKS if b["kind"] in ("stone", "soil", "grass", "ore")]
    wjson(MC / "tags/block/nether_carver_replaceables.json", {"replace": False, "values": carver_blocks})
    wjson(MC / "tags/block/sculk_replaceable.json", {"replace": False, "values": carver_blocks})
    wjson(MC / "tags/block/sculk_replaceable_world_gen.json", {"replace": False, "values": carver_blocks})
    wjson(MC / "tags/block/animals_spawnable_on.json", {"replace": False, "values": [
        f"{NS}:sky_grass_block", f"{NS}:nectar_grass_block", f"{NS}:spore_soil", f"{NS}:frozen_soil", f"{NS}:gel_soil",
        f"{NS}:cinder_soil", f"{NS}:cloudstone", f"{NS}:honey_stone", f"{NS}:mycelium_stone", f"{NS}:froststone"]})

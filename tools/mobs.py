"""Mob model specs, UV packer and texture painter.

Each spec becomes assets/multiverse/entity_models/<id>.json (read by the Java
model loader) plus textures/entity/<id>.png.  Coordinates follow vanilla model
space: y grows downwards and y=24 is the ground.  A part's pivot is absolute,
the Java loader converts it to a parent relative transform.
"""
import json
import numpy as np

from pixel import blank, put, noise_field, shade, mix, seed_of, to_image


def hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def P(name, pivot, box, base, alt=None, dark=None, style="plain", parent=None, rot=(0, 0, 0), anim=None,
      decor=None, mirror=False):
    return dict(name=name, parent=parent, pivot=list(pivot), box=list(box), rot=list(rot), anim=anim or [],
                paint=dict(base=base, alt=alt or base, dark=dark or base, style=style, decor=decor or {}),
                mirror=mirror)


def swing(phase, amp=1.0, axis="x"):
    return dict(type="swing", phase=phase, amp=amp, axis=axis)


LOOK = dict(type="look")


def flap(amp=0.9, speed=0.5, sign=1.0, base=0.0):
    return dict(type="flap", amp=amp, speed=speed, sign=sign, base=base)


def sway(amp=0.2, speed=0.12, phase=0.0, axis="x"):
    return dict(type="sway", amp=amp, speed=speed, phase=phase, axis=axis)


def bob(amp=1.0, speed=0.1):
    return dict(type="bob", amp=amp, speed=speed)


SPECS = {}

# ------------------------------------------------------------------ Sky Moa
SPECS["sky_moa"] = dict(width=64, parts=[
    P("body", (0, 10, 1), (-4, -4, -6, 8, 8, 12), "#f2d04a", "#fff0a0", "#c9a227", "fur"),
    P("leg_r", (-2.5, 14, 2), (-1, 0, -1, 2, 9, 2), "#e08a2a", "#f0a040", "#a8601a", parent="body", anim=[swing(0, 1.1)]),
    P("leg_l", (2.5, 14, 2), (-1, 0, -1, 2, 9, 2), "#e08a2a", "#f0a040", "#a8601a", parent="body", anim=[swing(1, 1.1)]),
    P("foot_r", (-2.5, 23, 2), (-1.5, 0, -3, 3, 1, 4), "#e08a2a", dark="#a8601a", parent="leg_r"),
    P("foot_l", (2.5, 23, 2), (-1.5, 0, -3, 3, 1, 4), "#e08a2a", dark="#a8601a", parent="leg_l"),
    P("neck", (0, 8, -5), (-1.5, -9, -1.5, 3, 10, 3), "#f2d04a", "#fff0a0", "#c9a227", "fur", parent="body"),
    P("head", (0, -1, -5), (-3, -4, -4, 6, 5, 7), "#f8e07a", "#fff6c0", "#c9a227", parent="neck", anim=[LOOK],
      decor={"front": [(1, 1, 1, 1, "#1b2a4a"), (4, 1, 1, 1, "#1b2a4a")]}),
    P("beak", (0, -2, -9), (-1.5, -1, -4, 3, 2, 4), "#e08a2a", "#f0a040", "#a8601a", parent="head", anim=[LOOK]),
    P("crest", (0, -5, -5), (-1, -3, -1, 2, 3, 3), "#4f6fa8", "#7aa0da", "#3f5a8c", parent="head", anim=[LOOK]),
    P("wing_r", (-4, 7, -1), (-1, 0, -3, 1, 6, 9), "#4f6fa8", "#8fb0e6", "#3f5a8c", "bands", parent="body",
      anim=[flap(0.35, 0.55, 1.0)]),
    P("wing_l", (4, 7, -1), (0, 0, -3, 1, 6, 9), "#4f6fa8", "#8fb0e6", "#3f5a8c", "bands", parent="body",
      anim=[flap(0.35, 0.55, -1.0)]),
    P("tail", (0, 8, 6), (-3, -2, 0, 6, 2, 7), "#4f6fa8", "#8fb0e6", "#3f5a8c", "bands", parent="body", rot=(-20, 0, 0)),
])

# ------------------------------------------------------------------ Zephyr
_t = lambda n, x, z, ph, h=6: P(n, (x, 18, z), (-1.5, 0, -1.5, 3, h, 3), "#e6f2ff", "#ffffff", "#9fc4e8", "cloud",
                                parent="body", anim=[sway(0.25, 0.14, ph, "x"), sway(0.2, 0.11, ph + 1.3, "z")])
SPECS["zephyr"] = dict(width=64, parts=[
    P("body", (0, 12, 0), (-7, -6, -7, 14, 12, 14), "#f2f8ff", "#ffffff", "#b8d6f2", "cloud", anim=[bob(1.2, 0.09)],
      decor={"front": [(3, 3, 3, 3, "#1c3b6e"), (8, 3, 3, 3, "#1c3b6e"), (4, 4, 1, 1, "#7fd4ff"), (9, 4, 1, 1, "#7fd4ff"),
                       (5, 8, 4, 2, "#1c3b6e")]}),
    P("puff_a", (-4, 6, -3), (-4, -4, -4, 8, 4, 8), "#ffffff", "#ffffff", "#cfe6fa", "cloud", parent="body"),
    P("puff_b", (4, 6, 3), (-3, -3, -3, 6, 3, 6), "#ffffff", "#ffffff", "#cfe6fa", "cloud", parent="body"),
    _t("tent_a", -4, -4, 0.0), _t("tent_b", 4, -4, 1.1), _t("tent_c", -4, 4, 2.2), _t("tent_d", 4, 4, 3.3),
    _t("tent_e", 0, 0, 4.4, 8),
])

# ------------------------------------------------------------------ Honey Golem
SPECS["honey_golem"] = dict(width=128, parts=[
    P("body", (0, 6, 0), (-7, -10, -4, 14, 20, 8), "#e8ac3f", "#ffd25a", "#8a5200", "comb",
      decor={"front": [(5, 6, 4, 4, "#ffe9a0"), (6, 7, 2, 2, "#ffbf2e")]}),
    P("back_plate", (0, 6, 4), (-6, -9, 0, 12, 16, 2), "#c9810d", "#f0a81c", "#8a5200", "comb", parent="body"),
    P("head", (0, -4, 0), (-4, -8, -4, 8, 8, 8), "#f0b84a", "#ffd25a", "#8a5200", "comb", parent="body", anim=[LOOK],
      decor={"front": [(1, 3, 2, 2, "#3a1f00"), (5, 3, 2, 2, "#3a1f00"), (2, 3, 1, 1, "#fff0a0"), (6, 3, 1, 1, "#fff0a0"),
                       (3, 6, 2, 1, "#8a5200")]}),
    P("crest", (0, -12, 0), (-3, -2, -3, 6, 2, 6), "#ffbf2e", "#ffe38a", "#c9810d", "comb", parent="head", anim=[LOOK]),
    P("arm_r", (-7, -2, 0), (-4, -2, -2, 4, 22, 4), "#e8ac3f", "#ffd25a", "#8a5200", "comb", parent="body", anim=[swing(1, 0.8)]),
    P("arm_l", (7, -2, 0), (0, -2, -2, 4, 22, 4), "#e8ac3f", "#ffd25a", "#8a5200", "comb", parent="body", anim=[swing(0, 0.8)]),
    P("leg_r", (-3.5, 14, 0), (-3, 0, -3, 6, 10, 6), "#c9810d", "#e8ac3f", "#8a5200", "comb", parent="body", anim=[swing(0, 1.0)]),
    P("leg_l", (3.5, 14, 0), (-3, 0, -3, 6, 10, 6), "#c9810d", "#e8ac3f", "#8a5200", "comb", parent="body", anim=[swing(1, 1.0)]),
])

# ------------------------------------------------------------------ Magma Hound
_hl = lambda n, x, z, ph: P(n, (x, 16, z), (-1.5, 0, -1.5, 3, 8, 3), "#3a1f1c", "#57403c", "#1f1210", "rock", parent="body",
                            anim=[swing(ph, 1.2)])
SPECS["magma_hound"] = dict(width=64, parts=[
    P("body", (0, 13, 0), (-3.5, -3.5, -6, 7, 7, 12), "#3a1f1c", "#57403c", "#1f1210", "rock"),
    _hl("leg_fr", -2.5, -4, 0), _hl("leg_fl", 2.5, -4, 1), _hl("leg_br", -2.5, 4, 1), _hl("leg_bl", 2.5, 4, 0),
    P("head", (0, 10, -6), (-3, -3, -5, 6, 6, 5), "#4a2a26", "#6b3d36", "#1f1210", "rock", parent="body", anim=[LOOK],
      decor={"front": [(0, 1, 1, 1, "#ffb02e"), (5, 1, 1, 1, "#ffb02e"), (1, 1, 1, 1, "#ff6a1a"), (4, 1, 1, 1, "#ff6a1a")]}),
    P("snout", (0, 11, -11), (-1.5, 0, -3, 3, 3, 3), "#2a1614", "#3a1f1c", "#120a09", "rock", parent="head", anim=[LOOK],
      decor={"front": [(0, 2, 1, 1, "#ff6a1a"), (2, 2, 1, 1, "#ff6a1a")]}),
    P("ear_r", (-2, 7, -8), (-1, -2, -1, 2, 3, 1), "#2a1614", "#57403c", "#120a09", parent="head", anim=[LOOK]),
    P("ear_l", (2, 7, -8), (-1, -2, -1, 2, 3, 1), "#2a1614", "#57403c", "#120a09", parent="head", anim=[LOOK]),
    P("mane", (0, 9.5, -3), (-1, -2, -3, 2, 2, 6), "#ff6a1a", "#ffb02e", "#c93a08", "ember", parent="body"),
    P("tail", (0, 11, 6), (-1, 0, 0, 2, 2, 8), "#ff6a1a", "#ffb02e", "#c93a08", "ember", parent="body", rot=(-35, 0, 0),
      anim=[sway(0.25, 0.2, 0.0, "y")]),
])

# ------------------------------------------------------------------ Sporeling
SPECS["sporeling"] = dict(width=64, parts=[
    P("stem", (0, 6, 0), (-3, 0, -3, 6, 10, 6), "#f1eadf", "#ffffff", "#b8ad9a", "fur",
      decor={"front": [(1, 2, 1, 2, "#2a1a33"), (4, 2, 1, 2, "#2a1a33"), (2, 6, 2, 1, "#8a6a7a")]}),
    P("cap", (0, 6, 0), (-8, -6, -8, 16, 6, 16), "#b04bff", "#d46bff", "#7a2cc0", "spots", parent="stem", anim=[LOOK]),
    P("cap_top", (0, 0, 0), (-5, -3, -5, 10, 3, 10), "#c264ff", "#e08cff", "#7a2cc0", "spots", parent="cap", anim=[LOOK]),
    P("leg_r", (-2, 16, 0), (-1.5, 0, -1.5, 3, 8, 3), "#f1eadf", "#ffffff", "#b8ad9a", parent="stem", anim=[swing(0, 1.3)]),
    P("leg_l", (2, 16, 0), (-1.5, 0, -1.5, 3, 8, 3), "#f1eadf", "#ffffff", "#b8ad9a", parent="stem", anim=[swing(1, 1.3)]),
    P("arm_r", (-4, 8, 0), (-1, 0, -1, 2, 7, 2), "#f1eadf", "#ffffff", "#b8ad9a", parent="stem", anim=[swing(1, 1.0)]),
    P("arm_l", (4, 8, 0), (-1, 0, -1, 2, 7, 2), "#f1eadf", "#ffffff", "#b8ad9a", parent="stem", anim=[swing(0, 1.0)]),
])

# ------------------------------------------------------------------ Sculk Stalker
SPECS["sculk_stalker"] = dict(width=64, parts=[
    P("body", (0, 6, 0), (-4, -10, -2, 8, 18, 4), "#0f2a33", "#1b4452", "#061418", "sculk",
      decor={"front": [(2, 5, 4, 5, "#1fd6e0"), (3, 6, 2, 3, "#d2fdff")]}),
    P("head", (0, -4, 0), (-3, -8, -3, 6, 8, 6), "#143642", "#1b4452", "#061418", "sculk", parent="body", anim=[LOOK],
      decor={"front": [(1, 4, 1, 1, "#7af2f7"), (4, 4, 1, 1, "#7af2f7")]}),
    P("horn_r", (-2, -12, 0), (-1, -5, -1, 2, 5, 2), "#1b4452", "#2a6a80", "#061418", "sculk", parent="head", rot=(0, 0, -18), anim=[LOOK]),
    P("horn_l", (2, -12, 0), (-1, -5, -1, 2, 5, 2), "#1b4452", "#2a6a80", "#061418", "sculk", parent="head", rot=(0, 0, 18), anim=[LOOK]),
    P("arm_r", (-5.5, -2, 0), (-1.5, -1, -1.5, 3, 25, 3), "#0f2a33", "#1b4452", "#061418", "sculk", parent="body", anim=[swing(1, 0.7)]),
    P("arm_l", (5.5, -2, 0), (-1.5, -1, -1.5, 3, 25, 3), "#0f2a33", "#1b4452", "#061418", "sculk", parent="body", anim=[swing(0, 0.7)]),
    P("leg_r", (-2, 14, 0), (-1.5, 0, -1.5, 3, 10, 3), "#0f2a33", "#143642", "#061418", "sculk", parent="body", anim=[swing(0, 1.0)]),
    P("leg_l", (2, 14, 0), (-1.5, 0, -1.5, 3, 10, 3), "#0f2a33", "#143642", "#061418", "sculk", parent="body", anim=[swing(1, 1.0)]),
])

# ------------------------------------------------------------------ Frost Yeti
SPECS["frost_yeti"] = dict(width=128, parts=[
    P("body", (0, 4, 0), (-9, -12, -6, 18, 22, 12), "#e3f3fb", "#ffffff", "#9fc4d8", "fur"),
    P("head", (0, -9, -3), (-5, -8, -5, 10, 9, 9), "#eef8fd", "#ffffff", "#9fc4d8", "fur", parent="body", anim=[LOOK],
      decor={"front": [(1, 3, 2, 2, "#0f2d44"), (7, 3, 2, 2, "#0f2d44"), (1, 3, 1, 1, "#7fe0ff"), (8, 3, 1, 1, "#7fe0ff"),
                       (3, 6, 4, 2, "#5a7e92")]}),
    P("tusk_r", (-2, -6, -8), (-0.5, 0, -1, 1, 5, 1), "#fffbe8", "#ffffff", "#d8d2b0", parent="head", anim=[LOOK]),
    P("tusk_l", (2, -6, -8), (-0.5, 0, -1, 1, 5, 1), "#fffbe8", "#ffffff", "#d8d2b0", parent="head", anim=[LOOK]),
    P("arm_r", (-10, -6, 0), (-4, -2, -4, 8, 22, 8), "#e3f3fb", "#ffffff", "#9fc4d8", "fur", parent="body", anim=[swing(1, 0.8)]),
    P("arm_l", (10, -6, 0), (-4, -2, -4, 8, 22, 8), "#e3f3fb", "#ffffff", "#9fc4d8", "fur", parent="body", anim=[swing(0, 0.8)]),
    P("leg_r", (-5, 14, 0), (-4, 0, -4, 8, 10, 8), "#cfe6f2", "#e3f3fb", "#8fb4c8", "fur", parent="body", anim=[swing(0, 1.0)]),
    P("leg_l", (5, 14, 0), (-4, 0, -4, 8, 10, 8), "#cfe6f2", "#e3f3fb", "#8fb4c8", "fur", parent="body", anim=[swing(1, 1.0)]),
])

# ------------------------------------------------------------------ Crystal Beetle
_bl = lambda n, x, z, ph: P(n, (x, 18, z), (-1, 0, -1, 2, 6, 2), "#4a3478", "#684a94", "#2a1c48", parent="shell", anim=[swing(ph, 1.3)])
SPECS["crystal_beetle"] = dict(width=64, parts=[
    P("shell", (0, 16, 0), (-6, -5, -7, 12, 6, 14), "#684a94", "#8a68ba", "#3a2860", "crystal"),
    P("gem_a", (-2, 11, -2), (-1.5, -5, -1.5, 3, 5, 3), "#ff7ad8", "#ffa8e8", "#c445a4", "crystal", parent="shell"),
    P("gem_b", (2.5, 11, 2), (-1, -7, -1, 2, 7, 2), "#ff7ad8", "#ffe0f6", "#c445a4", "crystal", parent="shell"),
    P("gem_c", (-1, 11, 5), (-1, -4, -1, 2, 4, 2), "#7affd8", "#d0fff0", "#2fb892", "crystal", parent="shell"),
    P("head", (0, 17, -7), (-3, -3, -4, 6, 5, 4), "#4a3478", "#684a94", "#2a1c48", parent="shell", anim=[LOOK],
      decor={"front": [(0, 1, 2, 2, "#ff7ad8"), (4, 1, 2, 2, "#ff7ad8")]}),
    P("mand_r", (-1.5, 18, -11), (-1, 0, -3, 1, 1, 3), "#2a1c48", dark="#120a24", parent="head", anim=[LOOK]),
    P("mand_l", (1.5, 18, -11), (0, 0, -3, 1, 1, 3), "#2a1c48", dark="#120a24", parent="head", anim=[LOOK]),
    P("ant_r", (-1.5, 14, -10), (-0.5, -5, -0.5, 1, 5, 1), "#2a1c48", dark="#120a24", parent="head", rot=(-30, 0, 0), anim=[LOOK]),
    P("ant_l", (1.5, 14, -10), (-0.5, -5, -0.5, 1, 5, 1), "#2a1c48", dark="#120a24", parent="head", rot=(-30, 0, 0), anim=[LOOK]),
    _bl("leg_fr", -5, -4, 0), _bl("leg_fl", 5, -4, 1), _bl("leg_mr", -5, 0, 1), _bl("leg_ml", 5, 0, 0),
    _bl("leg_br", -5, 4, 0), _bl("leg_bl", 5, 4, 1),
])

# ------------------------------------------------------------------ Jelly Hopper
SPECS["jelly_hopper"] = dict(width=64, parts=[
    P("body", (0, 24, 0), (-6, -10, -6, 12, 10, 12), "#4aab44", "#8dff6a", "#2a6a26", "jelly", anim=[sway(0.05, 0.2, 0.0, "z")],
      decor={"front": [(2, 3, 3, 3, "#0f2d0c"), (7, 3, 3, 3, "#0f2d0c"), (3, 4, 1, 1, "#ffffff"), (8, 4, 1, 1, "#ffffff"),
                       (5, 7, 2, 1, "#1f5a1c")]}),
    P("nub_a", (-3, 14, -2), (-1.5, -3, -1.5, 3, 3, 3), "#8dff6a", "#bcffa4", "#4aab44", "jelly", parent="body"),
    P("nub_b", (3, 14, 2), (-1.5, -2, -1.5, 3, 2, 3), "#8dff6a", "#bcffa4", "#4aab44", "jelly", parent="body"),
])


# ------------------------------------------------------------------ Nectar Wasp
_wl = lambda n, x, z: P(n, (x, 17.5, z), (-0.5, 0, -0.5, 1, 4, 1), "#2a1a05", dark="#120a02", parent="body", anim=[sway(0.15, 0.1, x + z, "x")])
SPECS["nectar_wasp"] = dict(width=64, parts=[
    P("body", (0, 14, 0), (-3, -3, -5, 6, 6, 10), "#ffcf2e", "#ffe27a", "#2a1a05", "bands", anim=[bob(0.8, 0.12)]),
    P("head", (0, 14, -5), (-2.5, -2.5, -4, 5, 5, 4), "#ffcf2e", "#ffe27a", "#8a5200", parent="body", anim=[LOOK],
      decor={"front": [(0, 1, 2, 2, "#120a02"), (3, 1, 2, 2, "#120a02"), (1, 3, 3, 1, "#8a5200")]}),
    P("stinger", (0, 14, 5), (-0.5, -0.5, 0, 1, 1, 4), "#2a1a05", dark="#120a02", parent="body"),
    P("ant_r", (-1, 11.5, -8), (-0.5, -4, -0.5, 1, 4, 1), "#2a1a05", dark="#120a02", parent="head", rot=(-25, 0, 0)),
    P("ant_l", (1, 11.5, -8), (-0.5, -4, -0.5, 1, 4, 1), "#2a1a05", dark="#120a02", parent="head", rot=(-25, 0, 0)),
    P("wing_r", (-2, 11, -1), (-9, 0, -2, 9, 1, 5), "#dff3ff", "#ffffff", "#9fc4d8", "cloud", parent="body", anim=[flap(0.9, 1.6, -1.0, -0.2)]),
    P("wing_l", (2, 11, -1), (0, 0, -2, 9, 1, 5), "#dff3ff", "#ffffff", "#9fc4d8", "cloud", parent="body", anim=[flap(0.9, 1.6, 1.0, 0.2)]),
    _wl("leg_a", -1.5, -2), _wl("leg_b", 1.5, -2), _wl("leg_c", -1.5, 1), _wl("leg_d", 1.5, 1),
])

# ------------------------------------------------------------------ Glow Stag
_gl = lambda n, x, z, ph: P(n, (x, 14, z), (-1, 0, -1, 2, 10, 2), "#6a4f78", "#8a6a98", "#3f2d4a", parent="body", anim=[swing(ph, 1.2)])
SPECS["glow_stag"] = dict(width=64, parts=[
    P("body", (0, 10, 0), (-4, -4, -7, 8, 8, 14), "#8a6a98", "#a68ab4", "#5a4468", "spots"),
    _gl("leg_fr", -2.5, -5, 0), _gl("leg_fl", 2.5, -5, 1), _gl("leg_br", -2.5, 5, 1), _gl("leg_bl", 2.5, 5, 0),
    P("neck", (0, 8, -6), (-2, -7, -2, 4, 9, 4), "#8a6a98", "#a68ab4", "#5a4468", parent="body", rot=(-20, 0, 0)),
    P("head", (0, 1.5, -9), (-2.5, -2.5, -5, 5, 5, 6), "#a68ab4", "#c4aad0", "#5a4468", parent="neck", anim=[LOOK],
      decor={"front": [(0, 1, 1, 1, "#0f2d2a"), (4, 1, 1, 1, "#0f2d2a")]}),
    P("snout", (0, 2.5, -14), (-1.5, -1, -3, 3, 2, 3), "#2a1c34", dark="#120a1a", parent="head", anim=[LOOK]),
    P("antler_r", (-1.5, -1, -8), (-0.5, -8, -0.5, 1, 8, 1), "#46e6c0", "#a0fae6", "#28b896", parent="head", rot=(0, 0, -14), anim=[LOOK]),
    P("antler_l", (1.5, -1, -8), (-0.5, -8, -0.5, 1, 8, 1), "#46e6c0", "#a0fae6", "#28b896", parent="head", rot=(0, 0, 14), anim=[LOOK]),
    P("tine_r", (-3, -6, -8), (-0.5, -4, -0.5, 1, 4, 1), "#46e6c0", "#a0fae6", "#28b896", parent="head", rot=(0, 0, -40), anim=[LOOK]),
    P("tine_l", (3, -6, -8), (-0.5, -4, -0.5, 1, 4, 1), "#46e6c0", "#a0fae6", "#28b896", parent="head", rot=(0, 0, 40), anim=[LOOK]),
    P("tail", (0, 7, 7), (-1.5, -1, 0, 3, 3, 2), "#f1eadf", "#ffffff", "#b8ad9a", parent="body"),
])

# ------------------------------------------------------------------ Ember Wraith
_fl = lambda n, x, z, ph, h=9: P(n, (x, 16, z), (-2, 0, -2, 4, h, 4), "#ff7a1a", "#ffd070", "#c93a08", "ember", parent="skull",
                                 anim=[sway(0.22, 0.12, ph, "x"), sway(0.18, 0.1, ph + 1.1, "z")])
SPECS["ember_wraith"] = dict(width=64, parts=[
    P("skull", (0, 11, 0), (-5, -5, -5, 10, 10, 10), "#2a2a30", "#40404a", "#121216", "rock", anim=[bob(1.4, 0.1)],
      decor={"front": [(1, 3, 3, 3, "#ff7a1a"), (6, 3, 3, 3, "#ff7a1a"), (2, 4, 1, 1, "#ffe0a0"), (7, 4, 1, 1, "#ffe0a0"),
                       (2, 8, 6, 1, "#ff7a1a")]}),
    P("jaw", (0, 16, -1), (-4, 0, -4, 8, 2, 8), "#1f1f24", "#34343b", "#121216", "rock", parent="skull"),
    P("crown", (0, 6, 0), (-3, -4, -3, 6, 4, 6), "#ff7a1a", "#ffd070", "#c93a08", "ember", parent="skull"),
    _fl("flame_a", -3, -2, 0.0), _fl("flame_b", 3, -2, 1.4), _fl("flame_c", -3, 3, 2.8), _fl("flame_d", 3, 3, 4.2),
    _fl("flame_e", 0, 0, 5.6, 12),
])


# ------------------------------------------------------------------ Prism Moth
SPECS["prism_moth"] = dict(width=64, parts=[
    P("body", (0, 14, 0), (-1.5, -1.5, -4, 3, 3, 8), "#ffe0f6", "#ffffff", "#c445a4", "crystal", anim=[bob(1.0, 0.12)]),
    P("head", (0, 14, -4), (-2, -2, -3, 4, 4, 3), "#ffa8e8", "#ffe0f6", "#c445a4", parent="body", anim=[LOOK],
      decor={"front": [(0, 1, 1, 2, "#2a0a24"), (3, 1, 1, 2, "#2a0a24")]}),
    P("ant_r", (-1, 12, -7), (-0.5, -4, -0.5, 1, 4, 1), "#7affd8", "#d0fff0", "#2fb892", parent="head", rot=(-30, 0, -15)),
    P("ant_l", (1, 12, -7), (-0.5, -4, -0.5, 1, 4, 1), "#7affd8", "#d0fff0", "#2fb892", parent="head", rot=(-30, 0, 15)),
    P("wing_r", (-1.5, 12.5, -1), (-10, 0, -4, 10, 1, 9), "#ff7ad8", "#7affd8", "#c445a4", "crystal", parent="body", anim=[flap(0.8, 1.1, -1.0, -0.15)]),
    P("wing_l", (1.5, 12.5, -1), (0, 0, -4, 10, 1, 9), "#ff7ad8", "#7affd8", "#c445a4", "crystal", parent="body", anim=[flap(0.8, 1.1, 1.0, 0.15)]),
])

# ------------------------------------------------------------------ Frost Hare
SPECS["frost_hare"] = dict(width=64, parts=[
    P("body", (0, 18, 0), (-3, -3, -5, 6, 6, 9), "#eaf6ff", "#ffffff", "#9fc4d8", "fur"),
    P("hind_r", (-3, 19, 3), (-1.5, 0, -2, 3, 5, 5), "#d6ecf8", "#ffffff", "#8fb4c8", "fur", parent="body", anim=[swing(0, 1.4)]),
    P("hind_l", (3, 19, 3), (-1.5, 0, -2, 3, 5, 5), "#d6ecf8", "#ffffff", "#8fb4c8", "fur", parent="body", anim=[swing(1, 1.4)]),
    P("fore_r", (-2, 20, -4), (-1, 0, -1, 2, 4, 2), "#d6ecf8", "#ffffff", "#8fb4c8", parent="body", anim=[swing(1, 1.4)]),
    P("fore_l", (2, 20, -4), (-1, 0, -1, 2, 4, 2), "#d6ecf8", "#ffffff", "#8fb4c8", parent="body", anim=[swing(0, 1.4)]),
    P("head", (0, 16, -5), (-2.5, -2.5, -4, 5, 5, 5), "#f4fbff", "#ffffff", "#9fc4d8", "fur", parent="body", anim=[LOOK],
      decor={"front": [(0, 1, 1, 1, "#0f2d44"), (4, 1, 1, 1, "#0f2d44"), (2, 3, 1, 1, "#58a8d0")]}),
    P("ear_r", (-1.5, 13.5, -3), (-1, -6, -0.5, 2, 6, 1), "#eaf6ff", "#ffffff", "#58d8ff", parent="head", rot=(0, 0, -8), anim=[LOOK]),
    P("ear_l", (1.5, 13.5, -3), (-1, -6, -0.5, 2, 6, 1), "#eaf6ff", "#ffffff", "#58d8ff", parent="head", rot=(0, 0, 8), anim=[LOOK]),
    P("tail", (0, 17, 4), (-1.5, -1.5, 0, 3, 3, 2), "#ffffff", "#ffffff", "#c0dcec", "fur", parent="body"),
])


# ----------------------------------------------------------------------------
def pack(spec):
    """Assign uv origins with a simple shelf packer. Returns height used."""
    w = spec["width"]
    x = y = shelf = 0
    for part in spec["parts"]:
        bx, by, bz, dx, dy, dz = part["box"]
        dx, dy, dz = int(np.ceil(dx)), int(np.ceil(dy)), int(np.ceil(dz))
        pw, ph = 2 * (dx + dz), dy + dz
        if x + pw > w:
            x = 0
            y += shelf
            shelf = 0
        part["uv"] = [x, y]
        x += pw
        shelf = max(shelf, ph)
    h = y + shelf
    return int(np.ceil(h / 16.0) * 16)


def faces(part):
    u, v = part["uv"]
    dx, dy, dz = [int(np.ceil(d)) for d in part["box"][3:]]
    return {
        "top": (u + dz, v, dx, dz),
        "bottom": (u + dz + dx, v, dx, dz),
        "right": (u, v + dz, dz, dy),
        "front": (u + dz, v + dz, dx, dy),
        "left": (u + dz + dx, v + dz, dz, dy),
        "back": (u + 2 * dz + dx, v + dz, dx, dy),
    }


def style_pixel(style, base, alt, dark, n, x, y, w, h, rs):
    t = n
    if style == "plain":
        return alt if t > 0.75 else dark if t < 0.15 else base
    if style == "fur":
        stripe = ((x * 3 + y * 7) % 5 == 0) and t > 0.4
        return dark if (t < 0.2 or stripe and rs.rand() < 0.5) else alt if t > 0.7 else base
    if style == "spots":
        spot = (((x // 3) * 7 + (y // 3) * 5) % 4 == 0) and (x % 3 != 2 and y % 3 != 2)
        return alt if spot else dark if t < 0.12 else base
    if style == "bands":
        band = (y // 2) % 2 == 0
        return alt if band and t > 0.3 else dark if t < 0.15 else base
    if style == "comb":
        cx = (x + (3 if (y // 3) % 2 else 0)) % 6
        cell_edge = cx == 0 or y % 3 == 0
        return dark if cell_edge else alt if t > 0.72 else base
    if style == "rock":
        crack = t < 0.14
        return dark if crack else alt if t > 0.8 else base
    if style == "ember":
        return alt if t > 0.55 else dark if t < 0.2 else base
    if style == "cloud":
        return alt if t > 0.55 else dark if t < 0.15 else base
    if style == "sculk":
        vein = ((x * 5 + y * 3) % 11 == 0) and t > 0.5
        return "#1fd6e0" if vein else dark if t < 0.18 else alt if t > 0.8 else base
    if style == "crystal":
        facet = (x + y) % 5 == 0
        return alt if facet else dark if t < 0.15 else base
    if style == "jelly":
        return alt if t > 0.68 else dark if t < 0.14 else base
    return base


def paint(spec, height):
    w = spec["width"]
    arr = blank(w, height)
    for part in spec["parts"]:
        pnt = part["paint"]
        base, alt, dark = (pnt["base"], pnt["alt"], pnt["dark"])
        n_full = noise_field(seed_of(part["name"]), w=48, h=48, octaves=((6, 0.5), (12, 0.3), (24, 0.2)))
        rs = np.random.RandomState(seed_of(part["name"] + "x"))
        for fname, (fx, fy, fw, fh) in faces(part).items():
            shade_f = {"top": 1.12, "bottom": 0.7, "right": 0.88, "left": 0.88, "front": 1.0, "back": 0.92}[fname]
            for yy in range(fh):
                for xx in range(fw):
                    n = n_full[(yy * 3 + fx) % 48, (xx * 3 + fy) % 48]
                    c = style_pixel(pnt["style"], base, alt, dark, n, xx, yy, fw, fh, rs)
                    rgb = hx(c) if isinstance(c, str) else c
                    put(arr, fx + xx, fy + yy, shade(rgb, shade_f))
            for (dx, dy, dw, dh, col) in pnt["decor"].get(fname, []):
                for yy in range(dy, dy + dh):
                    for xx in range(dx, dx + dw):
                        if 0 <= xx < fw and 0 <= yy < fh:
                            put(arr, fx + xx, fy + yy, hx(col))
    return arr


def export_spec(mob_id, spec, model_dir, tex_dir):
    height = pack(spec)
    arr = paint(spec, height)
    out = dict(texture=[spec["width"], height], parts=[
        dict(name=p["name"], parent=p["parent"], pivot=p["pivot"], box=p["box"], uv=p["uv"], rot=p["rot"],
             anim=p["anim"], mirror=p["mirror"]) for p in spec["parts"]])
    model_dir.mkdir(parents=True, exist_ok=True)
    tex_dir.mkdir(parents=True, exist_ok=True)
    (model_dir / f"{mob_id}.json").write_text(json.dumps(out, indent=1))
    to_image(arr).save(tex_dir / f"{mob_id}.png")

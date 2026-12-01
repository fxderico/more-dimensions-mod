# Project: Multiverse

A Fabric mod for Minecraft 1.21.11 that adds sixteen new dimensions, each with its own blocks, ores,
terrain, weather colours and custom mobs, joined by a two way portal system. Everyone on a server
needs the mod installed.

![All blocks](docs/blocks.png)

## Portals

Build a rectangular frame (minimum 4 wide by 5 tall outside, maximum 23 by 23, like a nether
portal) out of the realm's frame block and light the inside with **flint and steel**. A fire charge
works as well.

| Realm | Frame block | Terrain |
| --- | --- | --- |
| The Aether | Glowstone | Floating islands in a bright sky, no void |
| The Honey Hive | Honey block | Nectar meadows, hive forests, honey pools |
| The Magma Depths | Magma block | Nether style caverns with a lava sea |
| The Mycelium Wilds | Any mushroom block or stem | Giant mushrooms, glowcap groves |
| The Sculk Abyss | Sculk | Pitch dark, sculk everywhere, ancient cities |
| The Frozen Reach | Packed ice | Tall frozen peaks and frost forests |
| The Prism Caverns | Amethyst block | One huge cave full of crystal clusters |
| The Gel Marsh | Slime block | Green swamp, jelly hills |

How travel works:

* The frame decides where the portal leads. You can build any frame in any dimension, so the
  chain Overworld, Honey, Magma, Frozen, Warden, Mushroom (or any other order) just works.
* A portal of the realm you are standing in takes you back to the dimension you came from. The
  trail of dimensions is remembered per player, saved with the player and survives restarts.
* Coordinates map 1 to 1. Your velocity and the way you face relative to the portal are kept, and
  inventory is untouched.
* Arrival portals are looked up with the vanilla portal point of interest storage inside a 128
  block radius before a new one is generated, so portals are reused instead of duplicated.
* All of it runs on the server thread with per entity data, so it is safe on multiplayer servers.
* Falling out of the Aether sends you back to where you came from with slow falling.

### Ore realms

A frame of an ore block leads to a dimension that is one huge deposit of that ore, with its own stone
and bricks, and pockets of the ore block itself so you can build the frame from inside.

| Realm | Frame block |
| --- | --- |
| The Coal Seams | Block of Coal |
| The Iron Ridge | Block of Iron |
| The Copper Basin | Any copper block, any oxidation |
| The Golden Wastes | Block of Gold |
| The Redstone Circuit | Block of Redstone |
| The Lapis Grotto | Block of Lapis Lazuli |
| The Diamond Vault | Block of Diamond |
| The Emerald Highlands | Block of Emerald |

## Blocks

Every realm has its own stone, bricks, polished stone, pillar, lamp, ores and crystals, plus
trees, soil and glass where it makes sense. Portal textures are animated spirals in each realm's colour. Stone and brick blocks have stairs and slabs. Ores
drop gems and shards that work as beacon payment.

## Mobs

Only these spawn in the realms, plus the vanilla species that belong there (bees in Honey, striders and magma cubes in Magma, and so on). No zombies, skeletons, creepers or spiders.

| Mob | Realm | Notes |
| --- | --- | --- |
| Sky Moa | Aether | Calm bird, glides, no fall damage |
| Zephyr | Aether | Flying storm cloud that throws gusts of wind |
| Honey Golem | Honey Hive | Neutral, slows and tires what it hits |
| Magma Hound | Magma Depths | Fire immune, sets targets on fire |
| Sporeling | Mycelium Wilds | Poisons and dizzies |
| Sculk Stalker | Sculk Abyss | Blinds with darkness |
| Frost Yeti | Frozen Reach | Heavy hitter, freezes and slows |
| Crystal Beetle | Prism Caverns | Armoured, neutral, makes you glow |
| Jelly Hopper | Gel Marsh | Hops after you in long arcs |
| Nectar Wasp | Honey Hive | Flying, stings with poison once provoked |
| Glow Stag | Mycelium Wilds | Shy deer with glowing antlers |
| Ember Wraith | Magma Depths | Floating burning skull that spits fireballs |
| Prism Moth | Prism Caverns | Harmless glittering flyer |
| Frost Hare | Frozen Reach | Shy snow hare |

## Beacons

* Copper ingots and every realm gem or shard are accepted as payment.
* Copper blocks and the realm gem blocks can build the pyramid.
* The pyramid is one layer cheaper: a 3x3 base reaches level 2 and a 7x7 base reaches level 4.
* New powers: Night Vision, Water Breathing, Fire Resistance, Slow Falling, Luck, Dolphin's Grace,
  Absorption, Health Boost and Conduit Power.

## Commands

* `/multiverse list`, `/multiverse where`
* `/multiverse tp <realm> [player]` (operators)
* `/multiverse portal <realm> [pos]` builds a lit portal (operators)

## Testing

The client gametest starts a real Minecraft client (software rendered, under a virtual display),
creates a world and plays through the mod:

* lights a frame with flint and steel, and checks a broken frame refuses to light
* walks a player through Honey, Magma, Frozen, Sculk Abyss and Mycelium Wilds, and back through
  every one of them, then does Prism Caverns and Gel Marsh, checking after each hop that the player
  arrived inside the right portal, kept rotation and inventory, and that no duplicate portals exist
* falls out of the Aether and checks the rescue
* waits in every realm and checks that mobs spawn on their own and that only the realm's own cast appears
* spawns every mob and places every block so the renderers and models are exercised, and saves
  screenshots

```
xvfb-run -a ./gradlew runClientGametest     # Linux, needs xvfb and mesa
```

GitHub Actions runs it on every push (see `.github/workflows/build.yml`) and uploads the
screenshots. `python3 tools/inspect_world.py run/server/world` lists the blocks and biomes that a
test server actually generated.

## Building

```
./gradlew build
```

Textures, models, loot, recipes, lang and worldgen are generated from `tools/spec.py`:

```
python3 tools/generate.py   # needs pillow and numpy
python3 tools/check.py      # consistency checks
python3 tools/block_sheet.py
```

The generated files are committed, so you only need Python if you change the content.

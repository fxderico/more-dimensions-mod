"""Prints which blocks and biomes the generated chunks of each realm contain.

Usage: python3 tools/inspect_world.py run/server/world
Used to confirm every realm generates its own blocks after a test server run.
"""
import collections
import struct
import sys
import zlib
from pathlib import Path


def read_nbt(buf):
    pos = 0

    def u(fmt):
        nonlocal pos
        size = struct.calcsize(fmt)
        v = struct.unpack_from(fmt, buf, pos)[0]
        pos += size
        return v

    def string():
        nonlocal pos
        n = u(">H")
        s = buf[pos:pos + n].decode("utf-8", "replace")
        pos += n
        return s

    def payload(t):
        nonlocal pos
        if t == 1: return u(">b")
        if t == 2: return u(">h")
        if t == 3: return u(">i")
        if t == 4: return u(">q")
        if t == 5: return u(">f")
        if t == 6: return u(">d")
        if t == 7:
            n = u(">i"); pos += n; return None
        if t == 8: return string()
        if t == 9:
            it = u(">b"); n = u(">i")
            return [payload(it) for _ in range(n)]
        if t == 10:
            d = {}
            while True:
                tt = u(">b")
                if tt == 0: return d
                k = string(); d[k] = payload(tt)
        if t == 11:
            n = u(">i"); pos += 4 * n; return None
        if t == 12:
            n = u(">i"); pos += 8 * n; return None
        raise ValueError(t)

    t = u(">b"); string()
    return payload(t)


def chunks(path):
    data = path.read_bytes()
    for i in range(1024):
        off = struct.unpack_from(">I", data, i * 4)[0]
        if off == 0:
            continue
        sector = off >> 8
        length = struct.unpack_from(">I", data, sector * 4096)[0]
        comp = data[sector * 4096 + 4]
        raw = data[sector * 4096 + 5: sector * 4096 + 4 + length]
        if comp == 2:
            yield read_nbt(zlib.decompress(raw))


def main(world):
    base = Path(world) / "dimensions/multiverse"
    for realm in sorted(p for p in base.iterdir() if p.is_dir()):
        blocks = collections.Counter()
        biomes = collections.Counter()
        n = 0
        for mca in (realm / "region").glob("*.mca"):
            for ch in chunks(mca):
                if ch.get("Status") != "minecraft:full":
                    continue
                n += 1
                for sec in ch.get("sections", []):
                    for e in sec.get("block_states", {}).get("palette", []):
                        blocks[e["Name"]] += 1
                    for b in sec.get("biomes", {}).get("palette", []):
                        biomes[b] += 1
        mine = {k: v for k, v in blocks.items() if k.startswith("multiverse:")}
        print(f"== {realm.name}: {n} full chunks")
        print("   biomes:", dict(biomes))
        print("   own blocks:", dict(sorted(mine.items(), key=lambda kv: -kv[1])))
        print("   other:", dict(sorted(((k, v) for k, v in blocks.items() if not k.startswith("multiverse:")), key=lambda kv: -kv[1])[:8]))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "run/server/world")

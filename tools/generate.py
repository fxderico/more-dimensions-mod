"""Entry point: python3 tools/generate.py  (regenerates every mechanical resource)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gen_assets  # noqa: E402

if __name__ == "__main__":
    gen_assets.run()
    try:
        import gen_world
        gen_world.run()
    except ImportError:
        pass
    print("generated")

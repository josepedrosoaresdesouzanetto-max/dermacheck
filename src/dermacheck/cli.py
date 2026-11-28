import argparse
import os
from pathlib import Path

from filelock import FileLock

from .complement import reference_pairs
from .pipeline import prepare, validate
from .source import acquire


def main():
    parser = argparse.ArgumentParser(description="Engenharia e qualidade da HAM10000 v4.0")
    parser.add_argument("action", choices=["download", "prepare", "validate", "all"])
    parser.add_argument("--root", type=Path, default=Path(os.environ.get("DERMACHECK_ROOT", ".")))
    args = parser.parse_args()
    root = args.root.resolve()
    (root / "data").mkdir(parents=True, exist_ok=True)
    with FileLock(root / "data/pipeline.lock", timeout=1200):
        if args.action in ("download", "all"):
            acquire(root)
            reference_pairs(root, download=True)
        if args.action in ("prepare", "all"):
            prepare(root)
        if args.action in ("validate", "all"):
            print(f"{validate(root)} registros reconciliados nas três interfaces.")


if __name__ == "__main__":
    main()

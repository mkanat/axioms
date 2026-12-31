"""Build independent evidence from the released article pairs."""

from __future__ import annotations

import argparse
import struct
import subprocess
from pathlib import Path

ROOT = Path("tmp/symbols/simple")
OUT = ROOT / "write/replay"
SPLITS = ("calibrate", "dev", "reserve", "test")


def corpus(name: str) -> Path:
    """Resolve the cohort and split without opening any other records."""
    if name.startswith("different-"):
        return ROOT / "different" / name.removeprefix("different-")
    return ROOT / name


def prepare(name: str, lexicon: dict[str, int]) -> None:
    """Encode paired rows and count all eligible sites, including End."""
    stem = corpus(name)
    rows = sites = 0
    with (
        stem.with_suffix(".en.txt").open(encoding="utf-8", newline="\n") as ordinary,
        stem.with_suffix(".simple.txt").open(encoding="utf-8", newline="\n") as simple,
        (OUT / f"{name}.ids").open("wb") as out,
    ):
        out.write(struct.pack("<2I", 0, 0))
        for pair in zip(ordinary, simple, strict=True):
            rows += 1
            lengths: list[int] = []
            for line in pair:
                text = line.removesuffix("\n").casefold()
                symbols = text.split(" ") if text else []
                ids = [lexicon.setdefault(s, len(lexicon) + 2) for s in symbols]
                out.write(struct.pack(f"<{len(ids) + 1}I", len(ids), *ids))
                lengths.append(len(ids))
            if all(lengths):
                sites += lengths[1] + 1
        out.seek(0)
        out.write(struct.pack("<2I", rows, sites))
    if name != "train":
        (OUT / f"{name}.words").write_text(
            "\n\n" + "\n".join(lexicon) + "\n", encoding="utf-8"
        )


def main() -> None:
    """Create one sorted donor index and replay each requested split."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "names",
        nargs="+",
        choices=(*SPLITS, *(f"different-{name}" for name in SPLITS)),
    )
    names: list[str] = parser.parse_args().names
    OUT.mkdir(parents=True, exist_ok=True)
    runner = OUT / "ballots"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-pedantic",
            "-O3",
            str(Path(__file__).with_name("ballots.cpp")),
            "-o",
            str(runner),
        ],
        check=True,
    )
    lexicon: dict[str, int] = {}
    prepare("train", lexicon)
    for name in names:
        prepare(name, lexicon.copy())
    subprocess.run(
        [runner, OUT / "train", *(OUT / name for name in names)],
        check=True,
    )


if __name__ == "__main__":
    main()

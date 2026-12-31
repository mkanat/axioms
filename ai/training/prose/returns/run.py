"""Enumerate repeated phrases, compare voting rules and write six positions."""

from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import ROOT
from ai.training.prose.run import compile_program

PILOT = ROOT / "prose" / "pilot"
EARLY = ROOT / "recurrence" / "single"
BASES = {"pilot": PILOT, "introductions": EARLY, "full": ROOT}


def here(base: Path) -> Path:
    """Keep binary tables beside the replies to the same openings."""
    folder = base / "prose" / "returns"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def index(base: Path) -> None:
    """Prepare the links to previous occurrences."""
    subprocess.run([compile_program("returns/previous", base), base], check=True)


def earlier() -> None:
    """Supply the training flags for the already encoded introduction comparison."""
    path = EARLY / "prose" / "train"
    path.mkdir(parents=True, exist_ok=True)
    with (EARLY / "links" / "index" / "words").open(encoding="utf-8") as f:
        (path / "letters").write_bytes(bytes(w.rstrip("\n").isalpha() for w in f))


def find(base: Path, split: str, kind: str, jobs: int) -> None:
    """Make offset-ordered tables of eligible aligned phrases for each witness."""
    path = here(base)
    program = compile_program("returns/pairs", base)
    with TemporaryDirectory(dir=path) as tmp:
        dest = Path(tmp)
        subprocess.run([program, base, split, kind, dest, str(jobs)], check=True)
        with (dest / "all").open("wb") as out:
            for i in range(jobs):
                with (dest / str(i)).open("rb") as shard:
                    shutil.copyfileobj(shard, out, 1 << 20)
        (dest / "all").replace(path / f"{split}.{kind}.pairs")


RULES = ("joined", "columns", "ends", "all", "all_columns", "minimal", "inherited")


def vote(base: Path, split: str, kind: str) -> None:
    """Count whole replies and columns under alternative placements of the origins."""
    path = here(base)
    program = compile_program("returns/vote", base)
    with TemporaryDirectory(dir=path) as tmp:
        dest = Path(tmp)
        subprocess.run([program, base, split, kind, dest], check=True)
        for rule in RULES:
            (dest / rule).replace(path / f"{split}.{kind}.{rule}")


def main() -> None:
    """Run one pass, keeping intermediate observations available for replay."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["index", "find", "vote"])
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--kind", choices=["one", "three"], default="one")
    parser.add_argument("--data", choices=list(BASES), default="full")
    parser.add_argument("--jobs", type=int, choices=range(1, 9), default=3)
    a = parser.parse_args()
    if a.data != "full" and a.split == "test":
        parser.error("Use only development in the two small comparisons")
    base = BASES[a.data]
    if a.step == "index":
        if a.data == "introductions":
            earlier()
        index(base)
    elif a.step == "vote":
        vote(base, a.split, a.kind)
    else:
        find(base, a.split, a.kind, a.jobs)


if __name__ == "__main__":
    main()

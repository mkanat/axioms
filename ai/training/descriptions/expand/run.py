"""Compile readers locally, then issue proposals from the prompt files alone."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.expand.inputs import CUTS, HERE, index, work
from ai.training.descriptions.expand.seat import hidden


def build(source: str, folder: Path) -> Path:
    """Leave binary helpers under the ignored work directory."""
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / source
    with TemporaryDirectory(dir=folder) as temp:
        binary = Path(temp) / "program"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                HERE / (source + ".cpp"),
                "-o",
                binary,
            ],
            check=True,
        )
        binary.replace(out)
    return out


def seams(source: Path, folder: Path) -> None:
    """Generate candidate statement boundaries from training only."""
    binary = build("seams", folder)
    with TemporaryDirectory(dir=folder) as temp:
        p = Path(temp)
        mask = p / "omit"
        mask.write_bytes(b"")
        for suffix in ("", "_masked"):
            if suffix:
                with (source / "words").open(encoding="utf-8") as f:
                    mask.write_bytes(bytes(hidden(w.rstrip("\n")) for w in f))
            subprocess.run(
                [binary, source, p / "closed", p / "broad", mask], check=True
            )
            for name in ("closed", "broad"):
                (p / name).replace(folder / (name + suffix))


def write(binary: Path, source: Path, folder: Path, study: str) -> None:
    """Pass the original description or its matched alternative."""
    given = "swap" if study == "swap" else "input"
    mask = "masked" if study == "masked" else "kept"
    print(folder, study, flush=True)
    with TemporaryDirectory(dir=folder) as temp:
        path = Path(temp) / "written"
        subprocess.run([binary, source, folder / given, path, mask, "1024"], check=True)
        path.replace(folder / (study + ".ledger"))


def main() -> None:
    """Record all proposed completions without opening the target paragraphs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("seams", "dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--study", choices=("primary", "masked", "swap"))
    parser.add_argument("--cut", type=int, choices=CUTS)
    args = parser.parse_args()
    if args.pilot and args.step == "test":
        parser.error("Pilot uses dev only")
    source = index(pilot=args.pilot)
    folder = work(pilot=args.pilot)
    if args.step == "seams":
        seams(source, folder)
        return
    binary = build("write", folder)
    for cut in (args.cut,) if args.cut is not None else (8, 2, 0):
        for study in (args.study,) if args.study else ("primary", "swap", "masked"):
            if study == "masked" and cut != 8:
                continue
            write(binary, source, folder / args.step / str(cut), study)


if __name__ == "__main__":
    main()

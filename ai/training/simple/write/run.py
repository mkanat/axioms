"""Compile the writer and save all answers before opening any scores."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple

from ai.training.simple.write.prepare import GROUPS, PARTS, SOURCE, WORK

HERE = Path(__file__).parent
FILES = ("point", "trace", "six", "land.tsv", "free.tsv", "labels", "words")
DICTIONARY = SOURCE / "mobility" / "exchanges.tsv"


class Choice(NamedTuple):
    """Use the exact same base in every paired comparison."""

    base: str
    final: str


def selection(*, pilot: bool = False) -> Choice:
    """Use the initial choices on the pilot and a frozen decision for later runs."""
    if pilot:
        return Choice("stable", "extended")
    return Choice(*(HERE / "selected.txt").read_text(encoding="utf-8").split())


def compile_writer(folder: Path = WORK) -> Path:
    """Create the stand-alone executable using C++20."""
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as name:
        output = Path(name) / "issue"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                HERE / "issue.cpp",
                "-o",
                output,
            ],
            check=True,
        )
        return output.replace(folder / "issue")


def label(part: str, group: str) -> str:
    """Use short names on the primary paired source."""
    return part if group == "ordinary" else f"{part}-{group}"


def path(prefix: Path, key: str) -> Path:
    """Add an extension without changing the existing component."""
    return prefix.with_name(prefix.name + "." + key)


def digest(file: Path) -> str:
    """Digest inputs and outputs as a separate check on reruns."""
    with file.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def issue(  # ruff: ignore[too-many-arguments]
    part: str,
    group: str,
    selected: Choice,
    *,
    brief: bool,
    lexicon: Path | None,
    pilot: bool,
    folder: Path = WORK,
    destination: Path | None = None,
) -> Path:
    """Issue the claims in a fresh directory. Never open the score tables here."""
    p = (destination or folder) / label(part, group)
    if pilot:
        p = folder / "pilot" / p.name
    p.parent.mkdir(parents=True, exist_ok=True)
    inp = folder / f"{group}.pairs"
    questions = folder / f"{part}.questions"
    with TemporaryDirectory(dir=folder) as directory:
        stem = Path(directory) / "out"
        command = [
            compile_writer(folder),
            inp,
            lexicon or "-",
            *selected,
            "brief" if brief else "all",
            questions,
            stem,
        ]
        subprocess.run(command, check=True)
        with path(stem, "sha256").open("w", encoding="utf-8") as out:
            for x in [inp, questions, *([lexicon] if lexicon else [])]:
                print(digest(x), x, sep="  ", file=out)
            for k in FILES:
                file = path(stem, k)
                target = path(p, k)
                file.replace(target)
                print(digest(target), target, sep="  ", file=out)
        path(stem, "sha256").replace(path(p, "sha256"))
    return p


def main() -> None:
    """Keep all evaluations out of the generation process."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=PARTS)
    parser.add_argument("--group", choices=GROUPS, default="ordinary")
    parser.add_argument(
        "--brief", action="store_true", help="skip the dense six-position replay"
    )
    parser.add_argument(
        "--pilot",
        action="store_true",
        help="use pre-calibration choices with the development material",
    )
    parser.add_argument("--no-lexicon", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.part.removeprefix("different-") not in {"calibrate", "dev"}:
        parser.error("The pilot uses the development material")
    selected = selection(pilot=args.pilot)
    dictionary = None if args.no_lexicon else DICTIONARY
    print(
        issue(
            args.part,
            args.group,
            selected,
            brief=args.brief,
            lexicon=dictionary,
            pilot=args.pilot,
        )
    )


if __name__ == "__main__":
    main()

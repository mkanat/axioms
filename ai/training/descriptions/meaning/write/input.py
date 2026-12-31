"""Send the numbered visible English words one request at a time."""

from __future__ import annotations

import argparse
from array import array
from typing import TYPE_CHECKING

from ai.training.descriptions.meaning.discover import build, run
from ai.training.descriptions.meaning.prepare import DATA, WORK

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path


DEST = WORK / "write"


def source(*, pilot: bool) -> Path:
    """Select the earlier dictionary for each set of requests."""
    return WORK / ("dev" if pilot else "train")


def output(*, pilot: bool) -> Path:
    """Keep temporary writing files apart from discovery."""
    return DEST / ("dev" if pilot else "train")


def observe(*, pilot: bool) -> None:
    """Turn the previously unused pages into writing examples."""
    root = output(pilot=pilot)
    root.mkdir(parents=True, exist_ok=True)
    arguments = ["pilot"] if pilot else []
    run(build("write/observe"), source(pilot=pilot), root, *arguments)


def prepare_queries(
    training: Path, inputs: Iterable[str], destination: Path, *, pilot: bool = False
) -> int:
    """No future length or hidden words are included in a request record."""
    with (training / "words").open(encoding="utf-8") as file:
        names = {w.rstrip("\n"): k for k, w in enumerate(file)}
    if len(names) != (training / "letters").stat().st_size or names.get("") != 0:
        raise ValueError("Training vocabulary mismatch")
    unseen: dict[str, int] = {}
    destination.mkdir(parents=True, exist_ok=True)
    n = 0
    with (destination / "requests").open("wb") as f:
        for line in inputs:
            page, number, para, opening = line.removesuffix("\n").split("\t")
            if pilot and int(page) % 10 != 9:
                continue
            p = para.casefold().split()
            q = opening.casefold().split()
            if len(q) != int(number):
                raise ValueError(f"Wrong prefix for {page}")
            row = array("I", [int(page), len(p), len(q)])
            row.extend(
                names[w]
                if w in names
                else unseen.setdefault(w, len(names) + len(unseen))
                for w in (*p, *q)
            )
            f.write(row.tobytes())
            n += 1
    with (destination / "additional").open("w", encoding="utf-8") as f:
        f.writelines(w + "\n" for w in unseen)
    (destination / "letters").write_bytes(
        (training / "letters").read_bytes()
        + bytes(min(len(w), 255) if w.isalpha() else 0 for w in unseen)
    )
    return n


def prepare(split: str, mode: str, *, pilot: bool) -> None:
    """Read the shared prompts, retaining all requests in original order."""
    if pilot and split != "dev":
        raise ValueError("No test rehearsal")
    target = output(pilot=pilot) / (split + "." + mode)
    with (DATA / "checks" / (split + "." + mode + ".tsv")).open(encoding="utf-8") as f:
        n = prepare_queries(source(pilot=pilot), f, target, pilot=pilot)
    print(n, "requests in", target)


def main() -> None:
    """Build the observed templates or encode current visible requests."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("training", "blank", "prefix"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    args = parser.parse_args()
    if args.step == "training":
        observe(pilot=args.pilot)
    else:
        prepare(args.split, args.step, pilot=args.pilot)


if __name__ == "__main__":
    main()

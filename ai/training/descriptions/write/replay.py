"""Reverse the visible requests across paragraphs and check terminal decisions."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.descriptions.write.channel import Reader
from ai.training.descriptions.write.encode import root
from ai.training.descriptions.write.run import CHECKS, live
from ai.training.descriptions.write.score import verify

if TYPE_CHECKING:
    from pathlib import Path


def chosen(line: str, *, pilot: bool) -> bool:
    """Use every pilot request and one article ordinal residue elsewhere."""
    return pilot or int(line.partition("\t")[0]) % 113 == 41


def terminal(line: str) -> str:
    """Require an explicit distinction between stopping and truncation."""
    _, _, state, text = line.removesuffix("\n").split("\t")
    if state == "pass" and not text:
        return state
    if (state == "limit" and len(text.split()) == 48) or state == "end":
        return state
    raise ValueError(line)


def repeat(base: Path, requests: list[str], area: str) -> list[tuple[str, str]]:
    """Check shared training tables under a different question order."""
    actual = []
    if not area:
        responses = live(base, requests)
        for line in responses.splitlines():
            name, _, reply = line.split("\t", 2)
            actual.append((name, reply))
        return actual
    with Reader(base, area) as r:
        for line in requests:
            page, k, prompt, known = line.rstrip("\n").split("\t")
            for name, record in r.ask(prompt, known).proposals.items():
                actual.append((name, f"{page}\t{k}\t{record.state}\t{record.words}"))
    return actual


def replay(
    base: Path, split: str, mode: str, *, pilot: bool = False, area: str = ""
) -> str:
    """Mix order before replay and compare precisely with the earlier ledgers."""
    folder = CHECKS / "pilot" if pilot else CHECKS
    seal = base / area / f"{split}.{mode}.sha256"
    verify(seal)
    expected = []
    states: Counter[str] = Counter()
    for row in seal.read_text(encoding="utf-8").splitlines():
        path = base / area / row.split("  ", 1)[1].split("/")[-1]
        if not path.name.endswith(f".{mode}.tsv"):
            continue
        name = path.name.split(".")[1]
        with path.open(encoding="utf-8") as f:
            for line in f:
                states[terminal(line)] += 1
                if chosen(line, pilot=pilot):
                    expected.append((name, line.rstrip("\n")))
    with (folder / f"{split}.{mode}.tsv").open(encoding="utf-8") as f:
        requests = [line for line in f if chosen(line, pilot=pilot)]
    # Keep adjacent cuts of the same row apart to avoid cache dependence.
    requests = requests[::-2] + requests[-2::-2]
    actual = repeat(base, requests, area)
    if not requests or sorted(actual) != sorted(expected):
        raise ValueError("Different decisions in shuffled replay")
    return f"{mode} {len(requests)} requests {len(expected)} decisions {states.total()} state checks {states['pass']} abstentions {states['limit']} limits"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("blank", "prefix"))
    parser.add_argument(
        "--area", choices=("again", "breadth", "direction", "combine"), default=""
    )
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot is for dev only")
    print(
        replay(
            root(pilot=args.pilot),
            args.split,
            args.mode,
            pilot=args.pilot,
            area=args.area,
        )
    )

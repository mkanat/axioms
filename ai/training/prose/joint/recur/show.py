"""Inspect six direct continuations and re-align after the writer's own words."""

from __future__ import annotations

import argparse
import subprocess
import sys
from typing import TYPE_CHECKING

from ai.training.prose.joint.run import program
from ai.training.prose.live.names import Names
from ai.training.prose.run import home

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

RULES = (
    "One whole",
    "One column",
    "Gap whole",
    "Gap column",
    "Transfer whole",
    "Transfer column",
)
MISSING = 2**32 - 1


def words(names: Names, data: Sequence[int]) -> str:
    """Keep any silence or End visible, even inside a reply."""
    result = []
    for x in data:
        if not x or x == MISSING:
            result.append("<End>" if not x else "<silence>")
            break
        result.append(names.spelling(x))
    return " ".join(result)


def transfer(names: Names, label: str, data: Sequence[int]) -> None:
    """Display the differing earlier position and all proposed returns."""
    x, y, d, mask, count, site = data
    if not d:
        return
    placed = ", ".join(f"+{j + 1}" for j in range(6) if mask & (1 << j))
    print(
        f"{label} carries {names.spelling(x)!r} from distance {d} into {placed}. "
        f"{count} sites support the placement with different spellings across "
        f"articles. Training site {site} used {names.spelling(y)!r}."
    )


def render(names: Names, line: str) -> None:
    """Show the elections in pairs with their original vote counts."""
    raw = [int(w) for w in line.split()]
    if len(raw) != 88:
        raise ValueError("Reader issued an incomplete set of decisions")
    w, n, length, sites = raw[:4]
    print(f"One matched {w} positions at {n} sites.")
    if length:
        print(f"Gap matched {length - 1} of {length} positions at {sites} sites.")
    transfer(names, "Whole", raw[4:10])
    transfer(names, "Column", raw[10:16])
    for i, rule in enumerate(RULES):
        at = 16 + 6 * i
        a = words(names, raw[at : at + 6])
        b = words(names, raw[at + 36 : at + 42])
        print(f"{rule:16} {a}")
        if a != b:
            print(f"{'After each word':16} {b}")


def captions(names: Names, lines: Iterable[str]) -> list[str]:
    """Turn plain-text openings into independently numbered prompts."""
    result = []
    for line in lines:
        encoded = names.encode(line)
        if encoded:
            result.append(" ".join(map(str, encoded)))
    if not result:
        raise ValueError("Provide at least one nonempty opening")
    return result


def main() -> None:
    """Use the same training-only catalog as the full replay."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefix", nargs="*")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    root = home(pilot=args.pilot)
    if not (root / "prose" / "literal" / "catalog" / "info").is_file():
        parser.error("Build the corresponding prose.literal.catalog first")
    names = Names(root)
    queries = captions(names, args.prefix or sys.stdin)
    results = subprocess.check_output(
        [program("recur/show"), root],
        input="\n".join(queries) + "\n",
        text=True,
    )
    for prompt, line in zip(queries, results.splitlines(), strict=True):
        print(names.show([int(x) for x in prompt.split()]), "|")
        render(names, line)


if __name__ == "__main__":
    main()

"""Compare measured GCD procedures at exact prices on ordered reduced inputs."""

import argparse
import csv
from collections.abc import Iterator
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from typing import NamedTuple


class Run(NamedTuple):
    """One maximal execution with example arms, or the means."""

    costs: tuple[int | Fraction, ...]
    pair: str


Choices = dict[str, list[Run]]
Prices = list[Fraction]


def load(
    directory: Path, n: int, caps: tuple[int | None, ...], *, mean: bool
) -> Choices:
    """Apply the hard caps before comparing prices."""
    choices: Choices = {}
    with (directory / "totals.csv").open() as data:
        for row in csv.DictReader(data):
            if int(row["N"]) != n:
                continue
            if any(
                limit is not None and int(row[key]) > limit
                for key, limit in zip("RFC", caps, strict=True)
            ):
                continue
            name = row["algorithm"]
            choices[name] = []
            if mean:
                sums = tuple(
                    Fraction(int(row["sum" + key]), int(row["count"])) for key in "RFC"
                )
                choices[name].append(Run(sums, ""))
    if not mean:
        with (directory / "paths.csv").open() as data:
            for row in csv.DictReader(data):
                name = row["algorithm"]
                if int(row["N"]) == n and name in choices:
                    prices = tuple(int(row[k]) for k in "RFC")
                    choices[name].append(Run(prices, f"{row['left']},{row['right']}"))
    if not choices or not all(choices.values()):
        raise ValueError("no recorded procedures at this N with those caps")
    return choices


def ranked(choices: Choices, prices: Prices) -> list[tuple[Fraction, str, str]]:
    """Order eligible procedures by the price of their most expensive run."""

    def score(run: Run) -> Fraction:
        return sum((a * b for a, b in zip(run.costs, prices, strict=True)), Fraction(0))

    results: list[tuple[Fraction, str, str]] = []
    for name, options in choices.items():
        run = max(options, key=score)
        results.append((score(run), name, run.pair))
    return sorted(results)


def switches(
    choices: Choices, prices: Prices, axis: int
) -> Iterator[tuple[Fraction, str, str]]:
    """Find every change of winner, including ties at a single price."""
    prices = list(prices)
    prices[axis] = Fraction(0)
    lines = {
        (
            cost[axis],
            sum((a * b for a, b in zip(cost, prices, strict=True)), Fraction(0)),
        )
        for runs in choices.values()
        for cost, _ in runs
    }
    cuts = {Fraction(0)}
    for (a, b), (c, d) in combinations(lines, 2):
        if a != c:
            cut = Fraction(d - b, a - c)
            if cut > 0:
                cuts.add(cut)

    def winners(at: Fraction) -> str:
        prices[axis] = at
        table = ranked(choices, prices)
        return ", ".join(name for value, name, _ in table if value == table[0][0])

    ordered = sorted(cuts)
    last: str | None = None
    for low, high in zip(ordered, [*ordered[1:], ordered[-1] + 1], strict=True):
        at = winners(low)
        above = winners((low + high) / 2)
        if at != last or above != last:
            yield low, at, above
        last = above


def main() -> None:
    """Show measured winners at fixed prices or across one price range."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("N", type=int)
    parser.add_argument(
        "--dir", type=Path, default=Path(__file__).parent / "results/trends"
    )
    parser.add_argument(
        "--prices",
        nargs=3,
        type=Fraction,
        default=[Fraction(1)] * 3,
        metavar=("R", "F", "C"),
    )
    for field in ("reads", "decisions", "creations"):
        parser.add_argument("--" + field, type=int, help="hard cap on every scored run")
    parser.add_argument(
        "--mean", action="store_true", help="minimize mean instead of worst cost"
    )
    parser.add_argument(
        "--all", action="store_true", help="also display the other eligible procedures"
    )
    parser.add_argument(
        "--vary", choices=list("RFC"), help="vary one price over all nonnegative values"
    )
    args = parser.parse_args()
    if min(args.prices) < 0:
        parser.error("prices must be nonnegative")
    try:
        choices = load(
            args.dir,
            args.N,
            (args.reads, args.decisions, args.creations),
            mean=args.mean,
        )
    except ValueError as exc:
        parser.error(str(exc))
    print(
        "N =",
        args.N,
        "  mean" if args.mean else "  worst case",
        "among",
        len(choices),
        "recorded procedures",
    )
    if args.vary:
        for cut, at, above in switches(choices, args.prices, "RFC".index(args.vary)):
            print(f"{args.vary} price = {cut}   {at}    immediately above   {above}")
    else:
        table = ranked(choices, args.prices)
        for value, name, pair in table:
            if args.all or value == table[0][0]:
                print(name, value, f"  on arms {pair}" if pair else "")


if __name__ == "__main__":
    main()

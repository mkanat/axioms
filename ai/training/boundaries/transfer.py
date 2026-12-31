"""Use a proposed opening Collection as an origin for blind continuation."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import islice
from typing import TYPE_CHECKING, NamedTuple

from ai.training.boundaries.run import (
    EMPTY,
    OUT,
    SOURCE,
    STRIDE,
    Boundary,
    Positions,
    capitals,
    sample,
)
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Key = tuple[str, ...]
type Columns = dict[str, dict[Key, Counter[str]]]
FIRST, LAST = "\0first", "\0last"


class Context(NamedTuple):
    """Record only visible Masses adjacent to each proposed break."""

    keys: dict[str, Key]
    first: str
    last: str


def context(words: list[str], rule: Boundary) -> Context:
    """Take aligned triples before the first stop, using only the prefix."""
    prefix = [w.casefold() for w in words]
    edge = rule.find(prefix)
    start = rule.begin(prefix)
    case = capitals(words, start) if words else EMPTY
    aligned = tuple(prefix[edge.end : edge.end + 3]) if edge != EMPTY else ()
    keys = {
        "start": tuple(prefix[:3]),
        "end": tuple(prefix[-3:]),
        "fixed": tuple(prefix[start + 2 : start + 5]),
        "case": tuple(prefix[case.end : case.end + 3]),
        "edge": aligned,
        "move": aligned,
    }
    if edge == EMPTY:
        return Context(keys, "", "")
    return Context(keys, prefix[edge.start], prefix[edge.end - 1])


def trials(lines: Iterable[bytes], stop: str) -> Iterator[tuple[int, list[str], str]]:
    """Keep one trial per article containing a stop with an actual successor."""
    for i, line in enumerate(lines):
        words = line.decode().split()
        for j in range(len(words) - 1):
            if words[j].casefold() == stop:
                yield i, words[:j], words[j + 1].casefold()
                break


def observe(lines: Iterable[bytes], rule: Boundary, stop: str) -> Columns:
    """Record in one column what follows the stop for each shared triple."""
    columns: Columns = defaultdict(lambda: defaultdict[(Key, Counter[str])](Counter))
    for _, words, following in trials(lines, stop):
        columns["common"][()][following] += 1
        ctx = context(words, rule)
        for name, key in ctx.keys.items():
            if len(key) != 3:
                continue
            observed = following
            if name == "move":
                if following == ctx.first:
                    observed = FIRST
                elif following == ctx.last:
                    observed = LAST
            columns[name][key][observed] += 1
            if name in {"fixed", "case", "edge"}:
                columns[name + "+end"][(*key, *ctx.keys["end"])][following] += 1
    return columns


def project(counts: Counter[str], ctx: Context) -> Counter[str]:
    """Let a member of the new interval occupy the old one's next position."""
    if FIRST not in counts and LAST not in counts:
        return counts
    answers: Counter[str] = Counter()
    replacement = {FIRST: ctx.first, LAST: ctx.last}
    for literal, count in counts.items():
        answers[replacement.get(literal, literal)] += count
    return answers


def winners(
    ctx: Context, columns: Columns, fallback: str
) -> dict[str, tuple[str, int]]:
    """Use the most witnessed next Mass. Resolve ties by observation order."""
    results = {"common": (fallback, 1)}
    for name, key in ctx.keys.items():
        counts = columns[name].get(key)
        if not counts or counts.total() < 2:
            results[name] = fallback, 0
        else:
            if name == "move":
                counts = project(counts, ctx)
            results[name] = counts.most_common(1)[0][0], counts.total()
    for name in ("fixed", "case", "edge"):
        joint = name + "+end"
        counts = columns[joint].get((*ctx.keys[name], *ctx.keys["end"]))
        if counts and counts.total() >= 2:
            results[joint] = counts.most_common(1)[0][0], counts.total()
        else:
            choice = "end" if results["end"][1] else name
            results[joint] = results[choice][0], 0
    return results


def evaluate(split: str, offset: int, rule: Boundary, stop: str) -> None:
    """Predict from a prefix, even when the true title never occurs."""
    with (SOURCE / "train.txt").open("rb") as training:
        columns = observe(islice(training, offset, None, STRIDE), rule, stop)
    common = columns["common"][()]
    fallback = common.most_common(1)[0][0]
    print(
        "training trials",
        common.total(),
        rule.opener,
        sorted(rule.markers),
        stop,
        fallback,
    )
    stats: dict[str, Counter[str]] = defaultdict(Counter)
    movement: dict[Key, Counter[str]] = defaultdict(Counter)
    report = OUT / f"{split}-{offset}.transfer.tsv"
    with (
        (SOURCE / f"{split}.txt").open("rb") as leads,
        report.open("w", encoding="utf-8") as output,
    ):
        for row, words, target in trials(leads, stop):
            ctx = context(words, rule)
            guesses = winners(ctx, columns, fallback)
            if not stats:
                print("row", "target", *guesses, "prefix", sep="\t", file=output)
            group = movement[ctx.keys["edge"]]
            group["trials"] += 1
            if guesses["move"][0] != guesses["edge"][0]:
                group["changes"] += 1
                group["gains"] += guesses["move"][0] == target
                group["losses"] += guesses["edge"][0] == target
            for name, (guess, support) in guesses.items():
                reference = "edge+end" if "+" in name else "edge"
                hit = guesses[reference][0] == target
                totals = stats[name]
                totals["trials"] += 1
                totals["supported"] += support > 0
                totals["hit"] += guess == target
                totals["won"] += guess == target and not hit
                totals["lost"] += guess != target and hit
                totals["long"] += len(words) >= 8
                totals["long hit"] += len(words) >= 8 and guess == target
            print(
                row,
                target,
                *(answer for answer, _ in guesses.values()),
                " ".join(words),
                sep="\t",
                file=output,
            )
    print("method", *stats["edge"], sep="\t")
    for name, totals in stats.items():
        print(name, *totals.values(), sep="\t")
    # Exploratory check after scoring. Do the changes all come from one frame?
    key, group = max(movement.items(), key=lambda pair: pair[1]["changes"])
    print("Most changed", key, dict(group))


def main() -> None:
    """Repeat discovery and completion with disjoint training samples."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    index = Index(SOURCE / "index")
    for offset in (0, STRIDE // 2):
        table = Positions.observe(sample(index, offset))
        rule = Boundary.from_table(table)
        stop = table.last.most_common(1)[0][0]
        del table
        evaluate(args.split, offset, rule, stop)


if __name__ == "__main__":
    main()

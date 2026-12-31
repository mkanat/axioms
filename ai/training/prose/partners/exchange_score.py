"""Count assembled positions and verify which proposed sixes are new."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.run import query
from ai.training.prose.partners.evaluate import write_table
from ai.training.prose.partners.exchange import HEADER, RULES, substitute
from ai.training.prose.partners.outcomes import Counts, Paired, References
from ai.training.prose.partners.records import LEDGER, integers, panels

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.literal.audit import Words
    from ai.training.prose.partners.outcomes import Case

SIX = Struct("<6I")
CONTROLS = ("one", "transfer", "splice", "available", "first_k", "aligned")


class Swap(NamedTuple):
    """One shared donor with all the competing decisions at the first position."""

    case: Case
    answers: dict[str, Words]
    alternatives: int


def readings(base: Path, split: str) -> Iterator[Swap]:
    """Check the independent aligned ledger and assemble all control replies."""
    work = base / "prose" / "partners"
    refs = References(base, split)
    with (
        (work / f"{split}.swaps").open("rb") as stream,
        (work / f"{split}.exchange").open("rb") as ledger,
    ):
        for p in panels(work, split):
            if p.one.width != 1 or not p.votes["reciprocal"].column:
                continue
            data = HEADER.unpack(stream.read(HEADER.size))
            first = 1 + len(RULES)
            control = p.choice("one")
            transfer = p.choice("reciprocal")
            answers = {
                "one": control,
                "transfer": transfer,
                "splice": substitute(control[0], transfer),
            }
            for i, rule in enumerate(RULES):
                z = data[first + i]
                if bool(z) != bool(data[1 + i]):
                    raise ValueError("Missing exchange vote")
                if z:
                    if not refs.followers.has(p.x, z):
                        raise ValueError("Unseen replacement after x")
                    answers[rule] = substitute(z, transfer)
            reply = LEDGER.unpack(ledger.read(LEDGER.size))
            if data[0] != p.number or reply != (p.number, *answers["aligned"]):
                raise ValueError("Inconsistent transfer ledger")
            yield Swap(refs.recover(p), answers, data[1])
        if stream.read(1) or ledger.read(1):
            raise ValueError("Unmatched exchange votes")


def unobserved(base: Path, split: str, observations: list[Swap]) -> set[Words]:
    """Look for every proposed six anywhere in a single training paragraph."""
    work = base / "prose" / "partners"
    path = work / f"{split}.proposals"
    matches = work / f"{split}.matches"
    unique = sorted({w for s in observations for w in s.answers.values() if w[-1]})
    if not unique:
        return set()
    with path.open("wb") as out:
        for words in unique:
            out.write(SIX.pack(*words))
    query(path, matches, base)
    return {w for w, p in zip(unique, integers(matches), strict=True) if not p}


def run(base: Path, split: str) -> None:
    """Score fixed donors separately for each eligibility rule."""
    work = base / "prose" / "partners"
    observations = list(readings(base, split))
    novel = unobserved(base, split, observations)
    counts: dict[str, Counts] = defaultdict(Counts)
    pairs: dict[tuple[int | str, ...], Paired] = defaultdict(Paired)
    generated: dict[str, int] = defaultdict(int)
    proposed: dict[str, int] = defaultdict(int)
    hits: dict[str, int] = defaultdict(int)
    for t, replies, alternatives in observations:
        for rule, w in replies.items():
            counts[rule].add(t, w, 0, 0)
            generated[rule] += bool(w[-1])
            if w in novel:
                if rule in {"one", "transfer"} or (t.six_seen and w == t.words):
                    raise ValueError("Conflicting training witness for six")
                proposed[rule] += 1
                hits[rule] += w == t.words
            controls = (*CONTROLS, "next") if rule == "both" else CONTROLS
            for control in controls:
                if rule != control:
                    pairs[(rule, control, "all")].add(t, replies[control], w)
                    if alternatives > 1:
                        pairs[(rule, control, "alternatives")].add(
                            t, replies[control], w
                        )
                    if t.clear:
                        pairs[(rule, control, "clear")].add(t, replies[control], w)
    write_table(work / f"{split}.swap-pairs.tsv", "rule control scope", pairs)
    with (work / f"{split}.swaps.tsv").open("w", encoding="ascii", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "rule",
                "n",
                "first",
                "n2",
                "two",
                "n3",
                "three",
                "n6",
                "unseen6",
                "six",
                "full",
                "issued6",
                "new6",
                "recovered_new",
            ]
        )
        for name, c in sorted(counts.items()):
            writer.writerow(
                [
                    name,
                    c.n,
                    c.first,
                    c.n2,
                    c.two,
                    c.n3,
                    c.three,
                    c.n6,
                    c.n6 - c.seen6,
                    c.six,
                    c.full,
                    generated[name],
                    proposed[name],
                    hits[name],
                ]
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)

"""Post-test checks for repeated owners, inputs and components."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.allpairs.expansions.discover import DATA, OUT
from ai.training.allpairs.expansions.run import apply, choose, families

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.allpairs.expansions.discover import Words


class Link(NamedTuple):
    """One reference with owner metadata."""

    phrase: str
    unit: str
    component: str
    owners: tuple[str, str]


def links() -> Iterator[tuple[str, Link]]:
    """Recover the membership of each eligible exchange."""

    def read(name: str) -> list[str]:
        return (DATA / f"test.{name}").read_text().splitlines()

    records = dict(
        zip(
            read("ids"),
            zip(read("txt"), read("groups"), read("owners"), strict=True),
            strict=True,
        )
    )
    for line in read("links"):
        a, b, d, n = line.split()
        if d == "0" and int(n) < 2:
            continue
        text, group, u = records[a]
        other, _, v = records[b]
        x, y = sorted(
            (text.casefold().split(), other.casefold().split()), key=len, reverse=True
        )
        while x and y and x[0] == y[0]:
            del x[0], y[0]
        while x and y and x[-1] == y[-1]:
            x.pop()
            y.pop()
        if (
            len(x) in {2, 3}
            and len(y) == 1
            and y[0] not in x
            and all(w[0].isalpha() for w in x + y)
        ):
            yield (
                "direct" if d == "1" else "indirect",
                Link(" ".join(x), y[0], group, (u, v)),
            )


def summary(name: str, part: list[Link]) -> None:
    """Count links, inputs and owners."""
    owners = Counter(owner for r in part for owner in sorted(set(r.owners)))
    print(
        name,
        len(part),
        len({r[:2] for r in part}),
        len({r.phrase for r in part}),
        len({r.component for r in part}),
        len(owners.keys() - {r"\N"}),
        owners["CK"],
        owners.most_common(3),
    )


def reduced() -> tuple[dict[Words, Counter[str]], Counter[str]]:
    """Read observations collected without CK."""
    direct: dict[Words, Counter[str]] = defaultdict(Counter)
    uses: Counter[str] = Counter()
    with (OUT / "without.tsv").open() as stream:
        for line in stream:
            phrase, word, count = line.split("\t")
            direct[tuple(phrase.split())][word] = int(count)
    with (OUT / "uses.tsv").open() as stream:
        for line in stream:
            w, n = line.split("\t")
            uses[w] = int(n)
    return direct, uses


def main() -> None:
    """Keep the same novelty test even when removing an owner."""
    direct, uses = reduced()
    table = families(direct)
    with (OUT / "test.tsv").open() as stream:
        trace = {
            (r["channel"], r["phrase"], r["target"]): r
            for r in csv.DictReader(stream, delimiter="\t")
        }
    for channel in ["direct", "indirect"]:
        part = [r for c, r in links() if c == channel]
        if Counter(r[:2] for r in part) != {
            (x, y): int(t["rows"]) for (c, x, y), t in trace.items() if c == channel
        }:
            raise ValueError("Mismatch with frozen references")
        novel = [r for r in part if trace[(channel, r.phrase, r.unit)]["raw"] == "0"]
        success = [
            r for r in novel if trace[(channel, r.phrase, r.unit)]["family"] == r.unit
        ]
        summary(channel, part)
        summary("novel", novel)
        summary("success", success)
        for section in [part, novel]:
            counts: Counter[str] = Counter()
            for x, y in {r[:2] for r in section if "CK" not in r.owners}:
                p = tuple(x.split())
                first = choose(direct.get(p, Counter()), uses)
                votes: Counter[str] = Counter()
                for proposal in apply(p, table, uses):
                    votes[proposal.output] = max(votes[proposal.output], proposal.count)
                best = choose(votes, uses) or first
                original = trace[(channel, x, y)]["family"]
                counts.update(
                    total=1,
                    original=int(original == y),
                    first=int(first == y),
                    best=int(best == y),
                    gain=int(best == y != original),
                    loss=int(original == y != best),
                )
            print("without", counts)


if __name__ == "__main__":
    main()

"""Match exchanges for a second reading, holding endpoint frequencies closer."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.opposition.construct import observations, proposals
from ai.training.opposition.run import DATA, HERE, probes
from ai.training.opposition.swaps import exchange, sentences

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.opposition.run import Triple

PAIR = ("and", "or")
GROUPS = ("same", "reverse", "both")
OUT = DATA / "opposition"


@dataclass(frozen=True)
class Swap:
    """One proposed exchange, the source article, and its evidence group."""

    doc: str
    words: Triple
    group: str
    tag: str
    original: str
    edited: str

    def order(self, purpose: str) -> bytes:
        """Use distinct orders for selection and for each reader."""
        return sha256(f"{purpose}/{self.tag}".encode()).digest()

    def identifier(self) -> str:
        """Identify the exact text of the original and edited sentences."""
        return sha256(f"{self.original}\t{self.edited}".encode()).hexdigest()[:16]


def candidates() -> dict[Triple, str]:
    """Use the previously discovered midpoints and include proposed-order controls."""
    groups = probes()
    excluded = {w for k in ("opposite", "replication") for q in groups[k] for w in q}
    seen, held = observations(set(PAIR), excluded)
    return {
        (x, m, y): status
        for (y, m, x), status, matched in proposals(PAIR, seen)
        if matched and (y, m, x) not in held
    }


def band(n: int) -> int:
    """Group frequencies in 1-3, 4-15, 16-63, and so on."""
    return (n.bit_length() - 1) // 2


def match(items: Iterable[Swap], frequency: Counter[str]) -> list[Swap]:
    """Use one item per article and equal group sizes inside each stratum."""
    strata: dict[tuple[str, int, int], dict[str, list[Swap]]] = {}
    used: set[str] = set()
    for item in sorted(items, key=lambda t: t.order("select")):
        if item.doc in used:
            continue
        used.add(item.doc)
        x, m, y = item.words
        key = m, band(frequency[x]), band(frequency[y])
        strata.setdefault(key, {}).setdefault(item.group, []).append(item)
    selected: list[Swap] = []
    for groups in strata.values():
        count = min(len(groups.get(g, [])) for g in GROUPS)
        if not count:
            continue
        for name in GROUPS:
            selected.extend(groups[name][:count])
    return selected


def sample(targets: dict[Triple, str], previous: set[str]) -> list[Swap]:
    """Exclude previous articles, short words and immediate repetitions."""
    excluded: set[str] = set()
    old: set[str] = set()
    items: list[Swap] = []
    frequency: Counter[str] = Counter()
    for doc, key, row, j in sentences(targets, frequency):
        tag, original, edited = exchange(key, row, j)
        if tag in previous:
            old.add(tag)
            excluded.add(doc)
        x, _, y = key
        if min(len(x), len(y)) < 3 or row[j - 1] == y or row[j + 3] == x:
            continue
        items.append(Swap(doc, key, targets[key], tag, original, edited))
    if old != previous:
        raise ValueError("Missing examples from the earlier panel")
    return match((t for t in items if t.doc not in excluded), frequency)


def sheets(panel: list[Swap]) -> None:
    """Use fresh sequential identifiers in a different order for each reader."""
    OUT.mkdir(exist_ok=True, parents=True)
    for name in ("a", "b"):
        entries = sorted(panel, key=lambda t: t.order(f"read-{name}"))
        path = OUT / f"matched-{name}.tsv"
        with path.open("w", encoding="utf-8") as sheet:
            for i, item in enumerate(entries, 1):
                print(i, item.original, item.edited, sep="\t", file=sheet)


def report(panel: list[Swap]) -> None:
    """Check both judgments against the reconstructed sentences before scoring."""
    ratings: dict[str, str] = {}
    for line in (HERE / "matched.tsv").read_text(encoding="utf-8").splitlines():
        tag, a, b = line.split()
        if tag in ratings or {a, b} - {"+", "!", "-", "?"}:
            raise ValueError("Repeated item or invalid judgment")
        ratings[tag] = a + b
    if len(ratings) != len(panel) or ratings.keys() != {t.identifier() for t in panel}:
        raise ValueError("Judgments differ from the matched panel")
    print("Distinct articles", len({t.doc for t in panel}))
    for midpoint in (*PAIR, "all"):
        for group in GROUPS:
            judged = [
                ratings[t.identifier()]
                for t in panel
                if t.group == group and midpoint in {"all", t.words[1]}
            ]
            counts = Counter(judged)
            print(
                midpoint,
                group,
                len(judged),
                "both accepted",
                counts["++"],
                "accepted separately",
                [sum(r[i] == "+" for r in judged) for i in (0, 1)],
                "agreed",
                sum(a == b for a, b in judged),
                dict(sorted(counts.items())),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sheets",
        action="store_true",
        help="Write the two anonymous sets of example sentences.",
    )
    args = parser.parse_args()
    prior = {line.split()[0] for line in (HERE / "swaps.tsv").read_text().splitlines()}
    panel = sample(candidates(), prior)
    print("Matched counts", Counter((s.words[1], s.group) for s in panel))
    if args.sheets:
        sheets(panel)
    else:
        report(panel)

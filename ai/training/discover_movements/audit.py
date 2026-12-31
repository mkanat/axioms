"""Describe the labels beside the most frequent movements and other exchanges."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import batched
from typing import TYPE_CHECKING

from ai.training.discover_movements.discovery import observe
from ai.training.discover_movements.mine import DATA, OUT, read, signatures
from ai.training.discover_movements.prefix import Prefix
from ai.training.discover_movements.replay import information
from ai.training.discover_movements.requests import tasks
from ai.training.discover_movements.write import Writer

if TYPE_CHECKING:
    from ai.training.discover_movements.mine import Order, Pattern


def changes(part: str) -> None:
    """Count both ordinary change of final mark and reordered pairs."""
    records = signatures(DATA / f"{part}.txt")
    rows = {w for chunk in records.values() for _, w in chunk}
    print(part, "eligible", len(rows))
    bodies = {x[:-1] for x in rows if x[-1] == "."}
    echoes = {x[:-1] for x in rows if x[-1] == "?"}
    print("period", len(bodies), "question", len(echoes), "both", len(bodies & echoes))


def audit(part: str) -> None:
    """Check the link rate and insertion inventory without using either as input."""
    ids, _, linked = information(part)
    n: Counter[Order] = Counter()
    supported: Counter[Order] = Counter()
    inserts: dict[tuple[Pattern, Pattern], Counter[str]] = defaultdict(Counter)
    kinds: Counter[str] = Counter()
    seen = set()
    for i, j, m in read(DATA / f"{part}.txt", OUT / f"{part}.tsv"):
        key = tuple(sorted((ids[i], ids[j])))
        if key in seen:
            raise ValueError("Multiple alignments for one pair")
        seen.add(key)
        r = m.canonical().order
        n[r] += 1
        supported[r] += key in linked
        if r.remove and r.add:
            kinds["exchange"] += 1
        elif r.remove or r.add:
            kinds["add"] += 1
            s = r.inverse() if r.remove else r
            inserts[(s.before, s.after)][s.add] += 1
        else:
            kinds["same"] += 1
    print(part, n.total(), dict(kinds), "linked", supported.total())
    for movement, count in n.most_common(28):
        print(movement.show(), count, supported[movement])
    for (before, after), counts in sorted(
        inserts.items(), key=lambda item: -item[1].total()
    )[:8]:
        print(
            "insertion",
            before,
            after,
            counts.total(),
            len(counts),
            counts.most_common(8),
        )


def authored() -> None:
    """Trace the reader's choices and check whether any Mass is repeated."""
    moves, train = observe()
    records = train["insert"]
    writer = Writer(moves["insert"].rule, records)
    prefix = Prefix(records)
    print("D", Counter(m.pieces[-1] for m in records).most_common(5))
    counts: Counter[str] = Counter()
    for pair in batched(tasks(), 2):
        repeat = all(len(t.source) != len(set(t.source)) for t in pair)
        counts["repeated pairs"] += repeat
        results = []
        for t in pair:
            full = writer.write(t.source)
            part = writer.write(t.source, t.prefix)
            cuts = prefix.divide(t.prefix)
            x = prefix.next(cuts)
            if t.pair in {4, 6, 32}:
                print(t.label(), t.source, full.rows()[1] if full else (), cuts, x)
                print(t.pieces[0][-1], prefix.table.get((1, t.pieces[0][-1])))
            results.append(
                (
                    full is not None and full.rows()[1] == t.full,
                    part is not None and part.rows()[1] == t.full,
                    x == t.answer,
                )
            )
        if repeat:
            counts["all three"] += all(all(outcome) for outcome in results)
            for name, hit in zip(
                ("full", "open", "next"), zip(*results, strict=True), strict=True
            ):
                counts[name] += all(hit)
    print("repeat", dict(counts))


if __name__ == "__main__":
    for name in ("train", "dev", "test"):
        changes(name)
        audit(name)
    authored()

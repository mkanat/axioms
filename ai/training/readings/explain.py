"""Reproduce two post-test examples and diagnostics from already sealed choices."""

from __future__ import annotations

from collections import defaultdict
from statistics import fmean

from ai.training.corpus.articles.prepare import DEST
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.readings import audit, choose, score, writing
from ai.training.readings.corpus import OUT


def proposals(prefix: str, number: int) -> list[str]:
    """Recover the prefix-only shared-support proposal for each use if pairing is unique."""
    with (OUT / f"{prefix}.partners").open(encoding="ascii") as f:
        mask = next(int(s.split()[4]) for s in f if s.startswith(f"{number} left "))
    if mask.bit_count() != 1:
        return []
    top = []
    with (OUT / f"{prefix}.next").open(encoding="ascii") as f:
        for line in f:
            if line.startswith(f"{number} left "):
                _, _, u, rule, j, *values = line.split()
                if rule == "reciprocal" and (int(u) ^ int(j)) == mask.bit_length():
                    top.append(int(values[0]) if values else 0)
    with (OUT / "words").open(encoding="utf-8") as f:
        words = {i: word.rstrip() for i, word in enumerate(f) if i in top}
    return [words[i] for i in top]


def training_titles(ledger: list[score.Key]) -> set[int]:
    """Find source title reuse by a different page ID as a final scoring check."""
    wanted: dict[str, set[int]] = defaultdict(set)
    with Paragraphs("test") as text:
        for k, item in enumerate(ledger):
            for r in item.refs:
                wanted[text.by_row(r.row).title].add(k)
    repeated: set[int] = set()
    with (DEST / "train.pages").open(encoding="utf-8") as f:
        for raw in f:
            title = raw.removesuffix("\n").split("\t", 3)[3]
            if title in wanted:
                repeated.update(wanted[title])
    return repeated


def coincidences(prefix: str) -> None:
    """Count distinct training sites supporting multiple uses of the same W."""
    ledger = list(score.keys(OUT, prefix))
    repeated = training_titles(ledger)
    unseen = []
    ratings = audit.answers(OUT, prefix)
    examples: set[bool] = set()
    by: dict[str, list[float]] = defaultdict(list)
    for j, (view, uses, e) in enumerate(choose.read(OUT, prefix)):
        if view != "both" or e.shared or e.nonempty != 15:
            continue
        k = j // 3
        item = ledger[k]
        counts = e.counts["near"]
        n = sum(c for mask, c in enumerate(counts) if mask.bit_count() >= 2)
        group = next(
            s
            for s, b in (
                ("0", 0),
                ("1", 1),
                ("2-9", 9),
                ("10-99", 99),
                ("100+", sum(counts)),
            )
            if n <= b
        )
        scores = choose.place(counts)
        result = score.credit(item.answer, scores)
        by[group].append(result.assignment)
        if k not in repeated:
            unseen.append(result.assignment)
        correct = bool(result.assignment)
        if result.tied or correct in examples or k not in ratings:
            continue
        if any(v != item.answer or confidence != 2 for v, confidence in ratings[k]):
            continue
        examples.add(correct)
        print(
            "Test quartet", k, item.word, item.frequency, "prediction correct", correct
        )
        for r, cues in zip(item.refs, choose.inventory(uses), strict=True):
            print("page", r.page, "destination", r.label, cues)
        print("Marginals and intersections", choose.totals(counts))
        print("Pair scores", *scores)
        print(
            "Unique prefix proposals",
            proposals(prefix, k),
            "actual",
            [w[7] for w in item.words],
        )
    for name, values in by.items():
        print("Shared sites", name, len(values), score.estimate(values))
    print(
        "Repeated titles",
        len(repeated),
        "disjoint after removing",
        len(unseen),
        score.estimate(unseen),
    )


def succeeding(prefix: str) -> None:
    """Split the open predictions by actual successor agreement after evaluation."""
    by: dict[tuple[str, bool], list[dict[str, writing.Hit]]] = defaultdict(list)
    for panel in writing.panels(OUT, prefix, linked=True):
        for row in panel.results:
            by[(panel.view, bool(row["agree.true"].one))].append(row)
    for (view, same), rows in sorted(by.items()):
        print(view, "actual agreement", same, "positions", len(rows))
        for m in (
            "pool",
            "solo",
            "reciprocal.true",
            "reciprocal.wrong",
            "reciprocal.near",
            "focused",
        ):
            print(m, f"{100 * fmean(r[m].one for r in rows):.2f}")


def copies(prefix: str, *, linked: bool) -> None:
    """Reopen full-window copy flags solely to diagnose the saved lists."""
    flags = [
        (e.match7, e.match13) for v, _, e in choose.read(OUT, prefix) if v == "both"
    ]
    by: dict[tuple[str, int, str], list[float]] = defaultdict(list)
    for j, p in enumerate(writing.panels(OUT, prefix, linked=linked)):
        for size, mask in zip((7, 13), flags[j // 2], strict=True):
            if mask:
                continue
            for name in ("run", "focused", "solo", "reciprocal.near", "combined.near"):
                by[(p.view, size, name)].append(fmean(h[name].one for h in p.results))
    for key, values in sorted(by.items()):
        print(prefix, "no copy", *key, len(values), score.estimate(values))


if __name__ == "__main__":
    coincidences("test.0")
    succeeding("test.0")
    copies("test.0", linked=True)
    copies("test.0.prose", linked=False)

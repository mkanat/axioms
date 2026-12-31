"""Compare origins with exactly the same number of additional training rows."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.name_endings.after_name import External, Votes, prompts
from ai.training.name_endings.forms import OUT, SOURCE, read
from ai.training.name_endings.gaps import load
from ai.training.name_endings.run import WIDTH, cues, draw
from ai.training.name_endings.successor import references

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.name_endings.after_name import Other, Query
    from ai.training.name_endings.gaps import Span

RULES = ("head", "last", "whole", "head_local", "restored", "whole_local")


def equal(rows: tuple[list[Other], ...]) -> tuple[Votes, ...]:
    """Sample in training order using the minimum number for this spelling."""
    n = min(map(len, rows))
    if n < 2:
        return ()
    return tuple(
        Votes([values[j] for j in draw(range(len(values)), n)]) for values in rows
    )


def estimates(index: Index, votes: tuple[Votes, ...], query: Query, name: Span) -> str:
    """Align on the first, last or all predicted words."""
    base = [v.modal[0] for v in votes]
    local = []
    for j, vote in enumerate(votes):
        earlier = query.earlier + name[:-1] if j == 1 else query.earlier
        local.append(vote.predict(earlier[-WIDTH:][::-1], cues(index, earlier)))
    return "\t".join(map(str, [*base, *local]))


def write(index: Index, forms: Sequence[int], split: str, cap: int) -> None:
    """Use just the prefixes and previously inferred names with added words."""
    groups: dict[int, dict[Span, list[Query]]] = defaultdict(dict)
    output = []
    for name, query in prompts(index, split, cap):
        output.append("")
        if len(name) > 1:
            groups[name[0]].setdefault(name, []).append(query)
    data = External(index, forms, load(index, OUT, 16), cap)
    for n, (head, cases) in enumerate(groups.items(), 1):
        data.exclude(head)
        first = data.rows((head,), infer_end=True)
        for name, cases_for_name in cases.items():
            votes = equal((first, data.rows(name[-1:]), data.rows(name)))
            if votes:
                for case in cases_for_name:
                    output[case.key] = estimates(index, votes, case, name)
        if n % 1000 == 0:
            print(n, len(groups), flush=True)
    (OUT / f"{split}-{cap}.equal").write_text(
        "\n".join(output) + "\n", encoding="utf-8"
    )


def crossed(groups: dict[Span, list[tuple[int, list[int]]]]) -> None:
    """Exchange earlier contexts between uses of the very same correct name."""
    totals = Counter[str]()
    expected: dict[str, float] = defaultdict(float)
    retained = 0
    for records in groups.values():
        labels = Counter(truth for truth, _ in records)
        if len(labels) < 2:
            continue
        retained += 1
        totals["n"] += len(records)
        for truth, choices in records:
            for method, choice in zip(RULES, choices, strict=True):
                totals[method] += truth == choice
                expected[method] += labels[choice] / len(records)
    print("matched names", retained, totals["n"])
    for method in RULES:
        print(method, totals[method], round(expected[method], 2))


def score(index: Index, split: str, cap: int) -> None:
    """Check all eligible occurrences of correctly proposed longer names."""
    path = OUT / f"{split}-{cap}.equal"
    print("Predictions", sha256(path.read_bytes()).hexdigest())
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    groups: dict[Span, list[tuple[int, list[int]]]] = defaultdict(list)
    with path.open(encoding="utf-8") as lines:
        for row, (name, _), key in zip(
            lines, prompts(index, split, cap), references(index, split), strict=True
        ):
            if (
                not row.strip()
                or key.group != "mention"
                or name != tuple(index.encode(key.title))
            ):
                continue
            values = list(map(int, row.split()))
            target = key.following[len(name) - 1]
            groups[name].append((target, values))
            for group in ("all", key.kind):
                counts[group]["n"] += 1
                for method, choice in zip(RULES, values, strict=True):
                    counts[group][method] += choice == target
    print("group n", *RULES)
    for label, c in sorted(counts.items()):
        print(label, c["n"], *(c[m] for m in RULES))
    crossed(groups)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--limit", type=int, default=2048)
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    book = Index(SOURCE / "index")
    if args.score:
        score(book, args.split, args.limit)
    else:
        with read(OUT / "forms") as mask:
            write(book, memoryview(mask), args.split, args.limit)

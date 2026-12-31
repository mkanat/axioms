"""Recreate the anonymous excerpts and inspect agreement on Meaning."""

from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.case_senses.observe import OUT, WIKI, overlap

if TYPE_CHECKING:
    from ai.training.case_senses.observe import Use, Word


class Question(NamedTuple):
    """Keep group labels separate from the displayed text."""

    root: str
    group: str
    kind: str
    row: str
    strict: bool


def snippets(
    pairs: list[tuple[str, str]], words: dict[str, Word]
) -> dict[str, Question]:
    """Retrieve eleven neighbors per side, stopping at paragraph boundaries."""
    uses = [
        u
        for p in pairs
        for x in p
        for group in (
            words[x].lower,
            words[x].upper,
            words[x].test_lower,
            words[x].test_upper,
        )
        for u in group
    ]
    rows = {u.row for u in uses}
    with (WIKI / "train.txt").open(encoding="utf-8") as stream:
        text = {i: line.split() for i, line in enumerate(stream) if i in rows}

    def context(use: Use) -> tuple[int, str]:
        i = use.index
        return min(i, 3), " ".join(text[use.row][max(0, i - 3) : i + 4]).casefold()

    counts = Counter(map(context, uses))

    def strict(use: Use) -> bool:
        i = use.index
        line = text[use.row]
        return (
            i >= 2
            and i + 2 < len(line)
            and counts[context(use)] == 1
            and all(x.isalpha() and x.islower() for x in (line[i - 2], line[i + 2]))
        )

    def excerpt(use: Use) -> str:
        i = use.index
        line = text[use.row]
        return " ".join(
            [*line[max(i - 11, 0) : i], "[" + line[i] + "]", *line[i + 1 : i + 12]]
        ).casefold()

    output: dict[str, Question] = {}
    for p in pairs:
        for category, x in zip(("high", "low"), p, strict=True):
            a, b = words[x].test_lower, words[x].test_upper
            for kind, u, v in (
                ("lower", a[0], a[1]),
                ("upper", b[0], b[1]),
                ("mixed", a[2], b[2]),
                ("mixed", b[3], a[3]),
            ):
                row = excerpt(u) + "\t" + excerpt(v)
                key = sha256(row.encode()).hexdigest()[:12]
                if key in output:
                    raise ValueError("Duplicate display")
                output[key] = Question(x, category, kind, row, strict(u) and strict(v))
    return output


def report(words: dict[str, Word], pairs: list[tuple[str, str]], name: str) -> None:
    """Check archived response IDs and compare the two kinds of separation."""
    questions = snippets(pairs, words)
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / f"{name}.tsv").write_text(
        "".join(f"{k}\t{questions[k].row}\n" for k in sorted(questions)),
        encoding="utf-8",
    )
    (OUT / f"{name}-key.tsv").write_text(
        "".join(
            f"{h}\t{q.root}\t{q.group}\t{q.kind}\t{int(q.strict)}\n"
            for h, q in sorted(questions.items())
        ),
        encoding="utf-8",
    )
    ranked = sorted(
        {q.root for q in questions.values()}, key=lambda x: (overlap(words[x]), x)
    )
    least = set(ranked[: len(ranked) // 2])
    labels = (
        Path(__file__).with_name(f"{name}.tsv").read_text(encoding="utf-8").splitlines()
    )
    detail: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    used: Counter[str] = Counter()
    for key, line in zip(sorted(questions), labels, strict=True):
        h, a, b = line.split("\t")
        if h != key or {a, b} - {"S", "D", "U"}:
            raise ValueError(f"Inconsistent responses for {key}")
        q = questions[key]
        used[a + b] += 1
        answer = a if a == b else "disagree"
        detail[(q.group, q.kind)][answer] += 1
        group = "least" if q.root in least else "most"
        detail[(group, q.kind)][answer] += 1
        condition = "mixed" if q.kind == "mixed" else "same"
        detail[("all", condition)][answer] += 1
        if q.strict:
            detail[("strict", condition)][answer] += 1
    print(name, used)
    for k, v in sorted(detail.items()):
        print(*k, dict(v))

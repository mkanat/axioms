"""Check for reuse hidden by punctuation and for earlier joint paragraph use."""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
from statistics import mean
from typing import TYPE_CHECKING

from ai.training.beyond.run import Writer, occurrences
from ai.training.beyond.score import rows
from ai.training.beyond.study import PANELS
from ai.training.completion.index import ROOT

if TYPE_CHECKING:
    from ai.training.beyond.run import Words
    from ai.training.beyond.score import Rows
    from ai.training.completion.index import Index

type Halves = tuple[Words, Words]


def lexical(
    table: Index,
    link: int,
    targets: set[Halves],
    *,
    copies: dict[Halves, int] | None = None,
) -> dict[Halves, int]:
    """Find the longest copied run after removing all punctuation-only tokens.

    Each side together with the link is known to occur. Every longer run must
    therefore include the word on each side of this particular link. Search
    every occurrence of the link, extending exact matches in both directions.
    """
    keep = bytearray(any(c.isalnum() for c in w) for w in table.words)
    t = table.text
    lookup: dict[tuple[int, int], list[Halves]] = defaultdict(list)
    result: dict[Halves, int] = {}
    for a, b in sorted(targets):
        lookup[(a[-1], b[0])].append((a, b))
        result[(a, b)] = 1 + max(len(a), len(b))

    def extend(p: int, side: Words, step: int) -> int:
        for n, v in enumerate(side):
            p += step
            while t[p] and not keep[t[p]]:
                p += step
            if t[p] != v:
                return n
        return len(side)

    for pos in table.witnesses((link,), 1):
        left = pos - 1
        while t[left] and not keep[t[left]]:
            left -= 1
        right = pos + 1
        while t[right] and not keep[t[right]]:
            right += 1
        for a, b in lookup.get((t[left], t[right]), ()):
            before = extend(left, a[-2::-1], -1)
            after = extend(right, b[1:], 1)
            result[(a, b)] = max(result[(a, b)], 3 + before + after)
            if copies is not None and 3 + before + after == len(a) + len(b) + 1:
                copies.setdefault((a, b), pos)
    return result


def same_row(table: Index, targets: set[Halves]) -> set[Halves]:
    """Check whether both entire pieces appeared in order in any one paragraph."""

    @lru_cache(maxsize=256)
    def starts(part: Words) -> dict[int, int]:
        positions: dict[int, int] = {}
        for p in occurrences(table, part):
            row = table.row(p)
            positions[row] = min(positions.get(row, p), p)
        return positions

    found: set[Halves] = set()
    for a, b in sorted(targets):
        left = starts(a)
        for p in occurrences(table, b):
            if left.get(table.row(p), p) + len(a) <= p:
                found.add((a, b))
                break
    return found


def reference() -> None:
    """Compare with actual next tokens only after the attempts have been written."""
    natural = rows("test")
    source = (ROOT / "pg19" / "test.txt").read_text(encoding="utf-8").splitlines()
    for method, records in natural.items():
        counts: Counter[str] = Counter()
        for record in records:
            raw = source[int(record.case.split("/")[1])]
            expected = raw.casefold().split()
            prompt = record.prompt.casefold().split()
            if expected[: len(prompt)] != prompt:
                raise ValueError("Opening does not match its held-out row")
            answer = expected[len(prompt) :]
            guess = (record.first + " " + record.second).split()
            for k in (1, 3, 9):
                if len(answer) >= k:
                    counts[f"n{k}"] += 1
                    counts[f"hits{k}"] += answer[:k] == guess[:k]
        print(method, "natural", dict(counts))


def audit(writer: Writer, rows_by_group: Rows) -> None:
    """Measure punctuation-free reuse and separate uses, including controls."""
    table = writer.table
    groups: dict[str, list[Halves]] = defaultdict(list)
    separate: Counter[str] = Counter()
    for group, records in rows_by_group.items():
        for record in records:
            if not record.second:
                continue
            for text, trail in zip(
                (record.first, record.second), record.sites.split("/"), strict=True
            ):
                words = tuple(table.encode(text.split()[:-1]))
                k = words.index(writer.comma)
                halves = words[:k], words[k + 2 :]
                groups[group].append(halves)
                p, q, _, _ = map(int, trail.split(","))
                separate[group] += sum(
                    bool(writer.separate(z, site))
                    for z, site in zip(halves, (p, q), strict=True)
                )
    report(writer, groups, separate)


def report(
    writer: Writer, groups: dict[str, list[Halves]], separate: Counter[str]
) -> None:
    """Run the audit on distinct sentences, then weight them by actual use."""
    targets = {pair for group in groups.values() for pair in group}
    print(len(targets), "distinct sentences", flush=True)
    joint = same_row(writer.table, targets)
    print(len(joint), "with both pieces in one training paragraph", flush=True)
    copies: dict[Halves, int] = {}
    runs = lexical(writer.table, writer.link, targets, copies=copies)
    for (a, b), pos in sorted(copies.items()):
        print(
            "intact lexical copy at connector",
            pos,
            writer.display((*a, writer.comma, writer.link, *b)),
        )
    for method, group in [*groups.items(), ("distinct", sorted(targets))]:
        reuse = [runs[(a, b)] / (len(a) + len(b) + 1) for a, b in group]
        print(
            method,
            len(group),
            "same row",
            sum(z in joint for z in group),
            "mean",
            f"{mean(reuse):.2%}",
            ">75%",
            sum(r > 0.75 for r in reuse),
            "entire",
            reuse.count(1),
        )
        if method in groups:
            second = group[1::2]
            distinctive = sum(len(writer.distinctive(a + b)) for a, b in second)
            print(
                "separate", separate[method], "distinctive in sentence two", distinctive
            )


def main() -> None:
    """Report reuse on the original panels and the exploratory lead panel."""
    writer = Writer.open()
    table = writer.table
    groups: Rows = defaultdict(list)
    for panel in PANELS:
        selected = rows(panel)
        visible = [tuple(table.encode(r.prompt.split()[:-1])) for r in selected["hold"]]
        print(
            panel,
            "openings found",
            sum(map(table.contains, visible)),
            "without any candidate origin",
            sum(not writer.origins(words) for words in visible),
            flush=True,
        )
        for method in ("hold", "move", "repeat", "position", "length"):
            group = "lead-" + method if panel == "lead" else method
            groups[group].extend(selected[method])
    audit(writer, groups)
    reference()


if __name__ == "__main__":
    main()

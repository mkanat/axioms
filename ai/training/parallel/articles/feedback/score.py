"""Evaluate the earlier-row feedback study only after all continuations are written."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.articles.adapt import lexical
from ai.training.parallel.articles.answers import Screening, authors
from ai.training.parallel.articles.evaluate import Pair
from ai.training.parallel.articles.feedback.revisit import RULES, WORK, records
from ai.training.parallel.articles.forecast import folded
from ai.training.parallel.articles.history.run import panels
from ai.training.parallel.articles.origins import LIMIT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.answers import Author
    from ai.training.parallel.articles.feedback.revisit import Output

PAIRS = (
    ("whole_again", "whole"),
    ("one_again", "one"),
    ("six_again", "six"),
    ("one_again", "initial_pool"),
    ("two_one", "whole"),
    ("two_six", "whole"),
    ("one", "whole"),
    ("six", "whole"),
    ("one_again", "whole"),
    ("six_again", "whole"),
)


@lru_cache(maxsize=8192)
def repeated(text: Row) -> bool:
    """Check for adjacent repeated blocks of three to twelve alphabetic symbols."""
    words = lexical(text)
    return any(
        words[i : i + k] == words[i + k : i + 2 * k]
        for k in range(3, min(12, len(words) // 2) + 1)
        for i in range(len(words) - 2 * k + 1)
    )


class Example(NamedTuple):
    """Group the paired comparisons and diagnostic measures for one request."""

    record: Author
    out: Output
    reference: Row
    emitted: dict[str, Row]
    properties: dict[str, Counter[str]]

    @classmethod
    def construct(cls, record: Author, out: Output) -> Example:
        """Compare the written words only after decoding all plans."""
        expected = folded(record.whole())
        terms = {key: folded(run.answer) for key, run in out.runs.items()}
        details = {}
        for key, text in terms.items():
            run = out.runs[key]
            contributors = run.contributors()
            multi = len(contributors) > 1
            added = not contributors.issubset(out.initial)
            exact = text == expected
            details[key] = Counter(
                {
                    "next": int(text[0] == expected[0]),
                    "to_six": int(text[:LIMIT] == expected[:LIMIT]),
                    "complete": int(exact),
                    "emitted": len(text) - 1,
                    "repeated": int(repeated(text)),
                    "revised": int(run.revisions > 0),
                    "revisions": run.revisions,
                    "multiple": int(multi),
                    "multiple_correct": int(multi and exact),
                    "additional": int(added),
                    "additional_correct": int(added and exact),
                    "outside": int(run.outside),
                    "outside_correct": int(run.outside and exact),
                    "both": int(run.outside and multi),
                    "both_correct": int(run.outside and multi and exact),
                }
            )
        return cls(record, out, expected, terms, details)

    def groups(self, screen: Screening, *, first: bool) -> Iterator[str]:
        """Report one common denominator for all post-generation exclusions."""
        q = self.record.prompt
        yield "all"
        if not screen.overlap.isdisjoint((q.row, *self.out.initial)):
            return
        yield "original"
        if not screen.overlap.isdisjoint(self.out.consulted):
            return
        yield "screened"
        if first:
            yield "first"
        if len(self.reference) > LIMIT:
            yield "six_text"
        long = len(self.reference) > 12
        if long:
            yield "long"
        if screen.fresh(self.record):
            yield "novel"
            if long:
                yield "long_novel"


def examples(split: str) -> Iterator[Example]:
    """Require the exact original set of matching paragraphs at the initial cut."""
    for entry, rec, panel in zip(
        records(split), authors(split), panels(split), strict=True
    ):
        if (
            entry.key != rec.prompt.key()
            or entry.key != (panel.row, panel.cut)
            or entry.initial != tuple(sorted(panel.sources))
        ):
            raise ValueError("Inconsistent opening or initial donor set")
        yield Example.construct(rec, entry)


@dataclass
class Report:
    """Use article sizes from the same denominator for all paired diagnostics."""

    pages: Counter[str] = field(default_factory=Counter)
    counts: dict[str, Counter[str]] = field(
        default_factory=lambda: defaultdict(Counter)
    )
    distinct: dict[tuple[str, str], set[str]] = field(
        default_factory=lambda: defaultdict(set)
    )
    contrasts: dict[tuple[str, str, str], Pair] = field(
        default_factory=lambda: defaultdict(Pair)
    )
    length: int = 0
    repeats: int = 0

    def add(self, item: Example) -> None:
        """Retain incorrect generated plans and dependence within each article."""
        page = item.record.prompt.page
        self.pages[page] += 1
        self.length += len(item.reference) - 1
        self.repeats += repeated(item.reference)
        for method, values in item.properties.items():
            self.counts[method].update(values)
            for k in ("complete", "outside_correct", "both_correct"):
                if values[k]:
                    self.distinct[(method, k)].add(page)
        for method, base in PAIRS:
            a, b = item.emitted[method], item.emitted[base]
            for name, stop in (("complete", None), ("to_six", LIMIT)):
                self.contrasts[(method, base, name)].record(
                    page, item.reference[:stop], a[:stop], b[:stop]
                )

    def columns(self) -> Iterator[dict[str, str | int | float]]:
        """Keep token totals in addition to successful rows."""
        for method in RULES:
            yield {
                "requests": self.pages.total(),
                "pages": len(self.pages),
                "author_tokens": self.length,
                "author_repeated": self.repeats,
                "method": method,
                **self.counts[method],
                "complete_pages": len(self.distinct[(method, "complete")]),
                "outside_correct_pages": len(
                    self.distinct[(method, "outside_correct")]
                ),
                "both_correct_pages": len(self.distinct[(method, "both_correct")]),
            }

    def pairs(self) -> Iterator[dict[str, str | int | float]]:
        """Check whether changes are concentrated in one or a few articles."""
        for (method, control, horizon), pair in self.contrasts.items():
            yield {
                "requests": self.pages.total(),
                "pages": len(self.pages),
                "method": method,
                "control": control,
                "horizon": horizon,
                **pair.summary(self.pages),
            }


def score(split: str) -> None:
    """Write two tables of aggregate results for this split."""
    screen = Screening.read(split)
    totals: dict[str, Report] = defaultdict(Report)
    seen: set[int] = set()
    for item in examples(split):
        row = item.record.prompt.row
        for key in item.groups(screen, first=row not in seen):
            totals[key].add(item)
        seen.add(row)
    for output in ("pairs", "counts"):
        with (WORK / f"{split}.{output}.tsv").open("w", encoding="utf-8") as f:
            header = None
            for g, table in totals.items():
                records = table.pairs() if output == "pairs" else table.columns()
                for record in records:
                    if header is None:
                        header = tuple(record)
                        print("group", *record, sep="\t", file=f)
                    elif tuple(record) != header:
                        raise ValueError("Different measurement columns")
                    print(g, *record.values(), sep="\t", file=f)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    score(cli.parse_args().split)

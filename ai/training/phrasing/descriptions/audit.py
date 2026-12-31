"""Audit training occurrences and the independence of the new descriptions."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

from ai.training.completion.index import ROOT
from ai.training.definitions.run import Corpus
from ai.training.names.run import SOURCES
from ai.training.phrasing.descriptions.align import proposed
from ai.training.phrasing.descriptions.gather import Study
from ai.training.phrasing.descriptions.run import HERE
from ai.training.phrasing.descriptions.score import cases, trials
from ai.training.phrasing.score import norm
from ai.training.subjects.run import Text
from ai.training.subjects.study import contains

if TYPE_CHECKING:
    from ai.training.phrasing.descriptions.align import Donor
    from ai.training.phrasing.descriptions.gather import Survey
    from ai.training.phrasing.score import Trial


def overlap() -> None:
    """Count exact repeats across sets, including references and whole prompts."""
    new = list(cases("test"))
    subjects = {x.subject for x in new}
    answers = {x.expected for x in new}
    prompts = {norm(x.prompt) for x in new}
    print(
        "unique subjects / answers / prompts", len(subjects), len(answers), len(prompts)
    )
    for earlier in ("names", "previous"):
        qs = list(cases(earlier))
        print(
            earlier,
            "overlap",
            len(subjects & {x.subject for x in qs}),
            len(answers & {x.expected for x in qs}),
            len(prompts & {norm(x.prompt) for x in qs}),
        )
    rows = (HERE / "answers.tsv").read_text(encoding="utf-8").splitlines()
    urls = {url for line in rows for url in line.split("\t")[-2:]}
    print("references and hosts", len(urls), len({urlsplit(x).hostname for x in urls}))


def check(book: Corpus, sample: list[Trial]) -> None:
    """Check for the full answer inside the request or just after it in training."""
    counts: Counter[str] = Counter()
    for t in sample:
        q = t.question
        a = book.table.encode(q.expected.split())
        p = book.table.encode(norm(q.prompt).split())
        prefix = book.table.contains(p + a)
        ending = book.table.contains(p[-3:] + a)
        counts["in_prompt"] += min(a) > 0 and contains(p, a)
        counts["full"] += prefix
        counts["after_three"] += ending
        counts["hits_full"] += prefix and t.hit("described")
        counts["hits_after_three"] += ending and t.hit("described")
        if t.hit("described") and not t.hit("direct"):
            counts["gains_full"] += prefix
            counts["gains_after_three"] += ending
            counts["gains_unique"] += "|" not in t.row["described"]
    print("witnessed", dict(counts))


def witnesses(study: Study, q: Survey) -> list[Donor]:
    """Recover the articles actually used to infer this descriptor."""
    scope = study.scope
    if scope is None or scope.subject.row != q.row:
        raise ValueError("Call immediately after the prompt")
    book = study.book
    visible = set(book.titles_in(norm(q.prompt).split()))
    earlier = {e.title for e in q.choices if e.original}
    exclude = visible | earlier | scope.local | scope.reverse
    data = study.examples.cache.get((q.forward.ending, False), [])
    used = [
        d
        for d in data
        if d.title not in exclude
        and d.row != q.row
        and not contains(d.nearby, scope.words)
        and (not q.forward.context or q.forward.context in d.nearby)
    ]
    if len({d.title for d in used}) != q.forward.used:
        raise ValueError("Different source titles")
    return used


class Removed:
    """Exclude all film subjects and answer spellings from both sides of a witness."""

    def __init__(self, book: Corpus) -> None:
        """Use both film panels here, after all decisions have been frozen."""
        self.book = book
        avoid = {
            name
            for panel in ("test", "previous")
            for t in cases(panel)
            if t.group in {"films", "camera", "scores"}
            for name in (t.subject, t.expected)
        }
        self.sequences = [book.table.encode(x.split()) for x in sorted(avoid)]
        self.rejected: dict[int, bool] = {}

    def contaminated(self, row: int) -> bool:
        """Look through the entire training article and its short title."""
        if row not in self.rejected:
            table = self.book.table
            a, b = table.starts[row : row + 2]
            words = table.text[a:b]
            title = table.encode(self.book.names[row].split())
            self.rejected[row] = any(
                contains(words, seq) or contains(title, seq) for seq in self.sequences
            )
        return self.rejected[row]

    def keep(self, d: Donor) -> bool:
        """Require two different clean articles."""
        own = self.book.pages[d.title]
        return (
            d.row != own and not self.contaminated(d.row) and not self.contaminated(own)
        )


def leave_one_out(book: Corpus, used: list[Donor], target: int) -> bool:
    """Retain only claims robust to removal of any individual heading."""
    openings = {d.title: d.opening for d in used}
    for title in openings:
        rest = {k: v for k, v in openings.items() if k != title}
        ranked, _ = proposed(book, rest)
        if not ranked or ranked[0].code != target:
            return False
    return True


def examine(book: Corpus, source: str, sample: list[Trial]) -> None:
    """Verify each prediction about the third start in the first family."""
    study = Study(book, Text(ROOT / source / "train.txt", book))
    remove = Removed(book)
    originals = []
    masked = []
    names = []
    comparisons: Counter[str] = Counter()
    for t in sample:
        q = study.question(t.question.prompt)
        used = witnesses(study, q)
        before = {d.title: d.opening for d in used}
        after = {d.title: d.opening for d in used if remove.keep(d)}
        ranked, _ = proposed(book, before)
        strict, _ = proposed(book, after)
        if ranked != q.forward.ranked or not ranked:
            raise ValueError("Different or absent descriptor")
        x = ranked[0].code
        comparisons["same_after_mask"] += bool(strict) and strict[0].code == x
        comparisons["same_after_each_removal"] += leave_one_out(book, used, x)
        originals.append(len(before))
        masked.append(len(after))
        names.append({k for k, values in before.items() if x in values})
        comparisons["retained_all_supporters"] += names[-1].issubset(after)
        if t.hit("described") and not t.hit("direct"):
            answer = next(a for a in q.choices if a.title == t.question.expected)
            print(
                "gain",
                q.title,
                q.row,
                answer.title,
                answer.row,
                "opening",
                answer.positions[x].opening,
                "back",
                answer.back,
                "end",
                answer.ending,
            )
    print(
        "headings",
        min(originals),
        max(originals),
        "supporters intersection / union",
        len(set.intersection(*names)),
        len(set.union(*names)),
    )
    print("masked", min(masked), max(masked), dict(comparisons))
    print("supporting headings", sorted(set.union(*names)))


def audit(source: str) -> None:
    """Run these additional checks only after scoring the two snapshots."""
    overlap()
    book = Corpus(ROOT / source)
    sample = trials(source, "test")
    check(book, sample)
    camera = [t for t in sample if t.question.group == "camera"]
    examine(book, source, camera[2::4])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    audit(parser.parse_args().source)

"""Score two requests in two phrasings per subject against frozen predictions."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from hashlib import sha256
from itertools import batched
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.names.run import HERE as PRIOR
from ai.training.names.run import SOURCES
from ai.training.phrasing.data import FAMILIES, HERE, OUT, prompts

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

type Row = dict[str, str]


def norm(label: str) -> str:
    """Use the tokenization of the encyclopedia and ignore letter case."""
    return tokenize(label).casefold()


class Question(NamedTuple):
    """Record one prompt, its reference and the other requested answer."""

    group: str
    subject: str
    prompt: str
    expected: str
    other: str


def questions(panel: str) -> Iterator[Question]:
    """Recover the separate references only at evaluation time."""
    if panel == "dev":
        subjects = [
            line.split("\t")[0]
            for line in (PRIOR / "sources.tsv").read_text(encoding="utf-8").splitlines()
        ]
        lines = (PRIOR / "questions.tsv").read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            domain, question, answer = line.split("\t")
            yield Question(domain, norm(subjects[i // 2]), question, norm(answer), "")
        return
    lines = prompts("test")
    refs = (HERE / "answers.tsv").read_text(encoding="utf-8").splitlines()
    for raw, block in zip(refs, batched(lines, 4), strict=True):
        domain, subject, a, b, _, _ = raw.split("\t")
        if domain not in FAMILIES or norm(a) == norm(b) or len(block) != 4:
            raise ValueError("Invalid subject block")
        for i, prompt in enumerate(block):
            if norm(subject) not in norm(prompt):
                raise ValueError("Subject mismatch")
            answer, other = (a, b) if i < 2 else (b, a)
            yield Question(domain, norm(subject), prompt, norm(answer), norm(other))


def saved(path: Path) -> list[Row]:
    """Identify and parse one frozen run."""
    print(path.name, sha256(path.read_bytes()).hexdigest())
    with path.open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


class Trial(NamedTuple):
    """Match a label to a single prompt, with all methods kept together."""

    question: Question
    row: Row

    def first(self, name: str) -> str:
        """Use the actual proposal, including any abstention."""
        return self.row[name].partition("|")[0]

    def hit(self, name: str) -> bool:
        """Require the complete answer with no extra words."""
        return self.first(name) == self.question.expected


def trials(source: str, panel: str, *, compare: bool = True) -> list[Trial]:
    """Verify the order of prompts and identical base subject decisions."""
    rows = saved(OUT / f"{source}-{panel}.tsv")
    if compare:
        previous = saved(OUT / f"{source}-{panel}-prior.tsv")
        for one, two in zip(rows, previous, strict=True):
            if any(one[k] != two[k] for k in ("prompt", "subject", "row")):
                raise ValueError("Different prompts or subject choices")
            one["prior"] = two["capital_end"]
    result = []
    for i, (q, r) in enumerate(zip(questions(panel), rows, strict=True)):
        if r["prompt"] != q.prompt or i != int(r["i"]):
            raise ValueError("Mismatched prompt order")
        result.append(Trial(q, r))
    return result


def tally(rows: Sequence[Trial], name: str, *, test: bool = True) -> Counter[str]:
    """Separate stability, changing roles and getting both requests correct."""
    total: Counter[str] = Counter()
    for i, t in enumerate(rows):
        answer = t.first(name)
        good = t.hit(name)
        total["n"] += 1
        total["right"] += good
        total["second" if i % 2 else "first"] += good
        total["crossed"] += test and answer == t.question.other
        total["abstain"] += not answer
        total["tied"] += "|" in t.row[name]
        total["gain"] += good and not t.hit("joint")
        total["loss"] += not good and t.hit("joint")
        if i % 2:
            total["pair"] += good and rows[i - 1].hit(name)
            total["same"] += bool(answer) and answer == rows[i - 1].first(name)
        if test and i % 4 >= 2:
            total["unchanged"] += bool(answer) and answer == rows[i - 2].first(name)
            total["switch"] += good and rows[i - 2].hit(name)
        if test and i % 4 == 3:
            total["all"] += all(x.hit(name) for x in rows[i - 3 : i + 1])
            total["reverse"] += all(
                x.first(name) == x.question.other for x in rows[i - 3 : i + 1]
            )
    return total


def report(source: str, panel: str, *, compare: bool) -> None:
    """Print the count table and diagnostics by subject family."""
    sample = trials(source, panel, compare=compare)
    fields = list(tally(sample, "joint", test=panel == "test"))
    print("method", *fields, "fractional")
    for name in list(sample[0].row)[5:]:
        s = tally(sample, name, test=panel == "test")
        fair = 0.0
        for item in sample:
            answers = item.row[name].split("|")
            if item.question.expected in answers:
                fair += 1 / len(answers)
        print(name, *(s[k] for k in fields), f"{fair:.2f}")
    for domain in sorted({t.question.group for t in sample}):
        block = [t for t in sample if t.question.group == domain]
        print(domain, dict(tally(block, "joint", test=panel == "test")))
    if panel == "test":
        groups = list(batched(sample, 4))
        same = [
            g
            for g in groups
            if g[0].row["row"] != "-1" and len({t.row["row"] for t in g}) == 1
        ]
        distinct = [
            g for g in same if all(t.row["subject"] == t.question.subject for t in g)
        ]
        for label, part in (("same article", same), ("exact subject", distinct)):
            print(label, len(part), dict(tally([x for g in part for x in g], "joint")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    parser.add_argument("--panel", choices=["dev", "test"], default="test")
    parser.add_argument("--skip-prior", action="store_true")
    args = parser.parse_args()
    report(args.source, args.panel, compare=not args.skip_prior)

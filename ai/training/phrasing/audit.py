"""Trace coverage, duplicates and prompt changes on whole blocks of four."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from itertools import batched
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

from ai.training.completion.index import ROOT
from ai.training.definitions.run import Corpus
from ai.training.names.run import HERE as PRIOR
from ai.training.names.run import SOURCES
from ai.training.phrasing.data import HERE, OUT
from ai.training.phrasing.score import norm, questions, tally, trials
from ai.training.subjects.study import contains

if TYPE_CHECKING:
    from ai.training.phrasing.score import Row, Trial

type Proposals = dict[str, Row]


def inventory(source: str, panel: str) -> dict[int, Proposals]:
    """Recover every eligible name, including those beaten by another choice."""
    path = OUT / f"{source}-{panel}.rows"
    output: dict[int, Proposals] = defaultdict(dict)
    with path.open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            output[int(row["i"])][row["answer"]] = row
    return output


def origin_audit() -> None:
    """Check spelling overlaps with the tables used in the earlier investigations."""
    prompts = list(questions("test"))
    subjects = {x.subject for x in prompts}
    pairs = {(x.subject, x.expected) for x in prompts}
    answers = {x.expected for x in prompts}
    print("unique", len(subjects), len(pairs), len(answers))
    citations = [
        text.split("\t")[4:]
        for text in (HERE / "answers.tsv").read_text(encoding="utf-8").splitlines()
    ]
    hosts = [{urlsplit(s).hostname for s in row} for row in citations]
    print(
        "references",
        len({s for row in citations for s in row}),
        "hosts",
        len(set().union(*hosts)),
        "subjects with two hosts",
        sum(len(s) == 2 for s in hosts),
    )
    earlier = list(questions("dev"))
    print(
        "names development overlap subjects / pairs / answers / prompts",
        len(subjects & {x.subject for x in earlier}),
        len(pairs & {(x.subject, x.expected) for x in earlier}),
        len(answers & {x.expected for x in earlier}),
        len({norm(t.prompt) for t in prompts} & {norm(t.prompt) for t in earlier}),
    )
    for group in ["subjects/atlas", "facts/probes", "facts/states"]:
        rows = (PRIOR.parent / f"{group}.tsv").read_text(encoding="utf-8").splitlines()
        seen = [
            (f" {norm(w)} ", norm(a)) for row in rows for w, a in [row.split("\t")[-2:]]
        ]
        print(
            group,
            "subjects and pairs",
            sum(any(f" {s} " in w for w, _ in seen) for s in subjects),
            sum(any(f" {s} " in w and y == a for w, a in seen) for s, y in pairs),
        )


def inspect(book: Corpus, t: Trial, choices: Proposals) -> dict[str, bool]:
    """Measure which proposed and correct Collections are attested in the source."""
    table = book.table
    q = t.question
    r = t.row
    prompt = table.encode(norm(q.prompt).split())
    expected = table.encode(q.expected.split())
    heading = table.encode(r["subject"].split())
    row = int(r["row"])
    subject_lead = book.text(row) if row >= 0 else []
    own_row = book.pages.get(q.expected)
    answer_lead = book.text(own_row) if own_row is not None else []
    gold = choices.get(q.expected)
    return {
        "right": t.hit("joint"),
        "title": own_row is not None,
        "in_prompt": min(expected) > 0 and contains(prompt, expected),
        "after_full": table.contains(prompt + expected),
        "after_three": table.contains(prompt[-3:] + expected),
        "in_subject": contains(subject_lead, expected),
        "reverse": bool(heading) and contains(answer_lead, heading),
        "local": gold is not None and int(gold["at"]) >= 0,
        "other": gold is not None and int(gold["both"]) > 0,
        "aligned": gold is not None and int(gold["aligned"]) >= 2,
        "both_roles": gold is not None and q.other in choices,
        "reached": gold is not None,
    }


def audit(source: str, panel: str) -> None:
    """Keep complete blocks for checks that depend on all four outputs."""
    sample = trials(source, panel)
    proposals = inventory(source, panel)
    book = Corpus(ROOT / source)
    stats: dict[str, Counter[str]] = defaultdict(Counter)
    total: Counter[str] = Counter()
    roles: dict[str, Counter[str]] = defaultdict(Counter)
    blocks: dict[str, list[Trial]] = defaultdict(list)
    width = 4 if panel == "test" else 2
    for group in batched(sample, width):
        outcomes = []
        for pos, t in enumerate(group):
            choices = proposals[int(t.row["i"])]
            flags = inspect(book, t, choices)
            outcomes.append(flags)
            stats[t.question.group].update(flags)
            total.update(flags)
            roles[t.question.group].update({str(pos + 1): int(flags["right"])})
            if flags["right"]:
                if not flags["reached"]:
                    raise ValueError("Prediction without a candidate")
                total["right_after_full"] += flags["after_full"]
                total["right_after_three"] += flags["after_three"]
                total["right_local"] += flags["local"]
        for key in outcomes[0]:
            if all(obs[key] for obs in outcomes):
                blocks[key].extend(group)
    print("total", dict(total))
    for key, row in stats.items():
        print(key, dict(row), "correct in order", dict(roles[key]))
    for key in ("title", "in_subject", "local", "reached", "both_roles"):
        part = blocks[key]
        counts = tally(part, "joint", test=panel == "test")
        print(key, "whole blocks", len(part) // width, dict(counts))
        if key == "both_roles":
            print(
                "both reached by domain", dict(Counter(t.question.group for t in part))
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    parser.add_argument("--panel", choices=["dev", "test"], default="test")
    args = parser.parse_args()
    origin_audit()
    audit(args.source, args.panel)

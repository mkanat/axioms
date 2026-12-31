"""Compare introduced descriptions with the same rule before adding them."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import batched
from typing import TYPE_CHECKING

from ai.training.names.run import SOURCES
from ai.training.phrasing.descriptions.decide import METHODS
from ai.training.phrasing.descriptions.run import HERE, OUT, PANELS, starts
from ai.training.phrasing.score import Question, Trial, norm, questions, saved, tally

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.phrasing.score import Row

GROUPS = ("camera", "scores", "books", "cities")


def cases(panel: str) -> Iterator[Question]:
    """Match the new references to four isolated questions per subject."""
    if panel != "test":
        yield from questions({"previous": "test", "names": "dev"}[panel])
        return
    refs = (HERE / "answers.tsv").read_text(encoding="utf-8").splitlines()
    for line, block in zip(refs, batched(starts(panel), 4), strict=True):
        group, subject, a, b, _, _ = line.split("\t")
        if len(block) != 4 or group not in GROUPS or norm(a) == norm(b):
            raise ValueError("Invalid key")
        for i, prompt in enumerate(block):
            if f" {norm(subject)} " not in f" {norm(prompt)} ":
                raise ValueError("Unaligned subject")
            expected, other = (a, b) if i < 2 else (b, a)
            yield Question(group, norm(subject), prompt, norm(expected), norm(other))


def trials(source: str, panel: str) -> list[Trial]:
    """Read the frozen outcomes, using the new rule as comparator for gains."""
    lines = saved(OUT / f"{source}-{panel}.tsv")
    sample = []
    for i, (q, row) in enumerate(zip(cases(panel), lines, strict=True)):
        if row["prompt"] != q.prompt or int(row["i"]) != i:
            raise ValueError("Different prompt or order")
        sample.append(Trial(q, {**row, "joint": row["described"]}))
    return sample


def coverage(
    group: list[Trial], choices: dict[str, dict[str, Row]], *, test: bool
) -> Counter[str]:
    """Compare changes in the available answers with changes of rank."""
    seen: Counter[str] = Counter()
    every = []
    for t in group:
        row = t.row
        q = t.question
        candidates = choices[row["i"]]
        answer = candidates.get(q.expected, {})
        covered = bool(answer.get("described"))
        both = covered and bool(candidates.get(q.other, {}).get("described"))
        every.append(both)
        good = t.hit("described")
        if good and not covered:
            raise ValueError("No corresponding proposal")
        seen["focus"] += q.subject == row["subject"]
        seen["direct"] += bool(answer.get("direct"))
        seen["described"] += covered
        seen["both_names"] += both
        seen["added"] += bool(row["added"])
        seen["gains"] += good and not t.hit("direct")
        seen["losses"] += t.hit("direct") and not good
        seen["gains_needing_new_name"] += good and not answer.get("direct")
        seen["correct_requiring_reverse"] += good and answer.get("local") == "0"
    if test:
        seen["all_names_always"] += sum(all(chunk) for chunk in batched(every, 4))
    return seen


def by_position(group: list[Trial]) -> None:
    """Show decisions and words by phrasing, including the predicted transfer."""
    columns = ("prior", "direct", "described", "before", "count", "no_reverse")
    print("position", *columns, "descriptors")
    for pos in range(4):
        requests = group[pos::4]
        added = Counter(t.row["added"] or "-" for t in requests)
        print(pos + 1, *(sum(t.hit(k) for t in requests) for k in columns), dict(added))


def results(sample: list[Trial], *, test: bool) -> None:
    """Print counts for identical prompts under all comparison rules."""
    fields = (
        "n",
        "right",
        "first",
        "second",
        "pair",
        "tied",
        "abstain",
        "gain",
        "loss",
    )
    if test:
        fields += ("unchanged", "switch", "all", "crossed", "reverse")
    print("method", *fields, "fractional")
    for name in ("prior", *METHODS):
        counter = tally(sample, name, test=test)
        fair = sum(
            1 / len(t.row[name].split("|"))
            for t in sample
            if t.question.expected in t.row[name].split("|")
        )
        print(name, *(counter[k] for k in fields), f"{fair:.2f}")


def report(source: str, panel: str) -> None:
    """Score the requested panel and verify the available choices."""
    sample = trials(source, panel)
    observations: dict[str, dict[str, Row]] = defaultdict(dict)
    for r in saved(OUT / f"{source}-{panel}.rows"):
        observations[r["i"]][r["title"]] = r
    test = panel != "names"
    results(sample, test=test)
    print("all", dict(coverage(sample, observations, test=test)))
    if test:
        for group in sorted({t.question.group for t in sample}):
            subs = [t for t in sample if t.question.group == group]
            print(group, dict(coverage(subs, observations, test=True)))
            for name in ("prior", "direct", "described"):
                print(name, dict(tally(subs, name)))
            by_position(subs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    parser.add_argument("--panel", choices=PANELS, default="test")
    args = parser.parse_args()
    report(args.source, args.panel)

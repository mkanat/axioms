"""Use the Mobility of the first Mass to decide which words move together."""

from __future__ import annotations

import argparse
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.overlap import excluded
from ai.training.reversal.discover import (
    ROOT,
    SCRATCH,
    SPLITS,
    Rule,
    evidence,
    rows,
    vocabulary,
)
from ai.training.reversal.panel import LIMIT, blind, digest, grade, sentence
from ai.training.reversal.run import Shift, sources

if TYPE_CHECKING:
    from ai.training.reversal.discover import Evidence
    from ai.training.reversal.panel import Sentence
    from ai.training.reversal.run import Words

BOOKS = ROOT / "pg19"
JUDGMENTS = Path(__file__).with_suffix(".tsv")


def report(observations: dict[Shift, tuple[bool, bool]], table: Evidence) -> None:
    """Count distinct edits with a witness for the chosen version."""
    chosen: Counter[str] = Counter()
    hits: Counter[str] = Counter()
    for s, (whole, nearest) in observations.items():
        for method, switch in table.choices(s.y[0]).items():
            chosen[method] += switch
            hits[method] += nearest if switch else whole
    print(len(observations), Counter(observations.values()))
    for method, k in chosen.items():
        print(method, k, hits[method])


def tokens(row: list[str], suffix: str) -> list[str]:
    """Restore a suffix seen as a separate Mass in the discovery text."""
    out: list[str] = []
    for word in row:
        if word != suffix and word.endswith(suffix):
            out.extend((word.removesuffix(suffix), suffix))
        else:
            out.append(word)
    return out


def examples(rule: Rule) -> tuple[set[Shift], dict[Shift, Sentence]]:
    """Collect all backward cases with exactly two capital-initial Masses."""
    common = vocabulary(SPLITS[0])
    skip = excluded("test")
    choices: set[Shift] = set()
    eligible: dict[Shift, Sentence] = {}
    with (BOOKS / "test.ids").open(encoding="utf-8") as ids:
        for name, row in zip(ids, rows(BOOKS / "test.txt"), strict=True):
            if name.strip() in skip:
                continue
            words = tokens(row, rule.n)
            for s, i, exact in sources(words, rule, common):
                if s.forward or not exact or len(s.y) != 2:
                    continue
                choices.add(s)
                if s not in eligible and (found := sentence(words, i)):
                    eligible[s] = found
    return choices, eligible


def panel(rule: Rule, table: Evidence, eligible: dict[Shift, Sentence]) -> None:
    """Compare the two possible boundaries on separate switch and keep samples."""
    selected: list[Shift] = []
    for switch in (False, True):
        options = [s for s in eligible if table.choices(s.y[0])["switch"] == switch]
        options.sort(key=lambda s: digest(" ".join((s.x, *s.y))))
        print("Switch", switch, "eligible", len(options), flush=True)
        selected.extend(options[:LIMIT])
    marks = blind(
        rule,
        (
            (
                s,
                eligible[s],
                "switch" if table.choices(s.y[0])["switch"] else "keep",
                {"whole": s.alternatives(rule)[0], "nearest": s.one(rule)},
            )
            for s in selected
        ),
        "book_edits.tsv",
    )
    if JUDGMENTS.exists():
        grade(marks, JUDGMENTS)


def find(
    path: Path, rule: Rule, choices: set[Shift]
) -> tuple[dict[Words, int], set[Words]]:
    """Check the two possible five-Mass intervals in the original training rows."""
    targets: dict[str, set[Words]] = defaultdict(set)
    for item in choices:
        for proposal in (item.alternatives(rule)[0], item.one(rule)):
            targets[" ".join(proposal).casefold()].add(proposal)
    folded: dict[Words, int] = {}
    exact: set[Words] = set()
    # Both edits contain p X m. Look for that anchor with one Mass
    # after it. The fifth word can appear on either side.
    prefix = rule.p.casefold() + " "
    middle = " " + rule.m.casefold() + " "
    pattern = re.compile(
        r"(?=" + re.escape(prefix) + r"\S+" + re.escape(middle) + r"(\S+))"
    )
    with path.open(encoding="utf-8") as corpus:
        for i, raw in enumerate(corpus):
            line = raw.strip().casefold()
            if middle not in line or prefix not in line:
                continue
            for match in pattern.finditer(line):
                start, stop = match.start(), match.end(1)
                if start > 0 and line[start - 1] != " ":
                    continue
                left = line[line.rfind(" ", 0, start - 1) + 1 : stop] if start else ""
                right = (
                    line[start : (line + " ").find(" ", stop + 1)]
                    if stop < len(line)
                    else ""
                )
                for target in (*targets.get(left, ()), *targets.get(right, ())):
                    folded.setdefault(target, i)
                    if " " + " ".join(target) + " " in " " + raw.strip() + " ":
                        exact.add(target)
    return folded, exact


def attest_books(rule: Rule, table: Evidence, choices: set[Shift]) -> None:
    """Archive the first matching row for each proposal and count both case policies."""
    folded, exact = find(BOOKS / "train.txt", rule, choices)
    with (SCRATCH / "book_matches.tsv").open("w", encoding="utf-8") as output:
        for text, index in sorted(folded.items()):
            print(" ".join(text), index, int(text in exact), sep="\t", file=output)
    for label, seen in (("Folded", set(folded)), ("Original case", exact)):
        print(label)
        report(
            {
                s: (s.alternatives(rule)[0] in seen, s.one(rule) in seen)
                for s in choices
            },
            table,
        )


def run(*, panel_only: bool) -> None:
    """Repeat the exploratory boundary comparison on separately held books."""
    with (SCRATCH / "predictions.tsv").open(encoding="utf-8") as saved:
        m, n, p = next(saved).rstrip().split("\t")
        learned = Rule(m, n, p)
        table = evidence(learned)
        wiki: dict[Shift, tuple[bool, bool]] = {}
        for raw in saved:
            x, y, forward, _, _, hits, partial = raw.rstrip().split("\t")
            if forward == "0" and " " in y:
                wiki[Shift(x, tuple(y.split()), forward=False)] = (
                    hits[0] == "1",
                    partial == "1",
                )
    report(wiki, table)
    choices, eligible = examples(learned)
    panel(learned, table, eligible)
    if not panel_only:
        attest_books(learned, table, choices)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel-only", action="store_true")
    run(panel_only=parser.parse_args().panel_only)

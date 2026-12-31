"""Preserve the actual crossing words when possible on another set of books."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.tatoeba import words
from ai.training.discover_movements.any.review import SOURCES, WORK, key
from ai.training.discover_movements.any.roles import crosses
from ai.training.discover_movements.any.score import Rating
from ai.training.discover_movements.any.transfer import (
    Tables,
    known_rows,
    lexical,
    proposals,
)
from ai.training.discover_movements.mine import ROOT

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.discover_movements.any.transfer import Proposal, Request

VOTES = Path(__file__).with_name("confirm.tsv")
ROUNDS = ("e", "f")


class Trial(NamedTuple):
    """A source and two decisions, counting the common choice only once."""

    source: Request
    preferred: Proposal | None

    def choices(self) -> dict[str, Proposal]:
        """Take the usual winner on the remaining inputs."""
        old = self.source.proposal
        best = self.preferred or old
        return {p.uid(): p for p in (old, best)}


def available(table: Tables, q: Request) -> Trial:
    """Prefer the strongest change that keeps the substituted words outside."""
    a = q.proposal.move.rows()[0]
    preferred = table.best(
        p for p in table.alternatives(a) if not crosses(p) and lexical(p.move)
    )
    return Trial(q, preferred)


def sample() -> list[Trial]:
    """Keep the next two test files separate from all the earlier input panels."""
    table = Tables.prepare()
    known = known_rows()
    for name in SOURCES:
        for part in ("train", "dev"):
            with (ROOT / name / f"{part}.txt").open(encoding="utf-8") as f:
                known.update(words(tokenize(s)) for s in f)
    cases = []
    for name in SOURCES:
        items = proposals(table, name, "test", known)
        rows = [available(table, q) for q in items]
        known.update(words(" ".join(q.proposal.move.rows()[0])) for q in items)
        print(
            name,
            "all",
            len(rows),
            "fixed",
            sum(t.preferred is not None for t in rows),
            "difference",
            sum(len(t.choices()) > 1 for t in rows),
        )
        cases.extend(rows[:64])
    return cases


def packets(cases: Sequence[Trial]) -> dict[str, list[Proposal]]:
    """Give no reader both alternatives and balance the packet sizes."""
    groups: dict[str, list[Proposal]] = defaultdict(list)
    for seed in ROUNDS:
        a, b = seed + "0", seed + "1"
        for trial in sorted(
            cases, key=lambda t, c=seed: key(c + t.source.proposal.uid())
        ):
            options = trial.choices()
            order = sorted(options, key=lambda u, c=seed: key(c + u))
            if len(order) == 1:
                name = a if len(groups[a]) <= len(groups[b]) else b
                groups[name].append(options[order[0]])
            else:
                groups[a].append(options[order[0]])
                groups[b].append(options[order[1]])
    for name, rows in groups.items():
        rows.sort(key=lambda p, c=name: key(c + "/" + p.uid()))
    return dict(groups)


def send(data: Sequence[Trial]) -> None:
    """Prepare anonymous local packets for evaluation."""
    WORK.mkdir(exist_ok=True, parents=True)
    for name, rows in packets(data).items():
        with (WORK / f"{name}.tsv").open("w", encoding="utf-8") as f:
            for p in rows:
                print(p.uid(), p.text(), sep="\t", file=f)
        print(name, len(rows))


def collect(data: Sequence[Trial]) -> None:
    """Collect the two masked answers to every displayed pair."""
    grades: dict[str, dict[str, str]] = defaultdict(dict)
    for name, rows in packets(data).items():
        expected = {q.uid() for q in rows}
        for line in (WORK / f"{name}.answers").read_text(encoding="utf-8").splitlines():
            uid, mark = line.split()
            expected.remove(uid)
            if mark not in {"M", "Q", "D", "U", "B"} or name[0] in grades[uid]:
                raise ValueError("Bad grade")
            grades[uid][name[0]] = mark
        if expected:
            raise ValueError("Incomplete judgments")
    with VOTES.open("w", encoding="utf-8") as f:
        for uid, labels in sorted(grades.items()):
            print(uid, labels["e"], labels["f"], sep="\t", file=f)


def score(data: Sequence[Trial]) -> None:
    """Compare the rule, fallback and abstention on the same inputs."""
    grades = {}
    expected = {u for t in data for u in t.choices()}
    for line in VOTES.read_text(encoding="utf-8").splitlines():
        uid, a, b = line.split()
        expected.remove(uid)
        grades[uid] = Rating((a, b))
    if expected:
        raise ValueError("Missing grades")
    print(
        "agreement", len(grades), sum(g.votes[0] == g.votes[1] for g in grades.values())
    )
    panels: dict[str, Counter[str]] = defaultdict(Counter)
    for t in data:
        q = t.source
        first = q.proposal
        second = t.preferred or first
        x, y = grades[first.uid()], grades[second.uid()]
        print(
            q.origin,
            q.doc,
            q.row,
            first.uid(),
            second.uid(),
            second.move.order.show(),
            *x.votes,
            *y.votes,
            sep="\t",
        )
        names = ["all", q.origin, "offered" if t.preferred else "abstain"]
        if first.uid() != second.uid():
            names.append("changed")
        edit = second.move.order
        if edit.remove == "." and edit.add == "?" and edit.after == (2, 1, 3, 0):
            names.append("question")
        elif t.preferred:
            names.append("other fixed")
        for name in names:
            v = panels[name]
            v["rows"] += 1
            for title, g in (("original", x), ("prefer", y)):
                v[title + "_read"] += g.usable()
                v[title + "_M"] += g.votes == ("M", "M")
                v[title + "_Q"] += g.votes == ("Q", "Q")
                v[title] += g.relation()
            v["win"] += y.relation() > x.relation()
            v["loss"] += y.relation() < x.relation()
    for name, v in panels.items():
        print(name, dict(v))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("packets", "collect", "score"))
    args = parser.parse_args()
    rows = sample()
    if args.action == "packets":
        send(rows)
    elif args.action == "collect":
        collect(rows)
    else:
        score(rows)

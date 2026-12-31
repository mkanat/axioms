"""Score the competing preceding Mass after proposals have been issued."""

from __future__ import annotations

import argparse
import itertools
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.index import shards
from ai.training.revisions.movement.data import SOURCE, pairs
from ai.training.revisions.movement.frames import END, START
from ai.training.revisions.movement.neighbor.moving import Changes
from ai.training.revisions.movement.neighbor.positions import ZERO, Answers, Positions
from ai.training.revisions.movement.run import Experiment
from ai.training.revisions.movement.score import dates
from ai.training.revisions.movement.write import bounded, count, surface

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.revisions.movement.data import Pair
    from ai.training.revisions.movement.neighbor.moving import Shift

LEXICAL = Answers._fields
REVISIONS = ("stay", "alter", "movement", "pair", *LEXICAL)
type Responses = tuple[int, ...]


class Totals:
    """Keep raw hits and signed wins or losses against the joint response."""

    def __init__(self, methods: Responses) -> None:
        """Allocate one column for every distinct decision."""
        self.labels = [0, 0]
        self.correct = [0] * len(methods)
        self.up = [0] * len(methods)
        self.down = [0] * len(methods)

    def add(self, methods: Responses, answer: int) -> None:
        """Compare each method with consulting the neighbor then its spelling."""
        self.labels[answer] += 1
        changed = methods[-1] == answer
        for i, w in enumerate(methods):
            self.correct[i] += w == answer
            self.up[i] += changed and w != answer
            self.down[i] += not changed and w == answer


class Scores:
    """Publish one table for all lexical and one for all shifted questions."""

    def __init__(self, names: tuple[str, ...]) -> None:
        """Use the same denominator across candidate procedures."""
        self.names = names
        self.series: dict[str, Totals] = {}

    def record(self, group: str, options: Responses, answer: int) -> None:
        """Count a labeled question once per grouping."""
        if group not in self.series:
            self.series[group] = Totals(options)
        self.series[group].add(options, answer)

    def save(self, path: Path) -> None:
        """Keep exact comparison counts rather than only percentages."""
        with path.open("w", encoding="ascii") as f:
            print(
                "group",
                "A",
                "B",
                "rule",
                "hits",
                "joint_wins",
                "joint_losses",
                sep="\t",
                file=f,
            )
            for group, t in sorted(self.series.items()):
                for i, name in enumerate(self.names):
                    print(
                        group,
                        *t.labels,
                        name,
                        t.correct[i],
                        t.up[i],
                        t.down[i],
                        sep="\t",
                        file=f,
                    )


def unseen(names: Iterable[str], file: Path) -> set[str]:
    """Screen against a training vocabulary only after replies have been recorded."""
    remaining = set(names)
    with file.open(encoding="utf-8") as f:
        remaining.difference_update(line.rstrip("\n") for line in f)
    return remaining


def novelty(
    ledger: Iterable[str], *, pilot: bool
) -> tuple[set[str], set[str], set[str]]:
    """Name the three ever narrower sets of unseen spellings."""
    missing = (
        unseen(ledger, SOURCE.parent / "encyclopedia" / "index" / "words")
        if not pilot
        else set()
    )
    no_article = set(missing)
    if not pilot:
        for part in shards():
            no_article = unseen(no_article, part.directory / "words")
    absent = (
        unseen(no_article, SOURCE.parent / "links" / "index" / "words")
        if no_article
        else set()
    )
    return missing, no_article, absent


def lexical(trial: Experiment, change: Changes, profile: Positions) -> None:
    """Project predictions for all input spellings onto naturally observed positions."""
    ledger = {}
    with (trial.directory / f"{trial.split}.letters").open(encoding="utf-8") as f:
        for line in f:
            w, *block = line.split()
            ledger[w] = Answers(*map(int, block))
    missing, no_article, absent = novelty(ledger, pilot=trial.pilot)
    first: set[str] = set()
    scores = Scores(LEXICAL)
    with trial.input.open(encoding="utf-8") as f:
        for line in f:
            words = line.split()
            for a, w in itertools.pairwise(words):
                if a not in change.label or not w.isalpha():
                    continue
                y = w.casefold()
                answers = ledger[y]
                if answers != profile.ask(y):
                    raise ValueError("Changed lexical decision")
                label = change.label.index(a)
                direct = profile.rows.get(y, ZERO)[:2]
                groups = ["all", "attested" if any(direct) else "no_direct"]
                if y in missing:
                    groups.append("no_lead")
                if y in no_article:
                    groups.append("no_article")
                if y in absent:
                    groups.append("no_either")
                if w[0].isupper():
                    groups.append("upper")
                if answers.front != answers.initial:
                    groups.append("initial_differs")
                for g in groups:
                    scores.record(g, answers, label)
                    if y not in first:
                        scores.record("first_" + g, answers, label)
                first.add(y)
    scores.save(trial.directory / f"{trial.split}.lexical.tsv")


class Transfer(NamedTuple):
    """One question whose two proposed answers differ only at the new left neighbor."""

    i: int
    pair: Pair
    shift: Shift
    options: Responses
    hits: tuple[bool, bool]
    full: tuple[bool, bool]
    kept: bool


def compare(
    i: int, pair: Pair, s: Shift, change: Changes, answers: Answers
) -> Transfer:
    """Read the actual later positions of both possible proposals."""
    options = (0, 1, s.prior, s.exact, *answers)
    at = s.at
    new = surface((START, *pair.new, END))
    p = s.parts(change.label, 0)
    q = s.parts(change.label, 1)
    first = bool(count(new, bounded(pair.old, at, p, p.new)))
    other = bool(count(new, bounded(pair.old, at, q, q.new)))
    kept = bool(count(new, bounded(pair.old, at, p, p.old)))
    before = pair.old[:at]
    after = pair.old[at + len(p.old) :]
    full = (
        before + p.new + after == pair.new,
        before + q.new + after == pair.new,
    )
    return Transfer(i, pair, s, options, (first, other), full, kept)


def transfers(
    trial: Experiment, change: Changes, profile: Positions
) -> Iterator[Transfer]:
    """Verify each packed witness and check both choices against the later text."""
    with (
        trial.paired(trial.split).open(encoding="utf-8") as src,
        (trial.directory / f"{trial.split}.shifts").open(encoding="ascii") as f,
    ):
        for i, (pair, line) in enumerate(zip(pairs(src), f, strict=True)):
            k, *items = json.loads(line)
            if i != k:
                raise ValueError("Wrong shift order")
            for raw, s in zip(items, change.ask(pair.old), strict=True):
                packet = Answers(*raw[9:])
                if raw[:9] != [
                    s.at,
                    len(s.x),
                    len(s.y),
                    s.prior,
                    s.exact,
                    s.votes,
                    s.total,
                    s.same,
                    s.seen_y,
                ]:
                    raise ValueError("Different ordered phrase")
                if packet != profile.ask(s.y[0]):
                    raise ValueError("Different neighbor decision")
                yield compare(i, pair, s, change, packet)


def categories(t: Transfer, profile: Positions) -> Iterator[str]:
    """Distinguish unseen movement partners from lack of any direct position."""
    s = t.shift
    yield "all"
    if not s.same:
        yield "new_pair"
    if not s.seen_y:
        yield "new_Y"
    if max(len(s.x), len(s.y)) > 1:
        yield "multiple"
    if len(s.y) > 1:
        yield "long_y"
    direct = profile.rows.get(s.y[0].casefold(), ZERO)[:2]
    if not any(direct):
        yield "no_direct"
    if t.pair.old != t.pair.new:
        yield "changed"


def score(trial: Experiment, change: Changes, profile: Positions) -> None:
    """Report the full denominator and the conditional question separately."""
    chronology = dates(trial.split)
    scores = Scores(REVISIONS)
    outcomes: defaultdict[str, Counter[str]] = defaultdict(Counter)
    seen = set()
    first = set()
    pages: set[int] = set()
    for t in transfers(trial, change, profile):
        key = t.shift.x, t.shift.y
        groups = [*categories(t, profile), chronology[t.pair.ref.page][1]]
        if t.pair.ref.page not in pages:
            groups.append("first_page")
            pages.add(t.pair.ref.page)
        if key not in first:
            groups.append("first")
            first.add(key)
        for g in groups:
            c = outcomes[g]
            c["offers"] += 1
            c["copy"] += t.pair.old == t.pair.new
            c["stayed"] += t.kept
            c["ambiguous"] += all(t.hits)
            c["neither"] += not any(t.hits) and not t.kept
            for j, option in enumerate(t.options):
                c[REVISIONS[j]] += t.hits[option]
                c["full_" + REVISIONS[j]] += t.full[option]
            if t.hits[0] != t.hits[1]:
                answer = int(t.hits[1])
                scores.record(g, t.options, answer)
                if key not in seen:
                    scores.record("first_actual_" + g, t.options, answer)
        if t.hits[0] != t.hits[1]:
            seen.add(key)
    scores.save(trial.directory / f"{trial.split}.neighbors.tsv")
    with (trial.directory / f"{trial.split}.moves.tsv").open(
        "w", encoding="ascii"
    ) as out:
        columns = list(outcomes["all"])
        print("group", *columns, sep="\t", file=out)
        for k, c in sorted(outcomes.items()):
            print(k, *(c[g] for g in columns), sep="\t", file=out)


def main() -> None:
    """Analyze both sealed output files."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--split", choices=["dev", "test"], default="dev")
    p.add_argument("--pilot", action="store_true")
    a = p.parse_args()
    if a.pilot and a.split == "test":
        p.error("The pilot is development only")
    trial = Experiment("leads", a.split, a.pilot)
    change = Changes(trial.movements)
    profile = Positions(trial.directory / "neighbor.tsv")
    lexical(trial, change, profile)
    score(trial, change, profile)


if __name__ == "__main__":
    main()

"""Apply the fixed placement rules when the two titles differ, then change the origin."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading import (
    carry,
    construct,
    construction,
    decisions,
    number,
    placement,
    roles,
    unshared,
)
from ai.training.simple.reading.corpus import (
    DATA,
    SPLITS,
    Corpus,
    fold,
    path,
    rank,
    rows,
    words,
)
from ai.training.simple.reading.record import digest, report, save, tsv

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.simple.reading.corpus import Key, Words
    from ai.training.simple.reading.number import Exchange
    from ai.training.simple.reading.roles import Article, Inventory, Matrix, Pair

OUT = DATA / "transfer"
DIRECTIONS = {"nearest": 0, "anchor": 1, "reflection": -1}
PLACEMENTS = ("actual", "crossed", "second", "add_c", "reverse_c")
LOCATIONS = (*PLACEMENTS, "signed", "unordered", "first", *DIRECTIONS)
WRITING = ("move", "fixed", "add_c", "reverse_c", *DIRECTIONS)
ROLE_PAIRS = (
    ("crossed", "actual"),
    ("actual", "second"),
    ("unordered", "second"),
    ("second", "add_c"),
    ("second", "reverse_c"),
    ("reverse_c", "add_c"),
    ("nearest", "anchor"),
    ("reflection", "anchor"),
)
WRITING_PAIRS = (
    ("fixed", "move"),
    ("move", "add_c"),
    ("move", "reverse_c"),
    ("reverse_c", "add_c"),
    ("nearest", "anchor"),
    ("reflection", "anchor"),
    ("move", "anchor"),
)
type Output = tuple[str, int, int, int, str]


def local_questions(part: str, cohort: str = "different") -> list[Exchange]:
    """Use the existing article and site requirements, changing only the input cohort."""
    out = []
    with Corpus(part) as data:
        for key, ordinary, simple in rows(part, cohort):
            if not data.eligible(key) or len(ordinary) > 192 or not simple:
                continue
            a, b = fold(ordinary), fold(simple)
            if any(c in w for seq in (a, b) for w in seq for c in ("□", "⟦", "⟧")):
                continue
            sites = number.positions(a, b)
            if not sites:
                continue
            site = min(sites, key=lambda x, k=key: rank("site", k.code(), *x))
            out.append(number.Exchange(key, a, b, site, "unused"))
    return out


def shift(source: Words, prefix: Words) -> int:
    """Measure a displacement using the last moved, individually unique shared Mass."""
    once = Counter(prefix)
    index = Counter(source)
    for j in range(len(prefix) - 1, -1, -1):
        w = prefix[j]
        if w.isalpha() and once[w] == index[w] == 1:
            i = source.index(w)
            if i != j:
                return i - j
    return 0


def labels(source: Words, prefix: Words) -> set[str]:
    """Define overlap groups separately for the two lengths of visible prefix."""
    tags = {"all", "moved_origin" if shift(source, prefix) else "no_moved_origin"}
    if min(len(source), len(prefix)) < 4:
        tags.add("short")
    else:
        tags.add(
            "equal_first_four" if source[:4] == prefix[:4] else "changed_first_four"
        )
        if set(source[:4]).isdisjoint(prefix[:4]):
            tags.add("disjoint_first_four")
    return tags


class Change(NamedTuple):
    """An earlier article with a changed opening and a proposed assignment."""

    article: Article
    added: construct.Training


def proposed() -> list[Change]:
    """Select C before learning any extra signed witnesses."""
    with path("train", "different", "clean").open(encoding="ascii") as f:
        clean = {int(line) for line in f}
    cases = []
    for key, x, y in rows("train", "different"):
        if key.row not in clean:
            continue
        a, b = fold(x), fold(y)
        if a[:4] == b[:4]:
            continue
        q = roles.example(key, a, b)
        if q is None or min(q.origins) < 4:
            continue
        p, r, i, j = q.origins
        item = construct.Training(
            first_half=False,
            actual=q.crossed,
            proposed=unshared.unordered(q),
            sources=(
                construct.window(a, i, target=False),
                construct.window(a, j, target=False),
            ),
            targets=(construct.Target.observe(b, p), construct.Target.observe(b, r)),
        )
        cases.append(Change(q, item))
    return cases


def admissions(cases: list[Change]) -> str:
    """Keep correct and erroneous admissions apart from the unresolved articles."""
    report_rows = []
    for k in ("all", "0", "1"):
        group = [x for x in cases if k == "all" or x.article.crossed == int(k)]
        scores = Counter(
            "tie"
            if x.added.proposed is None
            else "correct"
            if x.article.crossed == x.added.proposed
            else "wrong"
            for x in group
        )
        report_rows.append(
            (k, len(group), scores["correct"], scores["tie"], scores["wrong"])
        )
    return tsv("reversed n correct unresolved wrong", report_rows)


class Question(NamedTuple):
    """Show the earlier Simple words and two possible ordinary origins."""

    left: roles.Context
    options: Pair
    sites: tuple[int, int]
    target: int
    delta: int

    @classmethod
    def ask(cls, source: Words, prefix: Words, positions: tuple[int, int]) -> Question:
        """Supply no answer to the table or to the test of changing the origin."""
        i, j = sorted(positions)
        if i == j:
            raise ValueError("Coincident origins")
        return cls(
            roles.context(prefix, len(prefix), prefix=True),
            (
                roles.context(source, i, prefix=False),
                roles.context(source, j, prefix=False),
            ),
            (i, j),
            len(prefix),
            shift(source, prefix),
        )

    def distances(self) -> dict[str, Matrix]:
        """Compare nearest positions after a shift, no shift and a reflected shift."""
        i, j = self.sites
        out = {"first": (1, 0, -1, -1)}
        for name, sign in DIRECTIONS.items():
            target = self.target + sign * self.delta
            out[name] = (512 - abs(target - i), 512 - abs(target - j), -1, -1)
        first = decisions.literal(self.left, self.options[0])
        second = decisions.literal(self.left, self.options[1])
        for name in ("signed", "unordered"):
            out[name] = (first[name], second[name], -1, -1)
        return out

    def choose(self, table: Inventory) -> Matrix:
        """Use the unchanged count of distinct positions on the two sides."""
        a, b = self.options
        return table.count(self.left, a).total, table.count(self.left, b).total, -1, -1


def inventories(changes: list[Change]) -> Iterator[tuple[str, Inventory]]:
    """Extend the second signed table with fixed inferred or reversed C assignments."""
    stage = roles.admit(*roles.train())
    for method in PLACEMENTS:
        ledger = stage.inventory(
            method if method in {"actual", "crossed"} else "second"
        )
        if method in {"add_c", "reverse_c"}:
            for x in changes:
                if x.added.proposed is not None:
                    ledger.add(x.article, x.added.proposed ^ int(method == "reverse_c"))
        yield method, ledger
        del ledger


def role_scores(
    items: list[Exchange], changes: list[Change]
) -> dict[Key, dict[str, Matrix]]:
    """Check the source exchange before producing any positions or reading answers."""
    questions = {}
    records = {}
    for q in items:
        prefix = q.simple[: q.site.pivot]
        sites = (q.site.original, q.site.other)
        question = Question.ask(q.source, prefix, sites)
        if question != Question.ask(q.change("exchange"), prefix, sites[::-1]):
            raise ValueError("Changed position request after intervention")
        questions[q.who] = question
        records[q.who] = question.distances()
    for method, table in inventories(changes):
        for key, item in questions.items():
            records[key][method] = item.choose(table)
        del table
    return records


def groups(items: list[Exchange], early: int) -> Iterator[tuple[str, list[Exchange]]]:
    """Keep denominators and the no-source-run diagnostic visible."""
    members: dict[str, list[Exchange]] = {}
    for q in items:
        p = q.site.pivot
        if p < early:
            continue
        names = labels(q.source, q.simple[: p - early])
        if carry.unseen_run(q, 3):
            names.add("new_4")
        for name in names:
            members.setdefault(name, []).append(q)
    for group in sorted(members):
        yield group, members[group]


def write_roles(
    part: str,
    cases: list[Exchange],
    rows_: dict[Key, dict[str, Matrix]],
    *,
    verify: bool,
) -> Path:
    """Save all score differences before adding the labels of correct positions."""
    ledger = OUT / f"{part}.roles.tsv"
    save(
        ledger,
        tsv(
            "row rule earlier later",
            (
                (q.who.row, name, *rows_[q.who][name][:2])
                for q in cases
                for name in LOCATIONS
            ),
        ),
        verify=verify,
    )
    scores = []
    comparisons = []
    for group, questions in groups(cases, 0):
        issues = [
            placement.Issue(
                int(q.site.original > q.site.other), second=False, scores=rows_[q.who]
            )
            for q in questions
        ]
        for name in LOCATIONS:
            scores.append(
                ("single", group, name, *placement.accuracy(issues, name, "single"))
            )
        for before, after in ROLE_PAIRS:
            a, b = (before, "single"), (after, "single")
            comparisons.append((group, *a, *b, *placement.change(issues, a, b)))
    report(part, "transfer_roles.tsv", tsv(placement.RATES, scores), verify=verify)
    report(
        part,
        "transfer_role_changes.tsv",
        tsv(placement.CHANGES, comparisons),
        verify=verify,
    )
    return ledger


def themes(changes: list[Change]) -> Iterator[tuple[str, construct.Witnesses]]:
    """Use the same two-article controls on movement and spelling Collections."""
    training = construct.evidence()
    for method in ("move", "fixed", "add_c", "reverse_c"):
        data = construct.Observed()
        for item in training:
            data.add(item, "fixed" if method == "fixed" else "move")
        if method in {"add_c", "reverse_c"}:
            for q in changes:
                data.add(q.added, "move" if method == "add_c" else "reverse")
        yield method, construct.Witnesses.create(data, 2)
        del data


def close(q: construct.Question, p: int) -> construct.Question:
    """Retain all equidistant candidates without choosing one by its spelling."""
    distance = min(abs(i - p) for i, _ in q.options)
    return q._replace(options=tuple(x for x in q.options if abs(x[0] - p) == distance))


def supply(table: construct.Witnesses, q: construct.Question) -> Output:
    """Apply exactly the unmodified full-support requirement."""
    return table.supply(q, "full")["full"].result()


def writing_choices(
    cases: list[Exchange], changes: list[Change]
) -> dict[Key, dict[str, Output]]:
    """Use an earlier cut, including when deciding whether the question has moved."""
    questions = {}
    results: dict[Key, dict[str, Output]] = {}
    for q in cases:
        p = q.site.pivot
        if p < 3:
            continue
        prefix = q.simple[: p - 3]
        moved = shift(q.source, prefix)
        opened = construct.Question.ask(q.who.row, q.source, prefix)
        edited = q.change("exchange")
        if (
            construct.Question.ask(q.who.row, edited, prefix) != opened
            or shift(edited, prefix) != moved
        ):
            raise ValueError("Changed four-position request after intervention")
        questions[q.who] = (opened, len(prefix) + 3, moved)
        results[q.who] = {}
    for name, table in themes(changes):
        for key, (question, point, slope) in questions.items():
            results[key][name] = supply(table, question)
            if name == "move":
                for method, sign in DIRECTIONS.items():
                    restricted = close(question, point + slope * sign)
                    results[key][method] = supply(table, restricted)
        del table
    return results


def grade(q: Exchange, choice: Output) -> tuple[bool, ...]:
    """Reveal the answer for each intervention only at evaluation time."""
    state, i, _, moved, text = choice
    answer = construction.Decision(state, i, bool(moved), words(text))
    answer.check(q)
    return (
        state == "ok",
        state == "pass",
        state == "tie",
        i == q.site.original,
        answer.text == construction.goal(q),
        answer.success(q),
        answer.moved,
        answer.moved and answer.success(q),
    )


def write_collections(
    part: str,
    cases: list[Exchange],
    predictions: dict[Key, dict[str, Output]],
    *,
    verify: bool,
) -> Path:
    """Use identical eligible articles for every experimental control."""
    ledger = OUT / f"{part}.collections.tsv"
    save(
        ledger,
        tsv(
            construct.HEADER,
            (
                (q.who.row, name, *predictions[q.who][name])
                for q in cases
                if q.site.pivot >= 3
                for name in WRITING
            ),
        ),
        verify=verify,
    )
    rows_ = []
    changes = []
    for group, items in groups(cases, 3):
        success = {}
        for name in WRITING:
            data = {q.who: grade(q, predictions[q.who][name]) for q in items}
            successful = {key for key, outcome in data.items() if outcome[5]}
            success[name] = successful
            rows_.append(
                (
                    group,
                    name,
                    len(items),
                    *(sum(xs) for xs in zip(*data.values(), strict=True)),
                )
            )
        for before, after in WRITING_PAIRS:
            a, b = success[before], success[after]
            changes.append(
                (
                    group,
                    before,
                    after,
                    len(items),
                    len(b - a),
                    len(a - b),
                    len(a & b),
                    len(items) - len(a | b),
                )
            )
    report(
        part,
        "transfer_collections.tsv",
        tsv(
            "group method n answered none tie position phrase exact moved exact_moved",
            rows_,
        ),
        verify=verify,
    )
    report(
        part,
        "transfer_collection_changes.tsv",
        tsv("group before after n gain loss both neither", changes),
        verify=verify,
    )
    return ledger


def publish(parts: list[str], *, verify: bool) -> None:
    """Keep each split separate and train only once per treatment."""
    questions = {p: local_questions(p) for p in parts}
    cases = [q for batch in questions.values() for q in batch]
    if len(set(parts)) != len(parts) or len(cases) != len({x.who for x in cases}):
        raise ValueError("Duplicate article")
    changes = proposed()
    counts = admissions(changes)
    print(counts, flush=True)
    report("training", "transfer.tsv", counts, verify=verify)
    roles_ = role_scores(cases, changes)
    paths = {
        p: write_roles(p, batch, roles_, verify=verify)
        for p, batch in questions.items()
    }
    del roles_
    outputs = writing_choices(cases, changes)
    for p, batch in questions.items():
        trace = write_collections(p, batch, outputs, verify=verify)
        report(p, "transfer.sha256", digest([paths[p], trace]), verify=verify)
        print(p, len(batch), "eligible", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", choices=SPLITS, nargs="+")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    publish(args.parts, verify=args.verify)

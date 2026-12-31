"""Find where a reference spelling was available and what supplied each answer."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.paragraph_facts.transfer.discover import rules
from ai.training.paragraph_facts.transfer.evaluate import Facts, paired
from ai.training.paragraph_facts.transfer.extend import (
    TARGET,
    Discovery,
    Earliest,
    contenders,
)
from ai.training.paragraph_facts.transfer.generate import Frame
from ai.training.paragraph_facts.write import Article, from_opening

if TYPE_CHECKING:
    from ai.training.paragraph_facts.learn import Document
    from ai.training.paragraph_facts.transfer.extend import (
        Candidate,
        Completion,
        Positions,
    )
    from ai.training.paragraph_facts.transfer.generate import Record
    from ai.training.paragraph_facts.write import Link

type Tally = Counter[str]
STAGES = (
    "title",
    "opening",
    "body only",
    "anywhere",
    "run",
    "eligible",
    "after",
    "exact",
    "after seed or neighbor",
    "strict",
    "both",
    "word",
)
COMPARISONS = (
    "both",
    "lead_" + TARGET,
    "clause1_expand",
    "clause_shape_expand",
    "clause_shift_expand",
)


class Evidence(NamedTuple):
    """All comparisons on one side of a proposed sentence."""

    output: Completion
    city: str
    year: str
    link: Link

    def right(self, method: str) -> bool:
        """Check the first proposed Mass for exact agreement."""
        return self.output.name(method).casefold() == self.city

    def check(
        self, rows: Document, article: Article, proposals: list[Candidate]
    ) -> set[str]:
        """Trace whole city names through each restriction on their positions."""
        observed = from_opening(rows, self.link)
        for method, value in (
            ("both", observed.chosen().value),
            ("lead_both", observed.opening.value),
        ):
            if self.output.year(method) != value:
                raise ValueError("Wrong date origin")
        locations = [f" {self.city} " in f" {s.casefold()} " for s in rows]
        tags = {"title"}
        if any(locations):
            tags.update(("anywhere", "opening" if locations[0] else "body only"))
        if any(n.name.casefold() == self.city for n in article.intervals):
            tags.add("run")
        for candidate in proposals:
            if candidate.offer.name.name.casefold() == self.city:
                tags.add("eligible")
                if candidate.in_position:
                    tags.add("after")
        for method, label in (
            (TARGET, "exact"),
            ("clause_next_strict", "strict"),
            ("both", "both"),
            ("word", "word"),
        ):
            if self.right(method):
                tags.add(label)
        if "exact" in tags and "eligible" not in tags:
            raise ValueError("No eligible occurrence")
        return tags


def support(x: Candidate, known: Positions) -> str:
    """Separate direct, newly aligned, and unsupported fallback choices."""
    name = x.offer.name.name.casefold()
    if known.words.get(name, Earliest()).u == 0:
        return "seed"
    if known.words.get(x.following, Earliest()).v == 1:
        return "neighbor"
    return "fallback"


def changed(q: Evidence, counts: Counter[tuple[str, str, int]]) -> None:
    """Distinguish new answers from replacements on the same question."""
    current = q.output.name(TARGET)
    for m in COMPARISONS:
        old = q.output.name(m)
        if old.casefold() != current.casefold():
            tag = "replaced" if current and old else "filled" if current else "removed"
            counts[(m, tag, int(q.right(TARGET)) - int(q.right(m)))] += 1


def inspect(
    q: Evidence,
    proposals: list[Candidate],
    known: Positions,
    by_source: Counter[tuple[str, str, int]],
    by_mark: Tally,
) -> bool:
    """Check concrete occurrence-level support, including the rotated control."""
    choice = q.output.choices[TARGET]
    matching = None
    possible = any(
        p.offer.name.name.casefold() == q.city and support(p, known) != "fallback"
        for p in proposals
    )
    for p in proposals:
        if p.following:
            v = known.words.get(p.following, Earliest())
            by_mark["all"] += 1
            by_mark["real"] += v.v == 1
            by_mark["displaced"] += v.displaced_v == 1
            by_mark["intersection"] += v.displaced_v == v.v == 1
        if p.offer == choice:
            matching = p
    if not choice:
        return possible
    if not matching:
        raise ValueError("Cannot recover offer from article")
    kind = support(matching, known)
    cause = (
        "number"
        if choice.anchor is None
        else "word"
        if choice.number is None
        else "joint"
    )
    variant = "original" if matching.in_position else "expanded"
    for label in ("all", cause, variant):
        by_source[(kind, label, int(q.right(TARGET)))] += 1
    return possible


def shared(known: Positions) -> None:
    """Compare membership of the learned next position and its rotated control."""
    real = {k for k, v in known.words.items() if v.v == 1}
    moved = {k for k, v in known.words.items() if v.displaced_v == 1}
    print("counterpart vocabulary", len(real), len(moved), len(real & moved))


def summarize(
    counts: Counter[tuple[str, int]],
    source: Counter[tuple[str, str, int]],
    changes: Counter[tuple[str, str, int]],
) -> None:
    """Print fixed denominators and all changes, with birth before death."""
    print("labels", "birth", "death", "both")
    for stage in STAGES:
        print(stage, *(counts[(stage, i)] for i in range(3)))
    print("support kind, exact, offered")
    for key in sorted({(a, b) for a, b, _ in source}):
        right = source[(*key, 1)]
        print(*key, right, right + source[(*key, 0)])
    print("comparison, replacement type, loss, same score, gain")
    for key in sorted({(a, b) for a, b, _ in changes}):
        print(*key, *(changes[(*key, i)] for i in (-1, 0, 1)))


def person(r: Record, key: Facts, totals: Tally, groups: list[set[str]]) -> None:
    """Check whether any article-level gain could have used the lead alone."""
    pred = Facts.proposed(r, TARGET)
    earlier = Facts.proposed(r, "lead_" + TARGET)
    old = Facts.proposed(r, "both")
    if pred.complete:
        bucket = "same" if old == pred else "changed" if old.complete else "filled"
        totals[bucket] += 1
        totals[bucket + "_exact"] += pred == key
        totals[bucket + "_old_exact"] += old == key
    totals["given"] += pred.complete
    totals["complete_right"] += pred == key
    totals["complete_right_distinct"] += pred == key and key.place[0] != key.place[1]
    totals["both_empty_in_lead"] += pred == key and all(
        "opening" not in g for g in groups
    )
    totals["at_least_one_empty"] += pred == key and any(
        "opening" not in g for g in groups
    )
    totals["both_dates_match"] += pred.years == key.years
    totals["complete_dates_match"] += pred.complete and pred.years == key.years
    totals["pairs_given_dates_wrong"] += (
        pred.years != key.years and pred.place == key.place
    )
    totals["dates_full_improves"] += (
        pred.years == key.years and earlier.years != key.years
    )
    totals["dates_full_hurts"] += pred.years != key.years and earlier.years == key.years


def report() -> None:
    """Account for all page matches and candidate opportunities."""
    books = Articles("train")
    frame = Frame.load(rules())
    known = Discovery.load().tables["clause"]
    shared(known)
    counts: Counter[tuple[str, int]] = Counter()
    by_source: Counter[tuple[str, str, int]] = Counter()
    changes: Counter[tuple[str, str, int]] = Counter()
    local: Tally = Counter()
    totals: Tally = Counter()
    for r, key in paired("baseball"):
        if not r.page:
            continue
        p = books.by_id(r.page)
        rows = tuple(books.paragraphs(p))
        article = Article(rows)
        groups = []
        for i, role in enumerate((frame.first, frame.second)):
            q = Evidence(r.pair[i], key.place[i], key.years[i], role)
            proposals = contenders(
                article, rows, role, q.output.year(TARGET), known.connector
            )
            tags = q.check(rows, article, proposals)
            changed(q, changes)
            if inspect(q, proposals, known, by_source, local):
                tags.add("after seed or neighbor")
            groups.append(tags)
            counts.update((t, i) for t in tags)
        counts.update((s, 2) for s in groups[0] & groups[1])
        person(r, key, totals, groups)
    print("counterpart candidate visits", dict(local))
    print("complete", dict(totals))
    summarize(counts, by_source, changes)


if __name__ == "__main__":
    report()

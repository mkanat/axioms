"""Measure concentration, local evidence and errors in transferring to the next name."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.prepare import DEST
from ai.training.corpus.encyclopedia import tokenize
from ai.training.paragraph_facts.regions.evaluate import trials
from ai.training.paragraph_facts.regions.generate import PANELS, local, spelling
from ai.training.paragraph_facts.regions.replay import FILTERED
from ai.training.paragraph_facts.transfer.overlap import find
from ai.training.paragraph_facts.transfer.returning import aligned

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.paragraph_facts.regions.evaluate import Trial
    from ai.training.paragraph_facts.transfer.overlap import Tokens

type Totals = Counter[str]


class Event(NamedTuple):
    """One eligible field and its selected and target names."""

    cohort: str
    code: str
    city: str
    state: str
    right_city: bool
    observed: str
    projected: str
    absent: bool
    pages: int

    @property
    def correct(self) -> bool:
        """Measure the next name without conditioning on correct prior decisions."""
        return (self.observed or self.projected) == self.state

    @property
    def transfer(self) -> bool:
        """Repeat the conditional test from the scoring program."""
        return self.right_city and not self.observed


def events(books: Articles, q: Trial) -> list[Event]:
    """Verify all current and carried spellings using their underlying pages."""
    p = q.initial
    source = books.paragraphs(books.by_id(p.page)) if p.page else []
    body = "\n".join(" " + s.casefold() + " " for s in source)
    out = []
    for i, u in enumerate((p.first, p.last)):
        v = q.proposals[i]
        if v.local != local(source, u, ","):
            raise ValueError("Changed same-occurrence name")
        if v.shared:
            page = books.by_id(v.witness)
            if page.page == p.page:
                raise ValueError("Source is the subject page")
            where = ("in", u.name.casefold(), ",", v.shared.casefold())
            if spelling(books.paragraphs(page), where) != v.shared:
                raise ValueError("Changed projection")
        key = q.states[i]
        if key and p.page:
            present = f" {key} " in body
            out.append(
                Event(
                    p.cohort,
                    p.code,
                    u.name.casefold(),
                    key,
                    u.name.casefold() == q.cities.place[i],
                    v.local.casefold(),
                    v.shared.casefold(),
                    not present,
                    v.pages,
                )
            )
    return out


def band(pages: int) -> str:
    """Separate frequent aligned pairs from sparsely supported ones."""
    if pages == 0:
        return "0"
    if pages < 10:
        return "1-9"
    if pages < 100:
        return "10-99"
    return "100+"


def quantify(items: Sequence[Event]) -> None:
    """Show how the denominator changes before and after using the earlier label."""
    total: Totals = Counter()
    by_page: dict[str, Totals] = defaultdict(Counter)
    pairs: Counter[tuple[str, str]] = Counter()
    geography: dict[str, set[str]] = defaultdict(set)
    for x in items:
        if x.transfer:
            geography[x.city].add(x.state)
            pairs[(x.city, x.state)] += 1
    for x in items:
        total["with article"] += 1
        total["city and next right"] += x.correct and x.right_city
        if x.absent:
            total["absent"] += 1
            total["absent given"] += bool(x.observed or x.projected)
            total["absent both right"] += x.correct and x.right_city
            total["absent city right"] += x.right_city
            total["absent next right"] += x.correct
            total["absent no local"] += bool(x.city) and not x.observed
        if x.observed or not x.city:
            continue
        total["no local given city"] += 1
        total["no local next right"] += x.correct
        if x.transfer:
            total["conditional"] += 1
            total["conditional right"] += x.correct
            if len(geography[x.city]) > 1:
                total["several states"] += 1
                total["several right"] += x.correct
            group = by_page[band(x.pages)]
            group["given city"] += 1
            group["right"] += x.correct
    types = {(x.city, x.state) for x in items if x.transfer and x.correct}
    print(
        "conditional pairs",
        len(pairs),
        "different cities",
        len(geography),
        "exact pairs",
        len(types),
    )
    print(dict(total))
    print("support", dict(by_page))
    subset = [x for x in items if x.transfer and x.absent]
    common = Counter((x.city, x.state) for x in subset)
    print(
        "no mention",
        len(subset),
        len({x.code for x in subset}),
        len(common),
        min((x.pages for x in subset), default=0),
        common.most_common(4),
    )


def reanchor(q: Trial, totals: Totals) -> None:
    """After scoring, try the same name elsewhere in the person's article first."""
    if not all(q.states):
        return
    starts = (q.initial.first, q.initial.last)
    original = modified = complete = True
    for i, (s, v) in enumerate(zip(starts, q.proposals, strict=True)):
        city = s.name.casefold() == q.cities.place[i]
        old = v.chosen().casefold() == q.states[i]
        next_name = v.local or v.anywhere or v.shared
        new = next_name.casefold() == q.states[i]
        if city and not v.local:
            totals["nonlocal"] += 1
            totals["nonlocal_gain"] += new and not old
            totals["nonlocal_loss"] += old and not new
        good = city and s.year == q.cities.years[i]
        complete = complete and bool(next_name and s.year)
        original = original and good and old
        modified = modified and good and new
    totals["updated_given"] += complete
    totals["updated_hit"] += modified
    totals["updated_win"] += modified and not original
    totals["updated_loss"] += original and not modified


def summarize() -> None:
    """Count the complete sentence successes involving an absent location name."""
    books = Articles("train")
    entries: dict[str, list[Event]] = defaultdict(list)
    visits: dict[str, Totals] = defaultdict(Counter)
    for q in trials():
        group = q.initial.cohort
        pair = events(books, q)
        reanchor(q, visits[group])
        entries[group].extend(pair)
        if len(pair) == 2 and q.sentence:
            n = visits[group]
            dates = (q.initial.first.year, q.initial.last.year)
            won = (
                all(x.correct and x.right_city for x in pair)
                and dates == q.cities.years
            )
            n["all"] += 1
            n["exact"] += won
            n["needs_projection"] += won and any(not x.observed for x in pair)
            n["absent"] += won and any(x.absent for x in pair)
            n["both_absent"] += won and all(x.absent for x in pair)
    for group in PANELS:
        print(group, dict(visits[group]))
        quantify(entries[group])
    print("pooled concentration")
    quantify(entries[PANELS[0]] + entries[PANELS[1]])


def overlap() -> None:
    """Search complete generated strings including punctuation in all discovery and test-subject articles."""
    proposals: list[tuple[str, bool, Tokens, Tokens]] = []
    for q in trials():
        if q.sentence and all(q.states):
            p = q.initial
            parts = (p.first, p.last)
            places = tuple(x.name.casefold() for x in parts)
            dates = tuple(x.year for x in parts)
            both = tuple(e.chosen().casefold() for e in q.proposals)
            good = (places, dates) == q.cities and both == q.states
            tokens = tuple(q.sentence.casefold().split())
            start = len(tokenize(p.title).split()) + 3
            proposals.append((p.cohort, good, tokens, tokens[start:]))
    queries = {s for _, _, a, b in proposals for s in (a, b)}
    with (DEST / "train.txt").open(encoding="utf-8") as source:
        found = find(source, queries)
    stats: dict[str, Totals] = defaultdict(Counter)
    for group, ok, a, b in proposals:
        for key in (group, group + ("_right" if ok else "_wrong")):
            stats[key]["count"] += 1
            stats[key]["whole"] += a in found
            stats[key]["continuation"] += b in found
    for name, result in stats.items():
        print(name, dict(result))


def deduplicate() -> None:
    """Check the rotation again with only one copy per resulting page, U, V triple."""
    names: dict[str, int] = {}
    matrix = aligned(FILTERED, ",", names)
    observed = []
    for q in trials():
        for i, point in enumerate((q.initial.first, q.initial.last)):
            extension = q.proposals[i]
            city = point.name.casefold()
            if city == q.cities.place[i] and q.states[i] and not extension.local:
                observed.append(
                    (
                        q.initial.cohort,
                        names.get(city, -1),
                        q.states[i],
                        extension.shifted,
                    )
                )
    target = {u for _, u, _, _ in observed}
    counts: dict[int, Counter[int]] = defaultdict(Counter)
    previous = duplicates = 0
    visited = set[tuple[int, int]]()
    for page, u, v in zip(*matrix.displace(), strict=True):
        if previous != page:
            visited.clear()
            previous = page
        if (u, v) in visited:
            duplicates += 1
            continue
        visited.add((u, v))
        if u in target:
            counts[u][v] += 1
    order = list(names)
    answers = {u: order[row.most_common(1)[0][0]] for u, row in counts.items()}
    print("duplicate rotated observations", duplicates)
    report: dict[str, Totals] = defaultdict(Counter)
    for group, u, state, prior in observed:
        new = answers.get(u, "")
        metrics = report[group]
        metrics["events"] += 1
        metrics["changed"] += prior != new
        metrics["prior_exact"] += prior == state
        metrics["deduplicated_exact"] += new == state
    for name, result in report.items():
        print(name, dict(result))


def show(example: str) -> None:
    """Display the original positions, alternatives and supporting discovery page."""
    for q in trials():
        p = q.initial
        if example not in {p.title, p.code}:
            continue
        print(p.title, p.code, "page", p.page)
        print(q.sentence or "Incomplete")
        for i, point in enumerate((p.first, p.last)):
            print(point)
            print(q.proposals[i])
            print("reference", q.cities.place[i], q.states[i], q.cities.years[i])
        return
    raise ValueError("Unknown subject or identifier")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--overlap", action="store_true")
    parser.add_argument("--example")
    parser.add_argument("--deduplicate", action="store_true")
    args = parser.parse_args()
    if args.overlap:
        overlap()
    elif args.deduplicate:
        deduplicate()
    elif args.example:
        show(args.example)
    else:
        summarize()

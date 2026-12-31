"""Score a revision of a whole article, capping credit for repeated paragraphs."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.reuse.background import key
from ai.training.revisions.reuse.exchange import tokens
from ai.training.revisions.reuse.rules import kind
from ai.training.revisions.reuse.writer import rewrite

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.reuse.issue import Written
    from ai.training.revisions.reuse.reveal import Outcome
    from ai.training.revisions.reuse.rules import Draft

type Edits = dict[int, str]


def versions(record: Written, *, paired: bool) -> dict[str, Edits]:
    """Render each distinct assignment only once per row, retaining all decisions."""
    out: dict[str, Edits] = defaultdict(dict)
    for i, d in record.proposals.items():
        old = record.article.following[i]
        row = tokens(old)
        seen = {tuple(a.x for a in d.offers): old}
        for name, words in d.assignments.items():
            if words not in seen:
                seen[words] = key(rewrite(row, d.offers, words))
            if seen[words] != old:
                out[name][i] = seen[words]
    if paired:
        for i, s in record.first_only.items():
            if s != record.article.following[i]:
                out["first_row"][i] = s
    return out


class Count(NamedTuple):
    """Distinct gains and losses, then indicators of membership without quotas."""

    gains: int
    losses: int
    win: int
    lose: int
    both: int
    neither: int

    @property
    def net(self) -> int:
        """Count extra exact rows even if two proposed rewrites coincide."""
        return self.gains - self.losses


class Match:
    """For the blind trial each new row can pay for one occurrence of its text."""

    def __init__(self, old: list[str], truth: list[str], *, paired: bool) -> None:
        """Use the assigned row in the additional history comparison."""
        self.old = old
        self.truth = truth
        self.paired = paired
        self.origin = Counter(old)
        self.goal = Counter(truth)
        self.copy = (
            sum(a == b for a, b in zip(old, truth, strict=True))
            if paired
            else (self.origin & self.goal).total()
        )

    def correct(self, i: int, s: str) -> bool:
        """Test membership without a quota. Report it separately for comparison."""
        return self.truth[i] == s if self.paired else s in self.goal

    def score(self, changes: Edits) -> Count:
        """Compare entire predicted and actual multisets by sparse differences."""
        delta: Counter[str] = Counter()
        win = lose = both = 0
        for i, s in changes.items():
            earlier = self.old[i]
            delta[earlier] -= 1
            delta[s] += 1
            a, b = self.correct(i, earlier), self.correct(i, s)
            win += b and not a
            lose += a and not b
            both += a and b
        gains, losses = win, lose
        if not self.paired:
            gains = losses = 0
            for text, d in delta.items():
                n = self.origin[text]
                x = self.goal[text]
                better = min(n + d, x) - min(n, x)
                gains += max(better, 0)
                losses += max(-better, 0)
        return Count(gains, losses, win, lose, both, len(changes) - win - lose - both)


class Total:
    """Report net gains, article concentration and denial of duplicate credit."""

    def __init__(self) -> None:
        """Initialize the unchanged text comparison separately from alternatives."""
        self.stats: Counter[str] = Counter()
        self.methods: dict[str, Counter[str]] = defaultdict(Counter)
        self.pages: dict[str, Counter[str]] = defaultdict(Counter)

    def article(self, record: Written, match: Match) -> None:
        """Count all questions, including those giving no proposed changes."""
        self.stats.update(
            pages=1,
            asked=len(match.old),
            answered_by_copy=match.copy,
            articles_with_rows=int(bool(match.old)),
            new_rows=len(match.truth),
            opportunities=len(record.proposals),
            positions=sum(len(b.offers) for b in record.proposals.values()),
            with_opportunities=int(bool(record.proposals)),
        )

    def method(self, label: str, values: Count, changed: int) -> None:
        """Keep page-level outcomes and first differences explicit."""
        s = self.methods[label]
        s.update(values._asdict())
        s.update(
            pages=1,
            changed=changed,
            up=int(values.net > 0),
            down=int(values.net < 0),
        )
        s["best"] = max(s["best"], values.net)
        s["worst"] = min(s["worst"], values.net)

    def compare(self, deltas: dict[str, int]) -> None:
        """Compare with the main decision on precisely the same pages."""
        primary = deltas.get("signed", 0)
        for label, d in deltas.items():
            amount = d - primary
            self.pages[label].update(
                extra=amount, up=int(amount > 0), down=int(amount < 0)
            )


def labels(d: Draft, rule: str) -> Iterator[str]:
    """Characterize the changed positions using observations available at issuance."""
    used = [
        (a, p)
        for a, p, w in zip(d.offers, d.independent, d.assignments[rule], strict=True)
        if w != a.x
    ]
    if not used:
        raise ValueError("Empty edit")
    shapes = {kind(a.x, a.y) for a, _ in used}
    yield next(iter(shapes)) if len(shapes) == 1 else "various"
    yield "single" if len(used) == 1 else "multiple"
    if len({a.x for a, _ in used}) > 1:
        yield "distinct"
    if all(p.same == 0 for _, p in used):
        yield "new_exchange"
    if all(p.total > 0 and p.other != a.y for a, p in used):
        yield "against_other"
    if all(a.votes >= 2 for a, _ in used):
        yield "several"
    if any(len(a.x) != len(a.y) for a, _ in used):
        yield "width"
    if all(a.best.touch == 0 for a, _ in used):
        yield "no_adjacent"


class Report:
    """Accumulate main whole-row counts, plus explicit descriptive cuts."""

    def __init__(self) -> None:
        """Keep pages from different periods separate to expose extraction changes."""
        self.parts: dict[str, Total] = defaultdict(Total)
        self.details: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
        self.cases: Counter[tuple[str, str, str]] = Counter()

    def details_for(self, label: str, edits: Edits, m: Match, record: Written) -> None:
        """Ask which changed paragraphs appear in the answer without quota sharing."""
        for k, (i, s) in enumerate(edits.items()):
            old = m.old[i]
            a, b = m.correct(i, old), m.correct(i, s)
            outcome = "both" if a and b else "gain" if b else "loss" if a else "neither"
            d = record.proposals[i]
            groups = list(labels(d, label))
            if k == 0:
                groups.append("first_per_page")
            seen_old = m.old.count(old) > 1 or old == key(
                record.article.head.passage.old
            )
            visible = m.truth[:i] if m.paired else []
            if (
                not seen_old
                and s not in m.origin
                and s not in visible
                and s != key(record.article.head.passage.old)
                and s != key(record.article.head.passage.new)
            ):
                groups.append("fresh_on_page")
            for g in groups:
                self.details[(label, g)][outcome] += 1
            if label == "signed":
                signature = "|".join(
                    sorted(
                        {
                            f"{key(a.x)} → {key(a.y)}"
                            for a, c in zip(d.offers, d.assignments[label], strict=True)
                            if a.x != c
                        }
                    )
                )
                self.cases[(label, signature, outcome)] += 1

    def page(self, record: Written, truth: Outcome, *, paired: bool) -> None:
        """Retain a complete ledger of opportunities and sparse signed changes."""
        match = Match(record.article.following, truth.body, paired=paired)
        sections = (self.parts["all"], self.parts[truth.period])
        for t in sections:
            t.article(record, match)
        if not record.proposals:
            return
        predicted = versions(record, paired=paired)
        names = set(next(iter(record.proposals.values())).assignments)
        if paired:
            names.add("first_row")
        deltas = dict.fromkeys(names, 0)
        for rule, edits in predicted.items():
            counts = match.score(edits)
            deltas[rule] = counts.net
            for t in sections:
                t.method(rule, counts, len(edits))
            if rule in {"signed", "extend", "repeated", "again", "union", "consensus"}:
                self.details_for(rule, edits, match, record)
        for t in sections:
            t.compare(deltas)

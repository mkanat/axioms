"""Check which instance keeps X when another adopts Y on the very same page."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.reuse.background import key
from ai.training.revisions.reuse.exchange import END, START, columns, tokens
from ai.training.revisions.reuse.rules import kind, letters

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.revisions.reuse.exchange import Words
    from ai.training.revisions.reuse.issue import Written
    from ai.training.revisions.reuse.reveal import Outcome
    from ai.training.revisions.reuse.rules import Prior
    from ai.training.revisions.reuse.writer import Offer


def whole(rows: Iterable[str]) -> str:
    """Preserve word and paragraph boundaries even for single-token rows."""
    return " " + " ".join(f"{START} {s} {END}" for s in rows) + " "


def _unique(text: str, pattern: str) -> bool:
    i = text.find(pattern)
    return i >= 0 and text.find(pattern, i + 1) < 0


class Trial(NamedTuple):
    """One target word or collection with k positions on each side."""

    row: int
    a: Offer
    prior: Prior
    before: str
    after: str

    def outcome(self, old: str, new: str) -> int:
        """Require a unique exact slot in both versions, excluding competing spells."""
        if self.after in old or not _unique(old, self.before):
            return -1
        if self.before in new:
            return 0 if self.after not in new and _unique(new, self.before) else -1
        return 1 if _unique(new, self.after) else -1

    def scores(self) -> dict[str, int]:
        """Calculate the measures for each use independently of its outcome."""
        best = self.a.best
        c = self.a.contrast
        if self.a.observed - self.a.opposed != c.same:
            raise ValueError("Inconsistent signed difference")
        return {
            "difference": c.same,
            "d_left": c.left,
            "d_right": c.same - c.left,
            "d_adjacent": c.adjacent,
            "d_near": c.near,
            "d_far": c.same - c.near,
            "d_unsigned": c.unsigned,
            "d_anywhere": c.anywhere,
            "d_reflected": c.reflected,
            "d_rotated": c.rotated,
            "new": self.a.observed,
            "avoided": -self.a.opposed,
            "signed": best.same,
            "left": best.left,
            "right": best.same - best.left,
            "adjacent": best.touch,
            "near": best.near,
            "far": best.same - best.near,
            "unsigned": best.unsigned,
            "anywhere": best.anywhere,
            "reflected": best.flipped,
            "rotated": best.shifted,
            "earlier_row": -self.row,
            "earlier_in_row": -self.a.i,
        }


def trial(site: tuple[int, Offer, Prior], words: Words, k: int) -> Trial:
    """Extract exactly the local surroundings the old author used."""
    row, a, prior = site
    lhs, rhs = columns(words, a.i, len(a.x))
    left = " " + key(tuple(reversed(lhs[:k]))) + " "
    right = " " + key(rhs[:k]) + " "
    return Trial(row, a, prior, left + key(a.x) + right, left + key(a.y) + right)


class Comparison(NamedTuple):
    """One confirmed replacement and one confirmed unchanged occurrence."""

    yes: Trial
    no: Trial

    def signed(self) -> dict[str, int]:
        """Positive means the changed use earned higher support. Zero is a tie."""
        gains = self.yes.scores()
        for name, k in self.no.scores().items():
            gains[name] = int(gains[name] > k) - int(gains[name] < k)
        return gains


class First:
    """Retain just the first opposed pair of uses for an exchange."""

    def __init__(self) -> None:
        """Use the order of the old article to resolve all choices of examples."""
        self.answered: set[tuple[Words, Words]] = set()
        self.open: dict[tuple[Words, Words], tuple[Trial, int]] = {}

    def consider(self, t: Trial, state: int) -> Comparison | None:
        """Form a comparison when the first example of the other outcome arrives."""
        relation = t.a.x, t.a.y
        if relation in self.answered or state < 0:
            return None
        if relation not in self.open:
            self.open[relation] = t, state
            return None
        original, answer = self.open[relation]
        if state == answer:
            return None
        self.answered.add(relation)
        return Comparison(t, original) if state else Comparison(original, t)


def _groups(t: Comparison, truth: Outcome) -> Iterator[str]:
    yield "first"
    yield truth.period
    a, b = t.yes.a, t.no.a
    yield kind(a.x, a.y)
    if all(word.isalpha() for word in (*a.x, *a.y)):
        yield "words"
    if not t.yes.prior.same:
        yield "new_exchange"
    if t.yes.row == t.no.row:
        yield "same_row"
    if a.best.near == b.best.near:
        yield "near_tie"
    if a.best.touch == b.best.touch:
        yield "adjacent_tie"
    if a.contrast.near == b.contrast.near:
        yield "d_near_tie"
    if a.contrast.adjacent == b.contrast.adjacent:
        yield "d_adjacent_tie"
    if a.new_x:
        yield "both_earlier"


class Rivals:
    """Hold X and both flanks fixed when the background proposes a different Z."""

    def __init__(self, result: dict[str, Counter[str]]) -> None:
        """Track the first conflict on a page before any answer is known."""
        self.result = result
        self.first = True

    def compare(
        self, use: Trial, row: Words, versions: tuple[str, str], *, signed: bool
    ) -> None:
        """Keep X as a third possible outcome and reject every ambiguous placement."""
        a, p = use.a, use.prior
        if not p.other or p.other == a.y:
            return
        z = trial((use.row, a._replace(y=p.other), p), row, 2).after
        old, new = versions
        result = "unresolved"
        if use.after not in old and z not in old and _unique(old, use.before):
            found = [
                (name, t)
                for name, t in (("x", use.before), ("y", use.after), ("z", z))
                if t in new
            ]
            if len(found) == 1 and _unique(new, found[0][1]):
                result = found[0][0]
        groups = ["all", "attested" if p.same else "unseen"]
        if self.first:
            groups.append("first")
            self.first = False
        if signed:
            groups.append("signed")
        if all(w.isalpha() for w in (*a.x, *a.y, *p.other)):
            groups.append("words")
        if len({letters(v) for v in (a.x, a.y, p.other)}) == 3:
            groups.append("distinct_forms")
        for g in groups:
            self.result[g][result] += 1


class Local:
    """Measure local adoption separately from exact whole-paragraph construction."""

    def __init__(self) -> None:
        """Distant changes to the target may still leave an exact local answer."""
        self.rivals: dict[str, Counter[str]] = defaultdict(Counter)
        self.portion: Counter[tuple[str, int]] = Counter()
        self.arm: Counter[tuple[str, str, int, int]] = Counter()

    def contest(self, scope: str, comparison: Comparison) -> None:
        """Keep every method's wins, ties and losses paired with the main rule."""
        scores = comparison.signed()
        for label, k in scores.items():
            self.arm[(scope, label, scores["difference"], k)] += 1

    def _count(
        self, k: int, pair: Comparison, counted: set[int], truth: Outcome
    ) -> None:
        if k == 2:
            self.contest("by_relation", pair)
        if k in counted:
            return
        counted.add(k)
        if k == 2:
            for g in _groups(pair, truth):
                self.contest(g, pair)
        else:
            self.contest(f"flank_{k}", pair)

    def _adoption(
        self,
        mark: Trial,
        current: tuple[int, Words],
        versions: tuple[str, str],
        choices: dict[str, Words],
    ) -> None:
        original = mark.a
        state, row = current
        matches = {original.y: state}
        for label, y in choices.items():
            if y == original.x:
                continue
            if y not in matches:
                alternative = trial(
                    (mark.row, original._replace(y=y), mark.prior), row, 2
                )
                matches[y] = alternative.outcome(*versions)
            self.portion[(label, matches[y])] += 1

    def page(self, record: Written, truth: Outcome, *, paired: bool) -> None:
        """Ask which two-slot contexts survived or transferred to the new text."""
        if not record.proposals:
            return
        rivals = Rivals(self.rivals)
        body = record.article.following
        full = whole(body), whole(truth.body)
        first = {k: First() for k in (1, 2, 3)}
        counted = set()
        for i, reply in record.proposals.items():
            versions = (whole((body[i],)), whole((truth.body[i],))) if paired else full
            row = tokens(body[i])
            for j, (a, p) in enumerate(
                zip(reply.offers, reply.independent, strict=True)
            ):
                for k, cases in first.items():
                    mark = trial((i, a, p), row, k)
                    observed = mark.outcome(*versions)
                    self.portion[(f"all_{k}", observed)] += 1
                    if k == 2:
                        rivals.compare(
                            mark,
                            row,
                            versions,
                            signed=reply.assignments["signed"][j] == a.y,
                        )
                        self._adoption(
                            mark,
                            (observed, row),
                            versions,
                            {
                                label: chosen[j]
                                for label, chosen in reply.assignments.items()
                            },
                        )
                    contest = cases.consider(mark, observed)
                    if contest is not None:
                        self._count(k, contest, counted, truth)

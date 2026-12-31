"""Compare two questions on the same words without letting either affect the writer."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.data import fold, requests
from ai.training.inquiries.score import truth
from ai.training.inquiries.silence.gates import METHODS
from ai.training.inquiries.silence.issue import mark, read

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.inquiries.data import Prompt, Words
    from ai.training.inquiries.score import Gold, Tables, Tally
    from ai.training.inquiries.silence.gates import Trial


class Question(NamedTuple):
    """Carry the passage key and verdict with a separate answer set for measurement."""

    first: str
    answers: tuple[Words, ...]
    trial: Trial
    response: Words = ()

    @property
    def n(self) -> int:
        """Number of positions in the question."""
        return self.trial.counts["n"]

    @property
    def missed(self) -> tuple[int, int]:
        """The counts absent from P and absent among retained positions."""
        c = self.trial.counts
        return c["absent"], c["missing"]

    def passed(self, k: str) -> bool:
        """Check whether rule k found a reason to stay silent."""
        return not self.trial.refusals[k]


type Groups = dict[tuple[int, int], list[Question]]


def valid(t: Trial) -> bool:
    """Require the implied set relations, including at separately repeated words."""
    a = t.refusals
    v = {k: set(p) for k, p in a.items()}
    if any(tuple(sorted(v[k])) != p for k, p in a.items()):
        return False
    n = t.counts["n"]
    if any(i < 0 or i >= n for k, p in a.items() if k != "none" for i in p):
        return False
    checks = (
        a["none"] == (-1,),
        not a["all"],
        v["conflict"] == v["somewhere"] | v["elsewhere"],
        v["somewhere"] <= v["bag"] <= v["missing"],
        v["joint"] == v["missing"] | v["conflict"],
        v["conflict"] <= v["common"] <= v["any"],
        v["always"] <= v["conflict"],
        v["somewhere"] <= v["either"] <= v["independent"] <= v["conflict"],
        v["exchange"] <= v["mutual"] <= v["conflict"],
        v["local"] <= v["common"],
        v["rotated"] <= v["common"],
        v["unseen"] <= v["any"] - v["common"],
        len(v["missing"]) == t.counts["missing"],
        len(v["conflict"]) == t.counts["joint_failed"],
    )
    return all(checks)


def cases(split: str) -> Iterator[tuple[Prompt, Gold, Trial]]:
    """Check publication and ordering before counting a single outcome."""
    seen: dict[str, Trial] = {}
    for q, g, (key, t) in zip(requests(split), truth(split), read(split), strict=True):
        if mark(q) != key or len(q.question) != t.counts["n"]:
            raise ValueError("Different openings")
        if not valid(t) or seen.setdefault(key, t) != t:
            raise ValueError("Inconsistent decisions")
        yield q, g, t


def group(rows: Iterator[tuple[Prompt, Gold, Trial]]) -> Groups:
    """Collect questions for direct same-passage comparisons."""
    result: Groups = defaultdict(list)
    bodies: dict[tuple[int, int], Words] = {}
    for q, g, t in rows:
        where = g.article, g.row
        if bodies.setdefault(where, q.passage) != q.passage:
            raise ValueError("Mixed passage")
        result[where].append(Question(fold(q.question)[0], g.answers, t))
    return result


def strata(a: Question, b: Question) -> Iterator[str]:
    """Use only prompt characteristics to tighten a positive-negative pairing."""
    yield "all"
    if a.n == b.n:
        yield "length"
    if a.first == b.first:
        yield "first"
    if a.missed[1] == b.missed[1] == 0:
        yield "retained_present"
    if a.missed[0] == b.missed[0] == 0:
        yield "all_present"
    x, y = a.trial.counts, b.trial.counts
    if x["novel"] == y["novel"] == 0:
        yield "known"
    if a.missed == b.missed:
        yield "matched"
        if a.n == b.n:
            yield "matched_length"
        if a.first == b.first:
            yield "matched_first"
        if x["eligible"] and y["eligible"]:
            yield "matched_active"
        if x["eligible"] == y["eligible"]:
            yield "matched_eligible"
        if x["novel"] == y["novel"] == 0:
            yield "matched_known"
        if a.missed[1] == 0:
            yield "matched_present"


def separate(rows: list[Question]) -> Iterator[tuple[str, Question, Question]]:
    """Retain every cross pair and its direction in the same order."""
    positive = [a for a in rows if a.answers]
    negative = [a for a in rows if not a.answers]
    for a, b in product(positive, negative):
        for scope in strata(a, b):
            yield scope, a, b


def ballot(a: Question, b: Question, k: str, counts: Tally) -> None:
    """Count wins, losses, ties and relative differences at the same pair."""
    selected = a.passed("conflict") - b.passed("conflict")
    positive = a.passed(k)
    negative = b.passed(k)
    d = positive - negative
    if not counts:
        counts["first_win"] = int(d > 0)
        counts["first_loss"] = int(d < 0)
        counts["first_tie"] = int(d == 0)
    counts["pairs"] += 1
    counts["wins"] += d > 0
    counts["losses"] += d < 0
    counts["both"] += positive and negative
    counts["neither"] += not positive and not negative
    counts["conflict_better"] += selected > d
    counts["conflict_worse"] += selected < d
    counts["net"] += d
    counts["contrast"] += selected - d


def pairs(groups: Groups) -> Tables:
    """Count passage pairs and first opportunities, then article signs."""
    results: Tables = defaultdict(Counter)
    per_article: dict[tuple[str, ...], dict[int, int]] = defaultdict(
        lambda: defaultdict(int)
    )
    for (article, _), items in groups.items():
        local: Tables = defaultdict(Counter)
        for scope, a, b in separate(items):
            for k in METHODS:
                ballot(a, b, k, local[(scope, k)])
        for key, c in local.items():
            net = c["net"]
            t = results[key]
            t.update(c)
            t["passages"] += 1
            t["passage_up"] += net > 0
            t["passage_down"] += net < 0
            per_article[key][article] += net
    for key, t in results.items():
        signs = per_article[key].values()
        t["articles"] = len(signs)
        t["article_up"] = sum(n > 0 for n in signs)
        t["article_down"] = sum(n < 0 for n in signs)
        t["best"] = max(signs)
        t["worst"] = min(signs)
        t["without_best"] = t["net"] - t["best"]
        if t["pairs"] != sum(t[k] for k in ("wins", "losses", "both", "neither")):
            raise ValueError("Omitted pair")
        if t["net"] != t["wins"] - t["losses"] or t["net"] != sum(signs):
            raise ValueError("Gains do not balance")
    return results


def scopes(q: Question) -> Iterator[str]:
    """Distinguish candidates giving a genuine choice from empty agreement sets."""
    yield "all"
    c = q.trial.counts
    if c["eligible"]:
        yield "eligible"
    if c["eligible"] >= 2:
        yield "several"
    if c["missing"] == 0:
        yield "retained_present"
    if c["novel"]:
        yield "unseen"
    if c["order_changed"]:
        yield "rotation_possible"
    if not c["absent"]:
        yield "all_present"
    if not c["joint_failed"]:
        yield "no_conflict"
    if c["displaced"]:
        yield "present_elsewhere"


def permission(groups: Groups) -> Tables:
    """Treat permission as the affirmative vote, even without a proposed answer."""
    output: Tables = defaultdict(Counter)
    for items in groups.values():
        for q in items:
            yes = bool(q.answers)
            for name in scopes(q):
                for label in METHODS:
                    passed = q.passed(label)
                    c = output[(name, label)]
                    c["n"] += 1
                    c["supported"] += yes
                    c["unsupported"] += not yes
                    c["pass_supported"] += yes and passed
                    c["pass_unsupported"] += not yes and passed
                    c["veto_supported"] += yes and not passed
                    c["veto_unsupported"] += not yes and not passed
                    c["right"] += yes == passed
    return output

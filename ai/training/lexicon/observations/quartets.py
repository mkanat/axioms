"""Measure support and opposition in fixed four-way assignments."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.bridges.compare import best, partner, transfers
from ai.training.bridges.propose import apart
from ai.training.bridges.sets import EDGES, ORDERS, STUDY, read
from ai.training.lexicon.observations.labels import rows
from ai.training.lexicon.observations.tally import Tally

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.bridges.compare import Winners
    from ai.training.bridges.sets import Link, Pair, Words
    from ai.training.lexicon.observations.labels import Labels, Marks

type Decisions = dict[Link, Marks]
type Counts = dict[Pair, list[int]]


def beside(labels: Labels, g: Words) -> Iterator[str]:
    """Apply availability checks to whole quartets before looking at a decision."""
    if g.winner < 0:
        return
    yield "unique"
    if apart(g):
        yield "distinct"
    forms = set(g.words)
    if labels.headed(forms):
        yield "entered"
    if labels.available(forms):
        yield "available"
        if labels.same_part(forms):
            yield "shared_part"


def score_anchor(data: Decisions, pos: int, selected: Winners) -> tuple[int, int, int]:
    """Check whether one competing partner is an explicit opposite of the anchor."""
    contrasts = []
    for order in range(3):
        alt = partner(order, pos)
        mark = data[(min(pos, alt), max(pos, alt))]
        contrasts.append(mark.synonym - mark.antonym)
    if 1 not in contrasts or -1 not in contrasts:
        return 0, 0, 0
    return (
        1,
        sum(contrasts[i] == 1 for i in selected) * 6 // len(selected),
        sum(contrasts[i] == -1 for i in selected) * 6 // len(selected),
    )


@dataclass
class Panel:
    """Count shared credit for a rule, with the original share choice as comparator."""

    tally: Tally = field(default_factory=Tally)
    wins: int = 0
    losses: int = 0
    ties: int = 0
    challenges: int = 0
    same: int = 0
    opposed: int = 0

    def add(self, original: Winners, selected: Winners, data: Decisions) -> None:
        """Count the sign of differences before pooling groups."""
        totals = [sum(data[edge].synonym for edge in order) for order in ORDERS]
        delta = sum(totals[i] for i in original) * len(selected) - sum(
            totals[i] for i in selected
        ) * len(original)
        self.wins += delta > 0
        self.ties += delta == 0
        self.losses += delta < 0
        for index in selected:
            for e in ORDERS[index]:
                self.tally.add(data[e], len(selected))
        for anchor in range(4):
            n, a, b = score_anchor(data, anchor, selected)
            self.challenges += n
            self.same += a
            self.opposed += b


def fixed(labels: Labels) -> None:
    """Report exact claims on the original main panel and all preselected groups."""
    Tally.header(
        "sample",
        "panel",
        "rule",
        "share_wins",
        "ties",
        "share_losses",
        "both_choices",
        "picked_syn_x6",
        "picked_ant_x6",
    )
    for sample in STUDY:
        groups: defaultdict[tuple[str, str], Panel] = defaultdict(Panel)
        for g, comparisons in zip(read(sample), transfers(sample), strict=True):
            marks = {(i, j): labels.marks(g.words[i], g.words[j]) for i, j in EDGES}
            rules = {k: best(v) for k, v in comparisons.items()}
            rules["uniform"] = (0, 1, 2)
            if g.winner >= 0:
                if rules["narrow"] != (g.winner,):
                    raise ValueError("Changed original choice")
                rules["crossed"] = tuple(i for i in range(3) if i != g.winner)
            for subset in ("all", *beside(labels, g)):
                if subset == "all" and sample == "main":
                    continue
                for name, wins in rules.items():
                    if subset == "all" and name == "crossed":
                        continue
                    groups[(subset, name)].add(rules["narrow"], wins, marks)
        for (subset, name), c in groups.items():
            c.tally.report(
                sample,
                subset,
                name,
                c.wins,
                c.ties,
                c.losses,
                c.challenges,
                c.same,
                c.opposed,
            )


def popular() -> set[str]:
    """Exclude the twenty most reused words in the decisive sets."""
    freq: Counter[str] = Counter()
    for a, b, c, d, w, _ in rows("quartets"):
        if len(w) == 1:
            freq.update((a, b, c, d))
    return set(sorted(freq, key=lambda x: (-freq[x], x))[:20])


def exposure(counts: Counts, words: list[str], share: str, raw: str) -> None:
    """Count times available and times selected in sixths for each distinct pair."""
    for i, order in enumerate(ORDERS):
        nl = 6 // len(share) if str(i) in share else 0
        nr = 6 // len(raw) if str(i) in raw else 0
        for a, b in order:
            values = counts.setdefault((words[a], words[b]), [0, 0, 0])
            values[0] += 1
            values[1] += nl
            values[2] += nr


def expand(counts: Counts, labels: Labels, panel: str) -> None:
    """Report totals with and without downweighting frequently compared words."""
    scores: defaultdict[tuple[str, str], Tally] = defaultdict(Tally)
    for (x, y), (n, picked, raw) in counts.items():
        marks = labels.marks(x, y)
        for key, amount in (
            ("share", 2 * picked),
            ("crossed", 6 * n - picked),
            ("raw", 2 * raw),
            ("uniform", 4 * n),
        ):
            if amount:
                # First allow weight above one where a pair recurs, then average
                # that pair's weight across all its appearances.
                whole, left = divmod(amount, 12)
                for _ in range(whole):
                    scores[("occurrences", key)].add(marks)
                if left:
                    scores[("occurrences", key)].add(marks, 12, left)
                scores[("distinct", key)].add(marks, 12 * n, amount)
    for (view, rule), tally in sorted(scores.items()):
        tally.report(panel, len(counts), view, rule)


def full(labels: Labels) -> None:
    """Apply assignment checks at the original scale before disjoint selection."""
    omit = popular()
    Tally.header("panel", "pairs", "view", "rule")
    for subset in ("unique", "without20", "all"):
        counts: Counts = {}
        for a, b, c, d, w, r in rows("quartets"):
            words = [a, b, c, d]
            if subset != "all" and len(w) != 1:
                continue
            if subset == "without20" and not omit.isdisjoint(words):
                continue
            exposure(counts, words, w, r)
        expand(counts, labels, subset)

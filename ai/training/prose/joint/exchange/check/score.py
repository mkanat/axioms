"""Recompute every pilot comparison against the raw author's continuations."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.prose.joint.gap.check.bounds import PACKED
from ai.training.prose.joint.gap.check.panels import Panel, Pilot, verify
from ai.training.prose.joint.gap.check.replay import GAP

from .proof import Survey
from .replay import EXCHANGE
from .votes import RECORD, Record

if TYPE_CHECKING:
    from ai.training.prose.joint.gap.check.panels import Event, Groups, Opening
    from ai.training.prose.joint.gap.check.replay import Words


class Comparisons:
    """Check the assignments against all pilot controls at one horizon."""

    def __init__(self, source: Pilot, h: int) -> None:
        """Use the independently checked evidence and complete gap replies."""
        mode = "column" if h == 1 else "whole"
        gap = "firm.column" if h == 1 else "main.whole"
        self.h = h
        self.source = source
        self.survey = Survey(source)
        self.offers = {
            row[0]: Record(*row)
            for row in RECORD.iter_unpack((EXCHANGE / "pilot" / mode).read_bytes())
        }
        self.gap = {
            i: tuple(words)
            for i, *words in PACKED.iter_unpack((GAP / "pilot" / gap).read_bytes())
        }
        self.panels: Groups = defaultdict(Panel)
        self.literal = Panel()
        self.baseline = Panel()
        self.through = Panel()
        self.accepted: set[int] = set()
        self.changed: set[int] = set()

    def add(self, t: Opening) -> None:
        """Select first opportunities before testing the author's remaining length."""
        h = self.h
        literal = self.source.choice(t.one, h)
        gap = self.gap.get(t.i, literal)
        eligible = h == 1 or t.truth[-1] != 0
        if eligible:
            self.literal.add(t.compare(h, literal, literal))
            self.baseline.add(t.compare(h, gap, gap))
        if h == 6:
            self.through.add(t.compare(h, gap, gap))
        a = self.offers.get(t.i)
        if a is None:
            return
        proposal = a.response(self.source)
        raw = self.source.reply(a.raw)
        original = t.compare(h, raw, proposal)
        primary = a.varied == 3
        first = t.page not in self.accepted
        first_change = original.changed and t.page not in self.changed
        if primary:
            self.accepted.add(t.page)
            if first_change:
                self.changed.add(t.page)
            if h == 6:
                self.panels[(h, "through_end", "gap")].add(t.compare(h, gap, proposal))
        if not eligible:
            return
        self.evidence(a, original)
        if not primary:
            return
        # Pilot runs have no separately selected literal or return writer file.
        for name in ("literal", "strong", "returns", "gap"):
            old = gap if name == "gap" else literal
            self.panels[(h, "fallback", name)].add(t.compare(h, old, proposal))
        self.panels[(h, "coverage", "only_here")].add(t.compare(h, literal, proposal))
        self.controls(t, a, proposal, raw)
        conditions = self.conditions(t, a, proposal)
        conditions["first_accepted"] = first
        conditions["first_change"] = first_change
        for name, applies in conditions.items():
            if applies:
                self.panels[(h, "transfer", name)].add(original)

    def evidence(self, a: Record, original: Event) -> None:
        """Compare support across pages, distinct Ys and entire replies."""
        evidence = {
            "all_marked": True,
            "multiple_pages": bool(a.varied & 1),
            "same_full": a.exact_varied == 3,
            "one_witness": a.place == 1,
            "one_page": a.place > 1 and not a.varied & 1,
            "same_y": a.varied == 1,
            "primary": a.varied == 3,
        }
        for key, applies in evidence.items():
            if applies:
                self.panels[(self.h, "evidence", key)].add(original)

    def controls(self, t: Opening, a: Record, proposal: Words, raw: Words) -> None:
        """Hold the original or elected training occurrence fixed."""
        own = self.source.reply(a.site)

        def try_other(x: int) -> Words:
            return tuple(x if w == a.y else w for w in own)

        variants = {
            "winning_site": own,
            "after_vote": tuple(a.raw_x if w == a.raw_y else w for w in raw),
            "earlier": try_other(a.earlier),
        }
        if a.earlier != a.x:
            variants["earlier_distinct"] = try_other(a.earlier)
        if a.other:
            variants["nearest_count"] = try_other(a.other)
            if a.frequency == a.alternative:
                variants["equal_count"] = variants["nearest_count"]
        for name, old in variants.items():
            self.panels[(self.h, "matched", name)].add(t.compare(self.h, old, proposal))

    def conditions(self, t: Opening, a: Record, proposal: Words) -> dict[str, bool]:
        """Recreate novelty, alphabetic status and positional evidence."""
        novel = proposal[-1] != 0 and not self.source.present(proposal)
        returns = [j for j, w in enumerate(self.source.reply(a.site)) if w == a.y]
        missing = [j for j in returns if not self.survey.seen(a.x, a.d + j)]
        first = 0 in returns
        known = a.frequency > 0
        letters = self.source.letters
        both = a.x in letters and a.y in letters
        answer = all(w in letters for w in t.truth[: self.h])
        return {
            "clear": t.clear,
            "author_new_six": t.fresh,
            "proposal_new_six": novel,
            "both_new_six": t.fresh and novel,
            "real_six": t.truth[-1] != 0,
            "alphabetic_x": a.x in letters,
            "alphabetic_xy": both,
            "alphabetic_answer": answer,
            "alphabetic_xy_answer": both and answer,
            "known_x": known,
            "unknown_x": not known,
            "tie": bool(a.tied),
            "untied": not a.tied,
            "repeated_position": len(returns) > 1,
            "gap_before": a.d == t.one.length + 1,
            "gap_within": a.d <= t.one.length,
            "first_marked": first,
            "later_only": not first,
            "new_distance": bool(missing),
            "new_distance_known": bool(missing) and known,
            "new_distance_letters": bool(missing) and known and both,
            "seen_distance": not missing,
            "new_first_distance": 0 in missing,
        }

    def populations(self) -> Groups:
        """Score the corresponding all-opening counts using each fallback."""
        panels = {
            (self.h, "fallback", label): self.literal
            for label in ("literal", "strong", "returns")
        }
        panels[(self.h, "fallback", "gap")] = self.baseline
        if self.h == 6:
            panels[(self.h, "through_end", "gap")] = self.through
        return panels


def score() -> None:
    """Check every named comparison and total, including page signs."""
    data = Pilot()
    column, whole = Comparisons(data, 1), Comparisons(data, 6)
    for opening in data.openings():
        column.add(opening)
        whole.add(opening)
    verify(
        EXCHANGE / "pilot" / "report",
        column.panels | whole.panels,
        column.populations() | whole.populations(),
    )


if __name__ == "__main__":
    score()

"""Enumerate distinct rewrites and select one without a hidden edit budget."""

from __future__ import annotations

from collections import Counter
from itertools import islice, product
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ai.training.allpairs.construction.triples import Context, Marginal
    from ai.training.utterances.changes import Key, Vote
    from ai.training.utterances.observe import Words

type Rule = dict[tuple[int, int, int], int]
type Drafts = dict[str, set[Words]]


def differences(source: Words, draft: Words) -> Words:
    """Return changed positions after the given first word."""
    return tuple(i for i in range(1, len(draft)) if source[i] != draft[i])


class Search:
    """A rule maps an observed change and a later word to its majority outcome."""

    def __init__(
        self,
        votes: dict[Key, Vote],
        paired: dict[Context, int],
        pooled: Marginal,
        changed: Marginal,
    ) -> None:
        """Pool observed transitions for the breadth comparison."""
        self.paired = paired
        self.pooled = pooled
        self.changed = changed
        self.rules: Rule = {}
        counts: dict[int, Counter[int]] = {}
        for (x, y, u, _), vote in votes.items():
            self.rules[(x, y, u)] = vote.word
            if u != vote.word:
                counts.setdefault(u, Counter())[vote.word] += vote.count
        self.common = {
            u: sorted(options, key=lambda w: (-options[w], w))
            for u, options in counts.items()
        }

    def expand(self, source: Words, first: int, mode: str) -> set[Words]:
        """Close over all left-to-right changes. Keeping a token is always legal."""
        partial: set[Words] = {(first,)}
        for old in source[1:]:
            following: set[Words] = set()
            for prefix in partial:
                following.add((*prefix, old))
                answers = self.consult(source, prefix, old, mode)
                if mode == "veto" and len(set(answers)) > 1:
                    continue
                following.update((*prefix, new) for new in answers)
            partial = following
        return partial

    def consult(self, source: Words, prefix: Words, old: int, mode: str) -> list[int]:
        """Read decisions in origin order, including explicit votes to keep."""
        active = prefix[:1] if mode == "direct" else prefix
        answers = [
            self.rules[(x, y, old)]
            for x, y in zip(source, active, strict=False)
            if x != y and (x, y, old) in self.rules
        ]

        if mode in {"priority", "paired", "pooled"}:
            answers.reverse()
        if mode == "pooled" and any(
            self.rules.get((source[0], prefix[0], source[i])) == prefix[i]
            for i in differences(source, prefix)
        ):
            root = (source[0], prefix[0], old)
            if root in self.pooled:
                answers.append(self.pooled[root])
        if mode == "paired":
            for i in differences(source, prefix):
                key = (source[0], prefix[0], source[i], prefix[i], old)
                if key in self.paired:
                    answers.append(self.paired[key])
        return answers

    def choose(
        self, source: Words, first: int, mode: str, *, forced: Words = ()
    ) -> Words:
        """Use the latest applicable decision, optionally vetoing disagreements."""
        prefix = (first, *forced)
        for old in source[len(prefix) :]:
            answers = self.consult(source, prefix, old, mode)
            if answers and (mode != "veto" or len(set(answers)) == 1):
                prefix += (answers[-1],)
            else:
                prefix += (old,)
        return prefix

    def matched(self, source: Words, first: int, paths: set[Words]) -> set[Words]:
        """Use exactly the same site sets and counts but remove conditional identity."""
        sizes = Counter(differences(source, p) for p in paths)
        result: set[Words] = set()
        for sites, count in sizes.items():
            alternatives: list[list[int]] = []
            for i in sites:
                old = source[i]
                direct = self.rules.get((source[0], first, old), old)
                options = self.common[old]
                if direct != old:
                    options = [direct, *(w for w in options if w != direct)]
                alternatives.append(options)
            for replacement in islice(product(*alternatives), count):
                row = [first, *source[1:]]
                for i, new in zip(sites, replacement, strict=True):
                    row[i] = new
                result.add(tuple(row))
        if len(result) != len(paths):
            raise ValueError("Unequal opportunity")
        return result

    def flatten(self, source: Words, paired: Words) -> Words:
        """Preserve all paired sites but drop the second change for word choice."""
        answer = list(paired)
        for i in differences(source, paired):
            if any(
                (source[0], paired[0], source[j], paired[j], source[i]) in self.paired
                for j in differences(source, paired[:i])
            ):
                answer[i] = self.changed[(source[0], paired[0], source[i])]
        return tuple(answer)

    def write(self, source: Words, first: int) -> tuple[Drafts, dict[str, Words]]:
        """Produce all alternatives and one first choice per conditional rule."""
        modes = ("direct", "recursive", "veto", "paired", "pooled")
        drafts = {m: self.expand(source, first, m) for m in modes}
        drafts["single"] = {
            w for w in drafts["direct"] if len(differences(source, w)) <= 1
        }
        drafts["matched"] = self.matched(source, first, drafts["recursive"])
        choices = {m: self.choose(source, first, m) for m in (*modes, "priority")}
        choices["flattened"] = self.flatten(source, choices["paired"])
        choices["matched"] = next(
            iter(self.matched(source, first, {choices["recursive"]}))
        )
        return drafts, choices

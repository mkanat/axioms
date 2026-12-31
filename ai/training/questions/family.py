"""Put a second changed Mass into a novel question or statement."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING, override

from ai.training.corpus.encyclopedia import tokenize
from ai.training.questions.construct import Construct
from ai.training.questions.discover import MIN_MOVE, rows
from ai.training.questions.families import Family, read
from ai.training.questions.panel import WORK, evaluate, pool, priority
from ai.training.questions.run import Observations
from ai.training.questions.score import references
from ai.training.questions.study import Writer, predict

if TYPE_CHECKING:
    from ai.training.questions.panel import Item, Words

CONDITIONS = (
    "signed",
    "unsigned",
    "unplaced",
    "other_end",
    "boundaries",
    "majority",
    "lexical",
    "other_endings",
)
EARLIER = ("test", "challenge", "revision", "fresh")


def fold(tokens: Words) -> Words:
    """Normalize queries exactly like training text."""
    return tuple(w.casefold() for w in tokens)


def draw(book: Observations, family: Family) -> list[Item]:
    """Draw new components in both directions and include requests for no change."""
    used = {uid for name in EARLIER for uid in references(name)}
    all_rows = pool("test")
    sample: list[Item] = []
    for direction, available in all_rows.items():
        groups: dict[str, list[Item]] = defaultdict(list)
        tell = direction == "tell"
        main = family.roots.end if tell else family.roots.middle
        for q in available:
            words = fold(q.text)
            if q.uid in used or (tell and words[0] not in book.mobile):
                continue
            members = [family.parts[w] for w in words if w in family.parts]
            if not members:
                groups["other"].append(q)
            elif len(members) == 1:
                prefix, suffix = members[0]
                if prefix == main:
                    key = "direct" if suffix in family.direct else "additional"
                    groups[key].append(q)
                elif prefix != family.roots.origin:
                    groups["opposite"].append(q)
        sizes = {label: len(batch) for label, batch in groups.items()}
        print(direction, sizes)
        quotas = {
            "additional": sizes["additional"],
            "direct": 476 - sizes["additional"],
            "opposite": 164,
            "other": 160,
        }
        for key, n in quotas.items():
            if not 0 <= n <= sizes[key]:
                raise ValueError("Sample counts have changed")
            sample.extend(
                sorted(groups[key], key=lambda q: priority(f"family/{q.uid}"))[:n]
            )
    return sorted(sample, key=lambda q: priority(f"family/file/{q.uid}"))


class Places:
    """Count each family Mass at signed positions relative to the other Masses."""

    def __init__(
        self, family: Family, *, variant: str = "full", train: bool = True
    ) -> None:
        """Pool observed nonzero offsets in a separate distance zero entry."""
        self.family = family
        self.counts: Counter[tuple[str, str, int, str, str]] = Counter()
        if train:
            for mark in ".?":
                for words, _ in rows(mark, variant):
                    self.observe(words, mark)

    def observe(self, words: Words, mark: str) -> None:
        """Include Start and End as ordinary origins for alignment."""
        for i, x in enumerate(words):
            if x not in self.family.parts:
                continue
            p, f = self.family.parts[x]
            if p == self.family.roots.origin:
                continue
            for j, anchor in enumerate(("<", *words, ">"), start=-1):
                if j == i:
                    continue
                for offset in (i - j, 0):
                    self.counts[(mark, anchor, offset, p, f)] += 1
                    self.counts[(mark, anchor, offset, p, "*")] += 1

    def strength(
        self, token: str, mark: str, anchor: str, distance: int, rule: str
    ) -> int:
        """Measure evidence for one spelling in this column of the matrix."""
        p, f = self.family.parts[token]
        if rule == "other_end":
            mark = "." if mark == "?" else "?"
        if rule == "unplaced":
            distance = 0
        offsets = (distance, -distance) if rule == "unsigned" else (distance,)
        observed = 0
        for d in offsets:
            all_forms = self.counts[(mark, anchor, d, p, "*")]
            same = self.counts[(mark, anchor, d, p, f)]
            if rule == "lexical":
                observed += same
            elif rule == "other_endings":
                observed += all_forms - same
            else:
                observed += all_forms
        return observed

    def change(self, answer: Words, site: int, alternative: str, rule: str) -> bool:
        """Prefer the most one-sided repeatedly witnessed column, then most witnesses."""
        best = (Fraction(0), 0, False)
        votes = 0
        for j, anchor in enumerate(("<", *answer[:-1], ">"), start=-1):
            if site == j or (rule == "boundaries" and anchor not in {"<", ">"}):
                continue
            keep = self.strength(answer[site], answer[-1], anchor, site - j, rule)
            swap = self.strength(alternative, answer[-1], anchor, site - j, rule)
            total = keep + swap
            if total >= MIN_MOVE and keep != swap:
                votes += 1 if swap > keep else -1
                best = max(
                    best, (Fraction(abs(swap - keep), total), total, keep > swap)
                )
        return votes > 0 if rule == "majority" else best[1] > 0 and not best[2]


class FamilyStudy(Writer):
    """Use the earlier combined writer and change at most one additional Mass."""

    def __init__(self, requests: list[Words]) -> None:
        """Fill positions only from training."""
        self.writer = Construct(requests)
        self.family = Family(read(), self.writer.book.usage)
        self.full = Places(self.family)
        self.outside = Places(self.family, variant="outside")

    @override
    def outputs(self, words: Words) -> dict[str, Words]:
        """Check for a single surviving site, then offer all paired controls."""
        source = fold(words)
        answer = self.writer.change(source)
        rules = (
            "base",
            "swap",
            "origin",
            "oriented",
            "direct",
            "restricted",
            "outside",
            *CONDITIONS,
        )
        proposals = dict.fromkeys(rules, answer)
        i = self.family.site(source)
        j = self.family.site(answer)
        if i is None or j is None or source[i] != answer[j]:
            return proposals
        root, ending = self.family.parts[answer[j]]
        u, v, w = self.family.roots
        target = w if answer[-1] == "?" else v
        other = (v if root == w else w) + ending
        if root == u or other not in self.family.parts:
            return proposals
        alternative = (*answer[:j], other, *answer[j + 1 :])
        proposals["swap"] = alternative
        if u + ending in self.family.parts:
            proposals["origin"] = (*answer[:j], u + ending, *answer[j + 1 :])
        if target != root:
            proposals["oriented"] = alternative
            if ending in self.family.direct:
                proposals["direct"] = alternative
        for rule in CONDITIONS:
            if self.full.change(answer, j, other, rule):
                proposals[rule] = alternative
        if ending in self.family.direct:
            proposals["restricted"] = proposals["signed"]
        if self.outside.change(answer, j, other, "signed"):
            proposals["outside"] = alternative
        return proposals


def main() -> None:
    """Prepare the opposite-form panel or apply the same operations to new inputs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    parser.add_argument("sentences", nargs="*")
    args = parser.parse_args()
    if args.sentences:
        examples = [fold(tuple(tokenize(s).split())) for s in args.sentences]
        writer = FamilyStudy(examples)
        for example in examples:
            print(" ".join(example))
            choices = writer.outputs(example)
            for rule in ("base", "oriented", "signed"):
                print(rule, " ".join(choices[rule]) or "—")
        return
    book = Observations("full")
    sample = draw(book, Family(read(), book.usage))
    if not args.collect:
        study = FamilyStudy([fold(q.text) for q in sample])
        predict(sample, study, WORK / "full-family.tsv")
    evaluate("family", sample, collect=args.collect)


if __name__ == "__main__":
    main()

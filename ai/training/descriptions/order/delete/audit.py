"""Recount omissions for a sample using a direct comparison of token strings."""

from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.descriptions.order.delete.prepare import DIRECTORY
from ai.training.descriptions.order.delete.write import STUDIES, Decision, read
from ai.training.descriptions.order.prepare import WORK
from ai.training.descriptions.order.write import data, teaching

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from ai.training.descriptions.order.delete.write import Evidence, Proposal
    from ai.training.descriptions.order.prepare import Order


class EvidenceSet:
    """Count each spelling's use and retain at most two different witnesses."""

    def __init__(self) -> None:
        """Start with no articles and no admissible change."""
        self.total = 0
        self.weighted = 0
        self.types: set[str] = set()

    def add(self, word: str, k: int = 1) -> None:
        """Keep the two counts independent of the size of the witness set."""
        self.total += 1
        self.weighted += k
        if len(self.types) < 2:
            self.types.add(word)

    def transfer(self) -> int:
        """Require at least two different earlier fillings."""
        return self.total if len(self.types) > 1 else 0

    def either(self, opposite: EvidenceSet) -> int:
        """Accept a distance in either direction with the same variation check."""
        return (
            self.total + opposite.total if len(self.types | opposite.types) > 1 else 0
        )


class Independent:
    """Use the sampled queries only to discard unneeded training entries."""

    def __init__(self, questions: Iterable[Proposal]) -> None:
        """Start exact inventories for the supplied bags and any origin."""
        self.bags = {q.known for q in questions}
        self.anchors = {word for bag in self.bags for word in bag}
        self.labels: dict[Order, dict[str, dict[bool, EvidenceSet]]] = defaultdict(
            lambda: defaultdict(lambda: defaultdict(EvidenceSet))
        )
        self.exact: dict[tuple[Order, str, int], EvidenceSet] = defaultdict(EvidenceSet)
        self.generic: dict[tuple[str, int], EvidenceSet] = defaultdict(EvidenceSet)
        self.all: dict[int, EvidenceSet] = defaultdict(EvidenceSet)
        self.rows = 0

    def add(self, words: Order, raw: str) -> None:
        """Count unordered pairs once and add both directions separately."""
        self.rows += 1
        places = dict(zip(words, map(int, raw.split()[::2]), strict=True))
        visible = {word: j for word, j in places.items() if j}
        for a, b in combinations(visible, 2):
            gap = visible[b] - visible[a]
            self.all[gap].add(b)
            self.all[-gap].add(a)
            if a in self.anchors:
                self.generic[(a, gap)].add(b)
            if b in self.anchors:
                self.generic[(b, -gap)].add(a)
        if not 2 <= len(words) <= 7 or sum(w not in self.anchors for w in words) > 1:
            return
        for x in places:
            given = list(words)
            given.remove(x)
            bag = tuple(sorted(given))
            if bag not in self.bags:
                continue
            repeats = words.count(x)
            self.labels[bag][x][x in visible].add(x, repeats)
            if x not in visible:
                continue
            self.exact[(bag, "", visible[x])].add(x, repeats)
            for anchor in visible:
                if anchor != x:
                    self.exact[(bag, anchor, visible[x] - visible[anchor])].add(
                        x, repeats
                    )

    def scan(self, files: Iterable[Path]) -> None:
        """Read each projected training pair exactly once."""
        for file in files:
            with file.open(encoding="utf-8") as stream:
                for row in stream:
                    words, positions = row.split("\t")
                    self.add(tuple(words.split()), positions)

    def support(
        self, bag: Order, anchor: str, base: int, at: list[int]
    ) -> dict[str, int]:
        """Calculate votes for a single distinct origin in literal coordinates."""
        step = at[0] - base
        forward = self.exact[(bag, anchor, step)]
        reverse = self.exact[(bag, anchor, -step)]
        original = self.generic[(anchor, step)]
        reflected = self.generic[(anchor, -step)]
        return {
            "position": forward.transfer(),
            "mirror": reverse.transfer(),
            "unsigned": forward.either(reverse),
            "one": forward.total,
            "free": max(self.exact[(bag, anchor, k - base)].transfer() for k in at),
            "generic": original.transfer(),
            "weighted": forward.weighted if forward.transfer() else 0,
            "generic_mirror": reflected.transfer(),
            "generic_unsigned": original.either(reflected),
            "pooled": self.all[step].transfer(),
        }

    def scores(
        self, bag: Order, positions: dict[str, list[int]], y: str
    ) -> dict[str, Evidence]:
        """Compute all rule priorities for one candidate spelling."""
        used = self.labels.get(bag, {}).get(y, {})
        total = sum(k.total for k in used.values())
        weighted = sum(k.weighted for k in used.values())
        agree = used.get(y in positions, EvidenceSet())
        counts: dict[str, list[int]] = defaultdict(list)
        if y in positions:
            counts["start"].append(self.exact[(bag, "", positions[y][0])].transfer())
            for origin in sorted(set(bag).intersection(positions).difference({y})):
                result = self.support(bag, origin, positions[origin][0], positions[y])
                for rule, value in result.items():
                    counts[rule].append(value)
        weights: dict[str, Evidence] = {
            "literal": (0, 0, 0, total),
            "presence": (0, 0, agree.total, total),
            "inside": (int(bool(total) and y in positions), 0, agree.total, total),
        }
        for rule in (
            "position",
            "mirror",
            "unsigned",
            "one",
            "free",
            "generic",
            "generic_mirror",
            "generic_unsigned",
            "pooled",
            "weighted",
            "start",
        ):
            observations = counts[rule]
            a, b = (
                (agree.weighted, weighted)
                if rule == "weighted"
                else (agree.total, total)
            )
            weights[rule] = (sum(n > 0 for n in observations), sum(observations), a, b)
        return weights

    def check(self, q: Proposal) -> None:
        """Verify strict eligibility, every tie and the selected spelling for each rule."""
        bag = q.known
        seen = self.labels.get(bag, {})
        size = sum(count.total for used in seen.values() for count in used.values())
        if q.observations != size or q.alternatives != len(seen):
            raise ValueError("Different numbers of teaching cases")
        positions: dict[str, list[int]] = defaultdict(list)
        for i, term in enumerate(q.paragraph.split(), 1):
            positions[term].append(i)
        scores = {
            word: self.scores(bag, positions, word)
            for word in seen.keys() | positions.keys()
        }
        ok = sorted(positions[y][0] for y, s in scores.items() if s["position"][0])
        if tuple(ok) != q.licensed:
            raise ValueError("Different signed candidate positions")
        results: dict[str, Decision] = {}
        for method in next(iter(scores.values())):
            ranking = [(values[method], word) for word, values in scores.items()]
            top = max(ranking)[0]
            wins = sorted(w for evidence, w in ranking if evidence == top and any(top))
            results[method] = Decision(wins[0] if wins else "", top, len(wins))
        results["backoff"] = results["position" if seen else "generic"]
        results["combined"] = results["inside" if seen else "generic"]
        results["exchange"] = results[
            "position"
            if seen and not (seen.keys() & positions.keys()) and ok
            else "combined"
        ]
        if results != q.choices:
            for name, decision in results.items():
                if q.choices.get(name) != decision:
                    raise ValueError(
                        f"Disagreement for {name}, {q.choices.get(name)!r} vs {decision!r}"
                    )
            raise ValueError("Extra choices")


def audit(study: str) -> None:
    """Check the regular sample plus the first ten omissions that leave a duplicate."""
    selected: list[Proposal] = []
    repeated = 0
    with (DIRECTORY / f"{data(study)}.gold").open(encoding="utf-8") as gold:
        for item, reference in zip(read(study, DIRECTORY), gold, strict=True):
            raw, chosen, _ = reference.split("\t")
            keep = repeated < 10 and chosen in item.known
            repeated += keep
            if int(raw) % 1009 == 0 or keep:
                selected.append(item)
    independent = Independent(selected)
    independent.scan(teaching(study, WORK))
    for item in selected:
        independent.check(item)
    print(
        study,
        independent.rows,
        "teaching rows",
        len(selected),
        "queries",
        repeated,
        "extra duplicate checks",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=STUDIES)
    audit(parser.parse_args().study)

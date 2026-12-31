"""Discover different ways to express a relation and continue a prompt."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

SOURCE = Path("tmp/symbols/wiki/train.txt")
PROBES = Path(__file__).with_name("probes.tsv")
TEMPLATE = "The capital of [] is"
CONTRAST = "The largest city in [] is"
type Pair = tuple[str, str]
type Bridge = tuple[int, tuple[str, ...]]
type Scores = dict[str, Fraction]


def masses(line: str) -> list[str]:
    """Make one Collection of up to four adjacent initially capitalized words."""
    row: list[str] = []
    for word in line.split():
        if (
            row
            and word[0].isupper()
            and word.isalpha()
            and row[-1][0].isupper()
            and len(row[-1].split()) < 4
        ):
            row[-1] += " " + word
        else:
            row.append(word)
    return row


def adjacent(row: list[str], i: int) -> Iterator[tuple[Bridge, str]]:
    """Report the signed nearest same-shape Collection on each side."""
    for sign in (-1, 1):
        for j in range(i + sign, i + sign * 9, sign):
            if not 0 <= j < len(row):
                break
            if row[j][0].isupper():
                lo, hi = sorted((i, j))
                yield (j - i, tuple(row[lo + 1 : hi])), row[j]
                break


def alignments(row: list[str], anchors: list[str]) -> Iterator[tuple[Bridge, Pair]]:
    """Enumerate candidate intervals from every occurrence of the left anchor."""
    for i, x in enumerate(row):
        if i < len(anchors) or not x[0].isupper():
            continue
        if [m.casefold() for m in row[i - len(anchors) : i]] != anchors:
            continue
        for bridge, y in adjacent(row, i):
            if x != y:
                yield bridge, (x, y)


def learn(
    rows: Iterable[str],
    left: str,
    right: str,
    subjects: set[str],
    *,
    totals: Counter[str] | None = None,
) -> tuple[dict[str, Counter[str]], dict[str, Counter[str]], set[Pair], str]:
    """Choose the most repeated alignment among other subjects only."""
    anchors = left.split()
    counts = Counter(dict.fromkeys(anchors + right.split(), 0))
    direct: dict[str, Counter[str]] = defaultdict(Counter)
    frames: dict[Bridge, Counter[Pair]] = defaultdict(Counter)
    for line in rows:
        text = line.casefold()
        if totals is None:
            counts.update(w for w in text.split() if w in counts)
        if left not in text:
            continue
        for bridge, (x, y) in alignments(masses(line), anchors):
            distance, middle = bridge
            if distance > 0 and " ".join(middle).casefold() == right:
                direct[x][y] += 1
            frames[bridge][(x, y)] += 1
    others = {
        b: {p for p in pairs if p[0] not in subjects} for b, pairs in frames.items()
    }
    frequencies = counts if totals is None else totals
    cue = min(counts, key=lambda w: frequencies[w])
    if not any(others.values()):
        return direct, defaultdict(Counter), set(), cue
    selected = max(others, key=lambda b: len(others[b]))
    order: dict[str, Counter[str]] = defaultdict(Counter)
    for (x, y), n in frames[selected].items():
        if x in subjects:
            order[x][y] = n
    print(
        "discovered",
        selected,
        "from",
        len(others[selected]),
        "distinct pairs, omitted Mass",
        cue,
    )
    return direct, order, others[selected], cue


def cue_positions(row: list[str], cue: str) -> Iterator[tuple[str, int]]:
    """Locate capitalized Collections within five signed positions of a cue."""
    for i, word in enumerate(row):
        if word.casefold() == cue:
            for j in range(max(0, i - 5), min(len(row), i + 6)):
                if i != j and row[j][0].isupper():
                    yield row[j], j - i


@dataclass
class Evidence:
    """Co-presence and intervals in paragraphs lacking the prompt's cue."""

    totals: Counter[str] = field(default_factory=Counter)
    pairs: dict[str, Counter[str]] = field(default_factory=lambda: defaultdict(Counter))
    bridges: dict[Pair, set[Bridge]] = field(default_factory=lambda: defaultdict(set))

    # Each position stores the intersection of all its witnessing paragraphs.
    roles: dict[Pair, dict[int, set[str]]] = field(
        default_factory=lambda: defaultdict(dict)
    )

    def _observe(self, row: list[str], cue: str, present: set[str]) -> None:
        for y, position in cue_positions(row, cue):
            offsets = self.roles[(cue, y)]
            if position in offsets:
                offsets[position].intersection_update(present)
            else:
                offsets[position] = present.copy()

    def collect(self, rows: Iterable[str], subjects: set[str], cues: set[str]) -> None:
        """Keep all same-shape candidates, including ones with no local link."""
        names = {x: " " + x.casefold() + " " for x in subjects}
        for line in rows:
            raw = line.casefold().split()
            found = cues.intersection(raw)
            row = masses(line)
            if found:
                text = " " + " ".join(raw) + " "
                # Exclude X even inside a longer Collection or in another case.
                present = {x for x, name in names.items() if name in text}
                for cue in found:
                    self._observe(row, cue, present)
                continue
            positions = [(i, x) for i, x in enumerate(row) if x[0].isupper()]
            present = {x for _, x in positions}
            self.totals.update(present)
            for x in subjects & present:
                self.pairs[x].update(present - {x})
            for i, x in positions:
                if x in subjects:
                    for bridge, y in adjacent(row, i):
                        if y != x:
                            self.bridges[(x, y)].add(bridge)

    def frequency(self, seeds: set[Pair]) -> Counter[Bridge]:
        """Every distinct seed pair votes once per observed bridge."""
        return Counter(b for p in seeds for b in self.bridges.get(p, ()))

    def scores(self, x: str, weights: Counter[Bridge], cue: str) -> dict[str, Scores]:
        """Compare row counts, position-only controls and transferred bridges."""
        rows: dict[str, Scores] = {
            m: {}
            for m in (
                "presence",
                "intervals",
                "distance",
                "reverse",
                "one_interval",
                "matches",
                "role_presence",
                "transfer",
                "asymmetric",
                "role",
                "separate",
            )
        }
        signed: Counter[int] = Counter()
        for (distance, _), n in weights.items():
            signed[distance] += n
        strongest = max(weights.values(), default=1)
        for y, c in self.pairs[x].items():
            d = self.totals[x] + self.totals[y]
            rows["presence"][y] = Fraction(c, d)
            roles = self.roles.get((cue, y))
            if roles:
                rows["role_presence"][y] = Fraction(
                    c * len(roles), d * (1 + self.totals[y])
                )
            seen = self.bridges.get((x, y))
            if not seen:
                continue
            if any(weights[b] == strongest for b in seen):
                rows["one_interval"][y] = Fraction(c, d * d)
            w = sum(weights[b] for b in seen)
            r = sum(weights[(-i, g)] for i, g in seen)
            asymmetric = sum(weights[(i, g)] for i, g in seen if (-i, g) not in seen)
            if asymmetric:
                rows["asymmetric"][y] = Fraction(asymmetric * c, d * d)
            s = sum(signed[i] for i in {i for i, _ in seen})
            rows["intervals"][y] = Fraction(len(seen) * c, d * d)
            if s:
                rows["distance"][y] = Fraction(s * c, d * d)
            if r:
                rows["reverse"][y] = Fraction(r * c, d * d)
            if w:
                rows["matches"][y] = Fraction(w)
                score = Fraction(w * c, d * d)
                rows["transfer"][y] = score
                if roles:
                    factor = score / (1 + self.totals[y])
                    rows["role"][y] = len(roles) * factor
                    separate = sum(x not in common for common in roles.values())
                    if separate:
                        rows["separate"][y] = separate * factor
        return rows


def by_count(counts: Counter[str]) -> Scores:
    """Prefer Collections with more witnesses."""
    return {w: Fraction(n) for w, n in counts.items()}


@dataclass
class Relation:
    """An order discovered for a particular prefix, with its interval counts."""

    direct: dict[str, Counter[str]]
    order: dict[str, Counter[str]]
    seeds: set[Pair]
    cue: str
    weights: Counter[Bridge] = field(default_factory=Counter)

    @classmethod
    def discover(
        cls,
        rows: Iterable[str],
        template: str,
        subjects: list[str],
        *,
        totals: Counter[str] | None = None,
    ) -> Relation:
        """Use only fixed prompt Masses and the visible subjects."""
        left, right = (s.strip().casefold() for s in template.split("[]"))
        return cls(*learn(rows, left, right, set(subjects), totals=totals))

    def transfer(self, data: Evidence) -> None:
        """Count the other intervals occupied by the same pairs."""
        self.weights = data.frequency(self.seeds)
        print(
            "most shared intervals",
            sorted(self.weights.items(), key=lambda pair: (-pair[1], pair[0]))[:5],
        )

    def predict(
        self, x: str, data: Evidence, comparison: Relation | None = None
    ) -> dict[str, Scores]:
        """Continue the supplied prompt and optionally change the relation."""
        result = {
            "direct": by_count(self.direct[x]),
            "discovered": by_count(self.order[x]),
            **data.scores(x, self.weights, self.cue),
        }
        result["combined"] = (
            result["direct"] or result["discovered"] or result["transfer"]
        )
        result["combined_asymmetric"] = (
            result["direct"] or result["discovered"] or result["asymmetric"]
        )
        if comparison:
            alternatives = data.scores(x, comparison.weights, comparison.cue)
            for method in ("transfer", "asymmetric", "role", "separate"):
                result["other_" + method] = alternatives[method]
        return result


def solve(
    template: str, subjects: list[str], *, contrast: bool = False
) -> Iterator[tuple[str, dict[str, Scores]]]:
    """Only the left and right parts of the prompt and subjects are inputs."""
    with SOURCE.open(encoding="utf-8") as rows:
        target = Relation.discover(rows, template, subjects)
    comparison = None
    seeds = target.seeds.copy()
    cues = {target.cue}
    if contrast:
        with SOURCE.open(encoding="utf-8") as rows:
            comparison = Relation.discover(rows, CONTRAST, subjects)
        cues.add(comparison.cue)
        seeds.update(comparison.seeds)
    data = Evidence()
    with SOURCE.open(encoding="utf-8") as rows:
        data.collect(rows, set(subjects) | {x for x, _ in seeds}, cues)
    if comparison:
        comparison.weights = data.frequency(comparison.seeds)
    target.transfer(data)
    for x in subjects:
        yield x, target.predict(x, data, comparison)


def winners(scores: Scores) -> list[str]:
    """Preserve ties and abstain on empty evidence."""
    top = max(scores.values(), default=0)
    return sorted(y for y, v in scores.items() if v == top)


def evaluate(
    answers: dict[str, str],
    predictions: Iterable[tuple[str, dict[str, Scores]]],
    *,
    details: bool = False,
) -> dict[str, set[str]]:
    """Score every subject and return the hits for post-run checks."""
    correct: dict[str, set[str]] = defaultdict(set)
    counts: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    changes: Counter[str] = Counter()
    for x, result in predictions:
        label = answers[x]
        if details:
            print(x, "expected", label)
        earlier = label in winners(result["transfer"])
        later = label in winners(result["asymmetric"])
        changes["gained"] += later and not earlier
        changes["lost"] += earlier and not later
        if "other_transfer" in result:
            for method in ("transfer", "asymmetric", "role", "separate"):
                left = winners(result[method])
                right = winners(result["other_" + method])
                if left and right:
                    changes[method + "_both"] += 1
                    changes[method + "_same"] += left == right
        for method, scores in result.items():
            top = winners(scores)
            hits = counts[method]
            hits["covered"] += bool(top)
            hits["ties"] += len(top) > 1
            hits["available"] += label in scores
            if label in top:
                correct[method].add(x)
                hits["credit"] += 1 / len(top)
                if " " in label:
                    hits["multi"] += 1 / len(top)
            if details and method in {
                "direct",
                "discovered",
                "transfer",
                "asymmetric",
                "combined",
                "combined_asymmetric",
                "role",
                "separate",
                "other_transfer",
                "other_asymmetric",
                "other_role",
                "other_separate",
            }:
                print("  ", method, top, len(top))
    print(
        "subjects", len(answers), "multiword", sum(" " in y for y in answers.values())
    )
    print("changes in inclusion", dict(changes))
    print("method                 answered ties available credit multi")
    for method, values in counts.items():
        print(
            f"{method:23}{values['covered']:8.0f}{values['ties']:5.0f}"
            f"{values['available']:10.0f}{values['credit']:7.2f}{values['multi']:6.2f}"
        )
    return correct


def main() -> None:
    """Run the blind reference panel or a single marked prompt."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--states", action="store_true", help="Evaluate the state prompts."
    )
    parser.add_argument(
        "--contrast", action="store_true", help="Change the relation for a control."
    )
    parser.add_argument("--details", action="store_true", help="Show each prediction.")
    parser.add_argument("--prompt", help="e.g. The capital of France is")
    args = parser.parse_args()
    if args.prompt:
        if args.states or args.contrast or args.details:
            parser.error("Panel flags cannot accompany a single prompt.")
        prompt = args.prompt
        if "[" not in prompt:
            row = masses(prompt)
            choices = [i for i in range(1, len(row) - 1) if row[i][0].isupper()]
            if len(choices) != 1:
                parser.error("Mark the varying Mass or Collection with brackets.")
            i = choices[0]
            row[i] = "[" + row[i] + "]"
            prompt = " ".join(row)
        before, _, tail = prompt.partition("[")
        subject, bracket, after = tail.partition("]")
        if not bracket or not subject.strip() or not before.strip():
            parser.error("Mark the varying Mass or Collection with brackets.")
        for _, result in solve(before + "[]" + after, [subject]):
            chosen = winners(result["combined"])
            if not chosen:
                print("No witnessed continuation")
            for name in chosen:
                print(before + subject + after, name)
            for method, scores in result.items():
                names = winners(scores)
                print(method, names[:5], len(names))
    else:
        probes = PROBES.with_name("states.tsv") if args.states else PROBES
        answers = dict(
            row.split("\t", 1)
            for row in probes.read_text(encoding="utf-8").splitlines()
        )
        evaluate(
            answers,
            solve(TEMPLATE, list(answers), contrast=args.contrast),
            details=args.details,
        )


if __name__ == "__main__":
    main()

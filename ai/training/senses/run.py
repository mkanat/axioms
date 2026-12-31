"""Compare uses of a fixed spelling, then complete the slots next to it."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path
from statistics import mean
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

DATA = Path("tmp/symbols/brown")
FORM = ("left", "like", "order", "place", "present", "second")
OTHER = (
    "bank",
    "interest",
    "light",
    "long",
    "party",
    "point",
    "power",
    "right",
    "since",
    "state",
)
WORDS = FORM + OTHER

# Positions of other symbols relative to the spelling at zero.
type Row = dict[int, str]
type Origins = dict[tuple[int, str], set[str]]
type Scores = tuple[int | Fraction, ...]
type Predictions = dict[str, Counter[str]]


def row(tokens: Sequence[str], center: int) -> Row:
    """Preserve signed positions, even if two symbols have the same Mass."""
    return {
        i - center: tokens[i]
        for i in range(max(0, center - 3), min(len(tokens), center + 4))
        if i != center
    }


def training(radius: int = 1) -> tuple[dict[str, list[Row]], Origins, set[str]]:
    """Index all observed neighbors and retain whole rows around chosen words."""
    rows: dict[str, list[Row]] = {word: [] for word in WORDS}
    origins: Origins = defaultdict(set)
    vocabulary: set[str] = set()
    for line in (DATA / "train.txt").read_text(encoding="utf-8").splitlines():
        tokens = line.split()
        vocabulary.update(tokens)
        for d in range(1, radius + 1):
            for left, right in zip(tokens[:-d], tokens[d:], strict=True):
                origins[(-d, left)].add(right)
                origins[(d, right)].add(left)
        for i, word in enumerate(tokens):
            if word in rows:
                rows[word].append(row(tokens, i))
    return rows, origins, vocabulary


@dataclass
class Example:
    """One test occurrence, with judgments used only to evaluate comparisons."""

    doc: str
    sentence: int
    context: Row
    first: str
    second: str

    def reading(self, scheme: str) -> str:
        """Select one judgment or require agreement."""
        if scheme == "first":
            return self.first
        if scheme == "second":
            return self.second
        return self.first if self.first == self.second else "?"


def examples() -> dict[str, list[Example]]:
    """Verify that the judgment file covers exactly the specified sample."""
    path = Path(__file__).with_name("judgments.tsv")
    readings: dict[tuple[str, int, int], tuple[str, str]] = {}
    for record in path.read_text(encoding="utf-8").splitlines()[1:]:
        word, line, position, first, second = record.split("\t")
        key = word, int(line), int(position)
        if key in readings or not {first, second} <= set("ab-?"):
            raise ValueError(record)
        readings[key] = first, second
    tests: dict[str, list[Example]] = {word: [] for word in WORDS}
    docs = (DATA / "test.ids").read_text(encoding="utf-8").splitlines()
    lines = (DATA / "test.txt").read_text(encoding="utf-8").splitlines()
    for n, (doc, line) in enumerate(zip(docs, lines, strict=True)):
        tokens = line.split()
        for word in tests.keys() & set(tokens[1:-1]):
            i = tokens.index(word, 1)
            tests[word].append(
                Example(doc, n, row(tokens, i), *readings.pop((word, n, i)))
            )
    if readings:
        raise ValueError("Unexpected judgments")
    return tests


def overlap[T](a: set[T], b: set[T]) -> Fraction:
    """Return the fraction of distinct possibilities that occur in both sets."""
    common = len(a & b)
    return Fraction(common, len(a) + len(b) - common or 1)


def width(a: set[str], b: set[str]) -> Fraction:
    """Compare only set sizes, ignoring which symbols are shared."""
    return Fraction(min(len(a), len(b)), max(1, len(a), len(b)))


@dataclass
class Evidence:
    """Preserve both the combined constraints and the two individual columns."""

    context: Row
    witnesses: set[int]
    left: set[str]
    right: set[str]
    reversed_left: set[str]
    reversed_right: set[str]

    def compare(self, other: Evidence) -> Scores:
        """Return five criteria for a Similarity decision and two controls."""
        return (
            len(set(self.context.values()) & set(other.context.values())),
            len(self.context.items() & other.context.items()),
            overlap(self.witnesses, other.witnesses),
            overlap(self.left & self.right, other.left & other.right),
            (overlap(self.left, other.left) + overlap(self.right, other.right)) / 2,
            (width(self.left, other.left) + width(self.right, other.right)) / 2,
            (
                overlap(self.reversed_left, other.reversed_left)
                + overlap(self.reversed_right, other.reversed_right)
            )
            / 2,
        )


@dataclass
class Matrix:
    """Training observations for one Mass, with alternatives cached as needed."""

    word: str
    rows: list[Row]
    origins: Origins
    _alternatives: Origins = field(default_factory=dict)

    def alternatives(self, position: int, origin: str) -> set[str]:
        """Find other Masses observed in the pivot's place relative to an origin."""
        key = position, origin
        if key not in self._alternatives:
            self._alternatives[key] = self.origins.get(key, set()) - {self.word}
        return self._alternatives[key]

    def evidence(self, context: Row) -> Evidence:
        """Align by Mass, then inspect substitutions permitted by Mobility."""
        return Evidence(
            context,
            {i for i, t in enumerate(self.rows) if t.items() & context.items()},
            self.alternatives(-1, context[-1]),
            self.alternatives(1, context[1]),
            self.alternatives(1, context[-1]),
            self.alternatives(-1, context[1]),
        )

    def complete(self, visible: Row, gap: int) -> Predictions:
        """Ask for an alphabetic neighbor at -1 or +1. Keep counts of witnesses."""
        if gap in visible or gap not in {-1, 1}:
            raise ValueError("Remove exactly the requested neighbor")
        counts: Predictions = {
            rule: Counter() for rule in ("pool", "any", "far", "near")
        }
        by_opposite: dict[str, Counter[str]] = defaultdict(Counter)
        for t in self.rows:
            if gap not in t or not t[gap].isalpha():
                continue
            fill = t[gap]
            counts["pool"][fill] += 1
            agreements = t.items() & visible.items()
            if agreements:
                counts["any"][fill] += 1
            if any(d != 2 * gap for d, _ in agreements):
                counts["far"][fill] += 1
            if any(d == 2 * gap for d, _ in agreements):
                counts["near"][fill] += 1
            if -gap in t:
                by_opposite[t[-gap]][fill] += 1

        cue = visible[-gap]
        counts["opposite"] = by_opposite.get(cue, Counter())
        counts["transfer"] = counts["opposite"].copy()
        if not counts["opposite"]:
            alternatives = self.alternatives(-gap, cue)
            similarities = {
                mass: overlap(alternatives, self.alternatives(-gap, mass))
                for mass in by_opposite
            }
            best = max(similarities.values(), default=Fraction())
            for mass, similarity in similarities.items():
                if best > 0 and similarity == best:
                    counts["transfer"].update(by_opposite[mass])
        return counts


@dataclass
class Decisions:
    """Accumulate paired choices for one spelling and one focal reading."""

    n: int = 0
    wins: Counter[int] = field(default_factory=Counter)
    ties: Counter[int] = field(default_factory=Counter)

    def add(self, same: Scores, different: Scores) -> None:
        """Compare each criterion separately, recording indifference explicitly."""
        self.n += 1
        for i, (a, b) in enumerate(zip(same, different, strict=True)):
            if a > b:
                self.wins[i] += 1
            elif a == b:
                self.ties[i] += 1


def triples(
    tests: list[Example], scheme: str, label: str
) -> Iterator[tuple[int, int, int]]:
    """Compare two matching uses with a differing use in three source documents."""
    labels = [t.reading(scheme) for t in tests]
    same = [i for i, s in enumerate(labels) if s == label]
    different = [i for i, s in enumerate(labels) if s in "ab" and s != label]
    for (i, j), k in product(permutations(same, 2), different):
        if len({tests[i].doc, tests[j].doc, tests[k].doc}) == 3:
            yield i, j, k


def decisions(
    tests: list[Example], evidence: list[Evidence], fills: list[dict[int, Predictions]]
) -> dict[str, list[Decisions]]:
    """Ask every eligible three-document question, balancing the two readings."""
    pairs = {
        (i, j): a.compare(b) for (i, a), (j, b) in permutations(enumerate(evidence), 2)
    }
    groups: dict[str, list[Decisions]] = defaultdict(list)
    for scheme in ("agreed", "first", "second"):
        for label in "ab":
            results: dict[str, Decisions] = defaultdict(Decisions)
            for i, j, k in triples(tests, scheme, label):
                positive, negative = pairs[(i, j)], pairs[(i, k)]
                results[scheme].add(positive, negative)
                if scheme != "agreed":
                    continue
                if not positive[1] and not negative[1]:
                    results["no_signed_match"].add(positive, negative)
                if not positive[0] and not negative[0]:
                    results["disjoint"].add(positive, negative)

                # Would masking i favor j's word over k's in the same slot?
                for gap, predictions in fills[i].items():
                    if gap not in fills[j] or gap not in fills[k]:
                        continue
                    b, c = tests[j].context[gap], tests[k].context[gap]
                    support_b = tuple(counts[b] for counts in predictions.values())
                    support_c = tuple(counts[c] for counts in predictions.values())
                    results["exchange"].add(support_b, support_c)
                    if tests[i].context[gap] not in {b, c}:
                        results["other_fill"].add(support_b, support_c)
            for group, result in results.items():
                groups[group].append(result)
    return {
        name: directions for name, directions in groups.items() if len(directions) == 2
    }


def report(title: str, groups: list[Decisions], columns: int) -> None:
    """Average each direction equally within each spelling, then average spellings."""
    if not groups:
        print(title, "insufficient documents")
        return
    print(
        title,
        len(groups) // 2,
        sum(g.n for g in groups),
        *(
            f"{mean((g.wins[i] + 0.5 * g.ties[i]) / g.n for g in groups):.4f}"
            f"/{mean(g.ties[i] / g.n for g in groups):.4f}"
            for i in range(columns)
        ),
    )


@dataclass
class Fills:
    """Count coverage and exact completions with equal credit for ties."""

    n: int = 0
    supported: int = 0
    contains: int = 0
    ties: int = 0
    credit: Fraction = Fraction()

    def add(self, actual: str, counts: Counter[str], pool: Counter[str]) -> None:
        """Fall back to pooling if no training row supports the requested rule."""
        self.n += 1
        self.supported += bool(counts)
        usable = counts or pool
        self.contains += actual in usable
        high = max(usable.values(), default=0)
        winners = {x for x, n in usable.items() if n == high}
        self.ties += len(winners) > 1
        if actual in winners:
            self.credit += Fraction(1, len(winners))


def complete(
    matrix: Matrix, items: list[Example], vocabulary: set[str], fills: dict[str, Fills]
) -> tuple[list[dict[int, Predictions]], int]:
    """Mask each alphabetic neighbor separately before consulting the matrix."""
    unseen = 0
    issued: list[dict[int, Predictions]] = []
    for t in items:
        answers: dict[int, Predictions] = {}
        for gap in (-1, 1):
            visible = t.context.copy()
            actual = visible.pop(gap)
            if not actual.isalpha():
                continue
            unseen += actual not in vocabulary
            predictions = matrix.complete(visible, gap)
            pool = predictions["pool"]
            for rule, counts in predictions.items():
                fills[rule].add(actual, counts, pool)
            if not predictions["opposite"] and predictions["transfer"]:
                for rule in ("pool", "transfer"):
                    fills[f"new_{rule}"].add(actual, predictions[rule], pool)
            answers[gap] = {
                rule: counts or pool for rule, counts in predictions.items()
            }
        issued.append(answers)
    return issued, unseen


def main() -> None:
    """Report the same tests for all fixed spellings and both judgments."""
    rows, origins, vocabulary = training()
    tests = examples()
    print(
        "judgments",
        Counter((t.first, t.second) for group in tests.values() for t in group),
    )
    totals: dict[str, list[Decisions]] = defaultdict(list)
    fills: dict[str, Fills] = defaultdict(Fills)
    unseen = 0
    print(
        "spelling words triples nearby signed witnesses intersection separate widths reversed (score/ties)"
    )
    for word, items in tests.items():
        matrix = Matrix(word, rows[word], origins)
        issued, unknown = complete(matrix, items, vocabulary, fills)
        unseen += unknown
        evidence = [matrix.evidence(t.context) for t in items]
        groups = decisions(items, evidence, issued)
        report(word, groups.get("agreed", []), 7)
        family = "form" if word in FORM else "other"
        for scheme, results in groups.items():
            totals[scheme].extend(results)
            totals[f"{scheme}_{family}"].extend(results)
    for scheme, results in totals.items():
        if not scheme.startswith(("exchange", "other_fill")):
            report(scheme, results, 7)
    print("spelling words comparisons pool any far near opposite transfer (score/ties)")
    for scheme, results in totals.items():
        if scheme.startswith(("exchange", "other_fill")):
            report(scheme, results, 6)
    print("unseen targets", unseen)
    print("rule cases supported contains ties credit accuracy")
    for rule, f in fills.items():
        print(
            rule,
            f.n,
            f.supported,
            f.contains,
            f.ties,
            f"{float(f.credit):.3f}",
            f"{float(f.credit / f.n):.4f}",
        )


if __name__ == "__main__":
    main()

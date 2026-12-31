"""Compare two uses of one spelling on the precomputed, anonymous book evidence."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from math import comb
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.entries.markup.scan import read as templates
from ai.training.lexicon.observations.labels import different
from ai.training.lexicon.observations.senses.assign import copies, frequencies, selected
from ai.training.lexicon.observations.senses.cases import digest
from ai.training.lexicon.observations.senses.decide import matches
from ai.training.lexicon.observations.senses.propose import proposals
from ai.training.lexicon.observations.senses.questions import ask, material, questions
from ai.training.lexicon.observations.senses.screen import WORK, ids
from ai.training.lexicon.observations.senses.training import TRAIN, numbers

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.lexicon.observations.senses.assign import Choice
    from ai.training.lexicon.observations.senses.cases import Example
    from ai.training.lexicon.observations.senses.decide import Result
    from ai.training.lexicon.observations.senses.propose import Proposals
    from ai.training.lexicon.observations.senses.questions import Ask

type Signs = dict[str, int]
type Table = dict[tuple[str, str, str, str], Count]


def common(terms: set[str]) -> set[str]:
    """Locate the twenty most frequent alphabetic origins in the whole training table."""
    alpha = (TRAIN / "alpha.bin").read_bytes()
    exposure = numbers(TRAIN / "exposure.bin")
    frequent = sorted(
        (n for a, n in zip(alpha, exposure, strict=True) if a), reverse=True
    )[:21]
    if frequent[19] == frequent[20]:
        raise ValueError("Tie at the frequency boundary")
    return {
        w
        for w, i in ids(terms).items()
        if i < len(alpha) and exposure[i] >= frequent[19]
    }


class Trial(NamedTuple):
    """One scored comparison with ordered occurrences and partner identities."""

    row: Choice
    a: Example
    b: Example

    @property
    def head(self) -> str:
        """The common spelling."""
        return self.a.head

    @property
    def partners(self) -> tuple[str, ...]:
        """The named positive alternatives only."""
        return (self.row.y, self.row.z) if self.row.arm == "both" else (self.row.y,)

    @property
    def origins(self) -> set[str]:
        """The two or three origins including any additional control."""
        return {self.head, self.row.y, self.row.z} - {""}


def cases() -> list[Trial]:
    """Exclude all open continuation questions from the forced comparisons."""
    items = material()
    return [
        Trial(row, items[row.first], items[row.second])
        for _, _, row in selected()
        if row.arm != "continue"
    ]


def disjoint(trials: list[Trial]) -> set[Choice]:
    """Avoid reusing any head or partner within an arm and source."""
    seen: defaultdict[tuple[str, str], set[str]] = defaultdict(set)
    keep: set[Choice] = set()
    for t in sorted(trials, key=lambda t: digest(t.a.kind, t.row.arm, t.head)):
        words = seen[(t.row.arm, t.a.kind)]
        if words.isdisjoint(t.origins):
            words.update(t.origins)
            keep.add(t.row)
    return keep


class Filters(NamedTuple):
    """Predeclared restrictions using spelling, provenance and exposure only."""

    count: dict[str, int]
    terms: set[str]
    proposals: Proposals
    literal: set[tuple[str, str]]
    clean: set[int]
    unrepeated: set[Choice]

    @classmethod
    def get(cls, trials: list[Trial]) -> Filters:
        """Assemble the counters and independent source checks."""
        terms = {w for t in trials for w in t.origins}
        return cls(
            frequencies(terms),
            common(terms),
            proposals(),
            {(r.head, r.target) for r in templates() if r.kind == "synonyms"},
            {i for i, check in copies().items() if check.strict},
            disjoint(trials),
        )

    def panels(self, t: Trial) -> Iterator[str]:
        """Use each spelled head at most once in every reported subset."""
        x, y, z = t.head, t.row.y, t.row.z
        yield "all"
        if {t.row.first, t.row.second} <= self.clean:
            yield "strict"
        if t.a.exact and t.b.exact:
            yield "case"
        if t.a.marker and t.b.marker:
            yield "marked_text"
        if all((x, w) in self.literal for w in t.partners):
            yield "marked_link"
        if self.terms.isdisjoint(t.origins):
            yield "omit_frequent"
        if all(different(x, w) for w in t.partners):
            yield "apart"
        if t.row in self.unrepeated:
            yield "disjoint"
        if all(self.count[w] >= 4096 for w in t.origins):
            yield "large"
        if z and self.count[y].bit_length() == self.count[z].bit_length():
            yield "same_band"
        if z and t.row.arm == "discovered":
            yield "control"
        earlier = self.proposals.get(x, {})
        if t.row.arm == "both":
            total = sum(w in earlier for w in t.partners)
            yield f"proposed_{total}"
        if any("Frame" in earlier.get(w, set()) for w in t.partners):
            yield "frame"


class Lookup(NamedTuple):
    """Resolve anonymous counts only after positional answers have been fixed."""

    observations: dict[int, Result]
    index: dict[Ask, int]

    def scores(self, item: Example, origin: str) -> dict[str, Fraction]:
        """Use identical denominators for all possible origins in one example."""
        query = ask(item, origin, prefix=False)
        result = self.observations[self.index[query]]
        single = query.visible
        pairs = comb(single, 2)
        if single < 2 or not result.rows:
            raise ValueError("Insufficient data")
        scores = {}
        for label, evidence in (
            ("", result.signed),
            ("mirror_", result.reflected),
            ("any_", result.anywhere),
            ("omit_", result.omitted),
            ("small_", result.equal),
        ):
            scores[label + "single"] = Fraction(evidence.single, single)
            scores[label + "joint"] = Fraction(evidence.joint, pairs)
        return scores

    def difference(self, t: Trial, name: str) -> dict[str, Fraction]:
        """Compare the same candidate in the two observations."""
        a = self.scores(t.a, name)
        b = self.scores(t.b, name)
        return {k: value - b[k] for k, value in a.items()}

    def answers(self, t: Trial) -> Signs:
        """Distinguish two positive alternatives from a single supported spelling."""
        first = self.difference(t, t.row.y)
        if t.row.arm == "both":
            other = self.difference(t, t.row.z)
            return {k: sign(d - other[k]) for k, d in first.items()}
        decisions = {k: sign(d) for k, d in first.items()}
        for prefix, w in (("literal", t.head), ("control", t.row.z)):
            if w:
                other = self.difference(t, w)
                for name in ("joint", "single"):
                    decisions[prefix + "_" + name] = sign(other[name])
                    decisions["vs_" + prefix + "_" + name] = sign(
                        first[name] - other[name]
                    )
        return decisions


def sign(value: int | Fraction) -> int:
    """Include ties as a separate outcome."""
    return int(value > 0) - int(value < 0)


@dataclass
class Count:
    """Record correct, unresolved and reversed outcomes, with paired changes."""

    n: int = 0
    win: int = 0
    loss: int = 0
    better: int = 0
    worse: int = 0
    gain: int = 0
    drop: int = 0

    def add(self, value: int, main: int) -> None:
        """Compare the primary signed joint procedure directly to this row."""
        self.n += 1
        self.win += value > 0
        self.loss += value < 0
        self.better += main > value
        self.worse += main < value
        self.gain += main == 1 and value == -1
        self.drop += main == -1 and value == 1

    def print(self, *key: str) -> None:
        """Display strict gains, strict losses and the result including ties."""
        ties = self.n - self.win - self.loss
        score = (self.win + 0.5 * ties) * 100 / self.n
        print(
            *key,
            self.n,
            self.win,
            ties,
            self.loss,
            f"{score:.2f}",
            self.better,
            self.worse,
            self.gain,
            self.drop,
            sep="\t",
        )


def run() -> None:
    """Write all aggregate checks and retain a local key for individual audits."""
    trials = cases()
    filters = Filters.get(trials)
    lookup = Lookup(matches(), questions())
    result: Table = defaultdict(Count)
    with (WORK / "individual.tsv").open("w", encoding="utf-8") as f:
        for t in trials:
            answers = lookup.answers(t)
            print(
                t.a.kind,
                t.row.arm,
                t.head,
                t.row.first,
                t.row.second,
                t.row.y,
                t.row.z,
                *(
                    answers[key]
                    for key in ("joint", "single", "mirror_joint", "any_joint")
                ),
                sep="\t",
                file=f,
            )
            for panel in filters.panels(t):
                for key, value in answers.items():
                    if key.startswith("small_") and panel != "large":
                        continue
                    if panel not in {
                        "all",
                        "large",
                        "same_band",
                        "control",
                    } and key not in {"joint", "single", "any_joint", "mirror_joint"}:
                        continue
                    group = result[(t.a.kind, t.row.arm, panel, key)]
                    group.add(value, answers["joint"])
    print(
        "source\tquestion\tpanel\tmethod\tn\twins\tties\tlosses\tpct\tjoint_better\tjoint_worse\tjoint_gain\tjoint_drop"
    )
    for key, count in sorted(result.items()):
        count.print(*key)


if __name__ == "__main__":
    run()

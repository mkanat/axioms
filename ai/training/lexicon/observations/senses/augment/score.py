"""Evaluate anonymous ranked continuations with the original words still withheld."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.lexicon.observations.senses.assign import selected
from ai.training.lexicon.observations.senses.fresh import AUGMENT, flags, sites
from ai.training.lexicon.observations.senses.screen import ids
from ai.training.lexicon.observations.senses.support import common

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

type Distribution = dict[int, Fraction]
type Rankings = dict[str, list[list[int]]]
type Key = tuple[int, str, str, int, str]
REPLACEMENTS = tuple(f"replace{i}" for i in range(5))
RULES = (
    "direct",
    "literal",
    "partner",
    "last_partner",
    "marginal",
    "rotated",
    "any",
    "product",
    "product_any",
    "hold",
    "hold_partner",
    *REPLACEMENTS,
)


def leaders(groups: list[list[int]], k: int) -> Distribution:
    """Divide top-k credit equally among every last-place tie."""
    result: Distribution = {}
    for group in groups:
        used = min(k, len(group))
        share = Fraction(used, len(group))
        result.update(dict.fromkeys(group, share))
        k -= used
        if k == 0:
            break
    return result


def average(choices: dict[str, Distribution]) -> Distribution:
    """Weight each replacement list equally before counting paired changes."""
    joint: defaultdict[int, Fraction] = defaultdict(Fraction)
    for method in REPLACEMENTS:
        for token, value in choices[method].items():
            joint[token] += value / len(REPLACEMENTS)
    return dict(joint)


class Prompt(NamedTuple):
    """An old anonymous request and the original withheld position."""

    index: int
    head: str
    answer: int
    panel: str
    fresh: bool
    clean: bool
    marked: bool
    common: bool

    def panels(self) -> Iterator[str]:
        """Keep the diagnostic subsets out of the ranking program."""
        yield "all"
        if self.fresh:
            yield "new_head"
        if self.clean:
            yield "strict"
        if self.marked:
            yield "marked"
        if not self.common:
            yield "without20"


def inventory() -> dict[int, Prompt]:
    """Postpone the join on the withheld word until all predictions are complete."""
    with (AUGMENT / "prompts.tsv").open(encoding="ascii") as f:
        required = {int(line.split()[2]) for line in f}
    earlier = {x for _, x, _ in selected()}
    cases = {i: t for i, t in sites() if i in required}
    answers = {i: t.example.tokens[t.index + 1] for i, t in cases.items()}
    after = ids(set(answers.values()))
    high = common({t.head for t in cases.values()})
    clean = flags()
    return {
        i: Prompt(
            i,
            t.head,
            after[answers[i]],
            t.panel,
            t.head not in earlier,
            clean[i].strict,
            t.example.marker,
            t.head in high,
        )
        for i, t in cases.items()
    }


def read(f: TextIO, index: int, candidates: set[int]) -> Rankings:
    """Reject outputs for the wrong prompt, repetitions and nonliteral candidates."""
    out: Rankings = {}
    for name in RULES:
        key, mode, *parts = f.readline().split()
        if (int(key), mode) != (index, name):
            raise ValueError("Inconsistent prompt order")
        groups = [list(map(int, group.split(","))) for group in parts]
        kept = [w for group in groups for w in group]
        size = len(kept)
        if (
            len(set(kept)) != size
            or size < min(5, len(candidates))
            or (groups and size - len(groups[-1]) >= 5)
            or not all(w in candidates for w in kept)
        ):
            raise ValueError("Invalid set of literal offers")
        out[name] = groups
    return out


class Credit(NamedTuple):
    """Outcome at an identical cutoff for every method on one visible prefix."""

    query: Prompt
    changed: set[str]
    scores: dict[str, Fraction]
    eligible: bool
    known: bool


def judge(q: Prompt, k: int, candidates: set[int], proposed: Rankings) -> Credit:
    """Check the exact distribution of credit even when none recovered the answer."""
    positions = {key: leaders(groups, k) for key, groups in proposed.items()}
    positions["replaced"] = average(positions)
    for mode in REPLACEMENTS:
        del positions[mode]
    values = {
        name: words.get(q.answer, Fraction()) for name, words in positions.items()
    }
    changed = {
        name for name, words in positions.items() if words != positions[reference(name)]
    }
    return Credit(q, changed, values, bool(candidates), q.answer in candidates)


def reference(rule: str) -> str:
    """Use the stronger tied comparison when testing a final independent witness."""
    return "hold" if rule == "hold_partner" else "literal"


@dataclass
class Total:
    """Track changes by spelling, by prompt and by actual next position."""

    n: int = 0
    prefixes: int = 0
    eligible: int = 0
    known: int = 0
    changed: int = 0
    active: int = 0
    score: Fraction = Fraction()
    macro: Fraction = Fraction()
    gains: int = 0
    losses: int = 0
    main_gains: int = 0
    main_losses: int = 0
    repaired: Fraction = Fraction()
    missed: Fraction = Fraction()

    def add(self, method: str, group: list[Credit]) -> None:
        """Average over this spelling before giving it a vote."""
        ref = reference(method)
        whole = Fraction()
        word = Fraction()
        main = Fraction()
        self.n += 1
        self.prefixes += len(group)
        self.active += any(method in t.changed for t in group)
        for r in group:
            self.eligible += r.eligible
            self.known += r.known
            self.changed += method in r.changed
            given = r.scores[method]
            other = r.scores[ref]
            if not other:
                self.repaired += given
            if not given:
                self.missed += other
            whole += given
            word += other
            main += r.scores["partner"]
        self.score += whole
        self.macro += whole / len(group)
        self.gains += whole > word
        self.losses += whole < word
        self.main_gains += main > whole
        self.main_losses += main < whole

    def write(self, key: Key) -> None:
        """Display both an equally weighted head average and prefix totals."""
        print(
            *key,
            self.n,
            self.prefixes,
            self.eligible,
            self.known,
            self.active,
            self.changed,
            f"{float(self.score):.5f}",
            f"{float(100 * self.score / self.prefixes):.5f}",
            f"{float(100 * self.macro / self.n):.5f}",
            self.gains,
            self.losses,
            self.main_gains,
            self.main_losses,
            f"{float(self.repaired):.5f}",
            f"{float(self.missed):.5f}",
            sep="\t",
        )


def prompts(
    questions: dict[int, Prompt], phase: int
) -> Iterator[tuple[set[int], list[tuple[Prompt, Rankings]]]]:
    """Join candidate inventories and the decisions in the original ID order."""
    seen: set[int] = set()
    with (
        (AUGMENT / "prompts.tsv").open(encoding="ascii") as f,
        (AUGMENT / f"eligible{phase}.tsv").open(encoding="ascii") as bases,
        (AUGMENT / f"answers{phase}.tsv").open(encoding="ascii") as output,
    ):
        for x, rows in groupby(f, key=lambda line: int(line.split()[0])):
            source, *words = map(int, bases.readline().split())
            candidates = set(words)
            if x != source or len(candidates) != len(words):
                raise ValueError("Candidate set mismatch")
            block = []
            for line in rows:
                i = int(line.split()[2])
                if i in seen:
                    raise ValueError("Repeated question")
                seen.add(i)
                block.append((questions[i], read(output, i, candidates)))
            yield candidates, block
        if bases.readline() or output.readline() or seen != questions.keys():
            raise ValueError("Missing or additional questions")


def totals(questions: dict[int, Prompt], phase: int) -> None:
    """Give each spelling the same total weight within the selected panel."""
    result: defaultdict[Key, Total] = defaultdict(Total)
    for candidates, group in prompts(questions, phase):
        for k in (1, 5):
            cells: defaultdict[tuple[str, str], list[Credit]] = defaultdict(list)
            for q, offered in group:
                credit = judge(q, k, candidates, offered)
                for sample in q.panels():
                    cells[(q.panel, sample)].append(credit)
            for (part, sample), values in cells.items():
                for method in values[0].scores:
                    if sample != "all" and (k != 5 or phase != 0):
                        continue
                    result[(phase, part, sample, k, method)].add(method, values)
    for key, entry in sorted(result.items()):
        entry.write(key)


def run() -> None:
    """Require predictions from all three book splits before looking at any outcome."""
    for p in range(3):
        if not (AUGMENT / f"answers{p}.tsv").stat().st_size:
            raise ValueError("Missing answers")
    cases = inventory()
    print(
        "phase\tposition\tpanel\tk\tmethod\theads\tprefixes\toffers\teligible_answer\tchanged_heads\tchanged_prompts\thits\tprefix_pct\thead_pct\twins\tlosses\tpartner_wins\tpartner_losses\trepaired\tmissed"
    )
    for phase in range(3):
        totals(cases, phase)


if __name__ == "__main__":
    run()

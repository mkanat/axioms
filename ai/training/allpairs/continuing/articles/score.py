"""Join sealed replies to the article panels and earlier comparison writers."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import islice, product
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.allpairs.continuing.run import LIMIT, METHODS, MISSING, decode, sha
from ai.training.allpairs.continuing.score import gapped, stop_at

from .run import DEST, HOME, PROSE, WIDTH, WIKI, ids, openings, publish, record

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.allpairs.continuing.run import Response

    from .run import Opening

BASES = ("three", "suffix", "all", "literal", "both", "strong", "combined")
OTHERS = ("strong", "combined")


def trim(values: Sequence[int]) -> list[int]:
    """Translate padded proposals, preserving abstentions and a real End."""
    answer = []
    for token in values:
        if token == MISSING:
            return []
        answer.append(token)
        if token == 0:
            break
    return answer


def override(data: Sequence[int], number: int, base: list[int]) -> list[int]:
    """Find the changed reply by shared request ID in a sparse ledger."""
    if len(data) % 7:
        raise ValueError("Partial ledger record")
    low = 0
    high = len(data) // 7
    while low < high:
        middle = (low + high) // 2
        if data[middle * 7] < number:
            low = middle + 1
        else:
            high = middle
    offset = low * 7
    if offset < len(data) and data[offset] == number:
        return trim(data[offset + 1 : offset + 7])
    return base


class Prior:
    """Decode the unchanged answer and the two historical revisions."""

    def __init__(self, split: str):
        """Open previously recorded proposals and the literal witnesses."""
        self.train = ids(WIKI / "index/text")
        self.origins = ids(PROSE / "literal" / f"{split}.one")
        self.reference = ids(PROSE / "combined" / f"{split}.prior")
        self.changes = {
            (rule, width): ids(PROSE / folder / f"{split}.{prefix}{width}")
            for rule, folder, prefix in (
                ("strong", "literal", "strong_"),
                ("combined", "combined", ""),
            )
            for width in ("next", "six")
        }
        if len(self.origins) % 8 or len(self.origins) // 8 * 19 != len(self.reference):
            raise ValueError("Missing historical decisions")

    def read(self, number: int, k: int) -> dict[str, list[int]]:
        """Cross-check One by reading both the training origin and prior."""
        index = number * 19 + (6 if k == 1 else 0)
        expected = trim(self.reference[index : index + 6])
        origin = self.origins[number * 8 + (5 if k == 1 else 3)]
        base = trim(self.train[origin + 1 : origin + 7]) if origin else []
        if base != expected:
            raise ValueError("Misaligned historical decision")
        width = "next" if k == 1 else "six"
        return {r: override(self.changes[(r, width)], number, base)[:k] for r in OTHERS}


@dataclass
class Case:
    """Keep scoring information apart from forecasts."""

    gold: list[int]
    visible: list[int]
    clean: bool
    absent: bool
    alpha: bool
    choices: dict[str, Response]
    prior: dict[int, dict[str, list[int]]]

    def panels(self, k: int) -> Iterator[str]:
        """Separate long, copied and genuinely absent targets."""
        yield "all"
        if self.clean:
            yield "clear"
        if k == 1 and self.alpha:
            yield "alphabetic"
        if k == 6 and 0 not in self.gold:
            yield "six"
            if self.clean:
                yield "clear_six"
                if self.absent:
                    yield "absent_six"
        if self.choices["all"].seen:
            yield "seen"

    def answers(self, k: int) -> dict[str, list[int]]:
        """Compare historical six-position writers only with six real tokens."""
        result = {m: r.tokens[:k] for m, r in self.choices.items()}
        if k == 1 or (k == LIMIT and 0 not in self.gold):
            result.update(self.prior[k])
        return result


class Examiner:
    """Access the previously computed per-paragraph and per-request checks."""

    def __init__(self, split: str):
        """Open the withheld text and exposure records for scoring only."""
        self.source = ids(PROSE / split / "text")
        self.letters = (PROSE / split / "letters").read_bytes()
        self.sixes = ids(PROSE / "overlap" / f"{split}.six")
        self.matches = ids(PROSE / "overlap" / f"{split}.rows")
        self.history = Prior(split)

    def join(self, p: Opening, choices: dict[str, Response]) -> Case:
        """Require agreement of every observed exposure with its source."""
        cut = p.start + WIDTH
        visible = list(self.source[p.start : cut])
        target = trim(self.source[cut : cut + LIMIT])
        if len(target) < LIMIT and target[-1] != 0:
            raise ValueError("Incomplete answer")
        origin = self.sixes[p.request]
        if (origin == MISSING) != (0 in target):
            raise ValueError("Wrong target length")
        if (
            origin not in {0, MISSING}
            and list(self.history.train[origin : origin + LIMIT]) != target
        ):
            raise ValueError("Incorrect training witness")
        clear = not any(self.matches[2 * p.row : 2 * p.row + 2])
        if clear and any(x.seen for x in choices.values()):
            raise ValueError("Clear row with a seen prompt")
        hidden = not origin and all(
            visible[j : j + LIMIT] != target for j in range(WIDTH - LIMIT + 1)
        )
        if any(
            q.tokens == target and q.copied != bool(origin)
            for q in choices.values()
            if 0 not in target
        ):
            raise ValueError("Contradictory copy status")
        return Case(
            target,
            visible,
            clear,
            hidden,
            bool(self.letters[target[0]]),
            choices,
            {k: self.history.read(p.request, k) for k in (1, LIMIT)},
        )


def cases(split: str) -> Iterator[Case]:
    """Require one reply per method at each prompt."""
    if record(split) != (HOME / f"{split}.sha256").read_text(encoding="utf-8"):
        raise ValueError("Forecast digest mismatch")
    source = Examiner(split)
    with (DEST / split / "replies").open(encoding="utf-8") as stream:
        for i, p in enumerate(openings(split)):
            choices = {}
            for m, line in zip(METHODS, islice(stream, len(METHODS)), strict=True):
                r = decode(line)
                if (
                    r.number != i
                    or r.rule != m
                    or (r.tokens[-1] and len(r.tokens) != LIMIT)
                    or 0 in r.tokens[:-1]
                ):
                    raise ValueError(f"Misaligned or incomplete replies at {i}")
                choices[m] = r
            yield source.join(p, choices)
        if stream.read(1):
            raise ValueError("Unconsumed replies")


@dataclass
class Score:
    """Count changed predictions and paired gains at one horizon."""

    n: int = 0
    correct: int = 0
    changed: int = 0
    wins: int = 0
    losses: int = 0

    def add(self, proposal: list[int], baseline: list[int], target: list[int]) -> None:
        """Give credit once for each article."""
        self.n += 1
        self.correct += proposal == target
        self.changed += proposal != baseline
        self.wins += proposal == target and baseline != target
        self.losses += proposal != target and baseline == target


def diagnose(x: Case, r: Response, c: Counter[str]) -> None:
    """Record trajectory measures separately from headline agreement."""
    when = stop_at(r.tokens)
    end = stop_at(x.gold)
    c["n"] += 1
    c["clear"] += x.clean
    c["seen"] += r.seen
    c["early"] += when < end
    c["late"] += when > end
    c["end"] += end <= LIMIT
    c["right_end"] += when == end <= LIMIT
    c["writes_six"] += when > LIMIT
    c["copy_six"] += r.copied and when > LIMIT
    c["new_hit_six"] += not r.copied and when > LIMIT and r.tokens == x.gold
    c["carried"] += sum(r.carried)
    c["transitions"] += len(r.masks) - 1
    bigrams = list(zip(r.tokens, r.tokens[1:], strict=False))
    c["repeat"] += len(set(bigrams)) < len(bigrams)
    c["older_first"] += max(r.masks[0], default=0) > 3
    c["gapped_first"] += gapped(r.masks[0])
    c["fallback_first"] += not r.masks[0]
    for i, columns in enumerate(r.masks):
        c["positions"] += 1
        c["gapped"] += gapped(columns)
        c["older"] += max(columns, default=0) > 3
        c["max_width"] = max(c["max_width"], len(columns))
        if i and gapped(r.masks[i - 1]):
            c["after_gap"] += 1
            c["carried_gap"] += r.carried[i]
    for a, b in zip(r.tokens, x.gold, strict=False):
        if a != b:
            break
        c["prefix"] += 1


def report(split: str) -> None:
    """Write complete descriptive tables for the predeclared comparisons."""
    pairs: dict[tuple[str, int, str, str], Score] = defaultdict(Score)
    diagnostics: dict[str, Counter[str]] = defaultdict(Counter)
    observed: set[tuple[int, ...]] = set()
    for x in cases(split):
        observed.add(tuple(x.visible))
        for m, r in x.choices.items():
            diagnose(x, r, diagnostics[m])
        for k in (1, 2, LIMIT):
            answers = x.answers(k)
            for panel, m, base in product(x.panels(k), answers, BASES):
                if base in answers and base != m:
                    pairs[(panel, k, m, base)].add(
                        answers[m], answers[base], x.gold[:k]
                    )
    with (HOME / f"{split}-pairs.tsv").open("w", encoding="utf-8") as table:
        print(
            "panel",
            "k",
            "rule",
            "base",
            "n",
            "right",
            "changes",
            "wins",
            "losses",
            sep="\t",
            file=table,
        )
        for key, s in sorted(pairs.items()):
            print(
                *key, s.n, s.correct, s.changed, s.wins, s.losses, sep="\t", file=table
            )
    with (HOME / f"{split}-details.tsv").open("w", encoding="utf-8") as detail:
        print("rule", "key", "value", sep="\t", file=detail)
        for method, counts in diagnostics.items():
            counts["distinct_prompts"] = len(observed)
            for key, value in sorted(counts.items()):
                print(method, key, value, sep="\t", file=detail)
    sources = [
        HOME / "score.py",
        PROSE / split / "letters",
        *(
            PROSE / folder / f"{split}.{name}"
            for folder, names in [
                ("overlap", ("rows", "six")),
                ("literal", ("one", "strong_next", "strong_six")),
                ("combined", ("prior", "next", "six")),
            ]
            for name in names
        ),
    ]
    publish(
        HOME / f"{split}-sources.sha256",
        "".join(f"{sha(p)}  {p.resolve().relative_to(Path.cwd())}\n" for p in sources),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    report(parser.parse_args().split)

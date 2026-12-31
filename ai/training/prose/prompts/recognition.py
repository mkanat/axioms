"""Read sealed blind decisions and compare them to the authors' supplied preferences."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.prompts import extra, labels
from ai.training.prose.prompts.audit import bundle
from ai.training.prose.prompts.controls import pair_kind
from ai.training.prose.prompts.masked import (
    BLIND,
    KEY,
    anonymous,
    original,
    target_hash,
)
from ai.training.prose.prompts.rank import OUT, TOKEN_SEAL, choose, inputs, signature
from ai.training.prose.prompts.tables import REPORTS, Table, tsv

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.prompts.masked import Gold
    from ai.training.prose.prompts.stream import Strings

NEUTRAL = frozenset(
    {
        "adjacent",
        "article",
        "ordered",
        "paragraph",
        "all_article",
        "all_ordered",
        "all_paragraph",
    }
)
PRIMARY = ("single/exact", "joint/exact")
COMPARE = (
    "single/frequency",
    "single/literal",
    "single/occupied",
    "single/raw",
    "single/article",
    "single/ordered",
    "single/paragraph",
    "single/adjacent",
    "single/shorter",
    "single/longer",
    "single/absolute",
    "single/exact",
    "single/reverse",
    "single/last_three",
    "joint/occupied",
    "joint/article",
    "joint/paragraph",
    "joint/ordered",
    "joint/adjacent",
    "joint/reverse",
    "joint/absolute",
    "joint/shorter",
    "joint/longer",
    "joint/beside",
    "joint/occurrences",
    "joint/conditioned",
    "joint/matched",
    "joint/equal",
    "joint/all_exact",
)


class Score(NamedTuple):
    """Positive denotes the author's assignment, zero an unresolved case."""

    result: int
    direct: tuple[int, ...]

    def events(self) -> dict[str, int]:
        """Use integer doubled scores to keep every tie in the denominator."""
        return {
            "n": 1,
            "wins": self.result > 0,
            "ties": self.result == 0,
            "losses": self.result < 0,
            "twice": 1 + self.result,
            "prompts": len(self.direct),
            "hits": self.direct.count(1),
            "misses": self.direct.count(-1),
            "unresolved": self.direct.count(0),
            "twice_prompt": 2 * self.direct.count(1) + self.direct.count(0),
            "both": self.direct == (1, 1),
            "inverted": self.direct == (-1, -1),
            "unchanged": self.direct in {(1, -1), (-1, 1)},
        }


def evaluate(entry: Gold, lines: list[str]) -> dict[str, Score]:
    """Test order controls before adding any scores."""
    result = {}
    task = entry.problem
    kind = pair_kind(task.left, task.right)
    for row in lines:
        code, mode, rule, x, y, pair = row.split()
        if code != entry.problem.code():
            raise ValueError("Unexpected key")
        m = entry.sign
        direct = (m * int(x), -m * int(y)) if mode == "single" else ()
        mark = Score(m * int(pair), direct)
        stable = kind == "swap" or (
            kind == "reorder" and (mode == "single" or rule.startswith("all_"))
        )
        if stable and rule in NEUTRAL and mark.result:
            raise ValueError((entry.family, mode, rule, "unordered evidence changed"))
        if rule in {"last_three", "frequency"} and mark.result:
            raise ValueError("A common decision changed")
        result[mode + "/" + rule] = mark
    return result


def predictions() -> Iterator[tuple[Gold, dict[str, Score]]]:
    """Verify the blind and open ledgers before reconstructing score labels."""
    bundle()
    if target_hash() != KEY.read_text(encoding="utf-8"):
        raise ValueError("Author preference changed")
    if json.loads(
        TOKEN_SEAL.read_text(encoding="utf-8")
    ) != signature() or anonymous() != BLIND.read_text(encoding="utf-8"):
        raise ValueError("Changed assignment")
    key = {g.problem.code(): g for g in original()}
    with OUT.open(encoding="utf-8") as f:
        for m in inputs():
            code = m.problem.code()
            rows = []
            for expected in choose(m).lines(code):
                row = next(f)
                if row != expected:
                    raise ValueError((code, "failed replay"))
                rows.append(row)
            task = key.pop(code)
            yield task, evaluate(task, rows)
        if next(f, None) or key:
            raise ValueError("Coverage failure")


def changed_words(case: Gold) -> frozenset[str]:
    """Use the set of changed words without their original direction."""
    p = case.problem
    return frozenset(w for d in p.changed() for w in (p.left[-d], p.right[-d]))


def scope() -> dict[str, Strings]:
    """Preserve the initial 72-pair study and the independent extension throughout."""
    all_cases = list(original())
    supported = extra.vote().families | labels.vote(labels.PAIRS).families
    candidates = {g.family: frozenset((g.problem.a, g.problem.b)) for g in all_cases}
    pairs = Counter(candidates.values())
    edits = Counter((candidates[g.family], changed_words(g)) for g in all_cases)
    groups = {}
    for g in all_cases:
        p = g.problem
        author = g.family.partition("-")[0]
        names = ["all", author.rstrip("1234"), pair_kind(p.left, p.right)]
        if names[-1] == "swap" and p.changed()[1] - p.changed()[0] > 1:
            names.append("nonadjacent_swap")
        if g.family in supported:
            names.append("supported")
        if edits[(candidates[g.family], changed_words(g))] == 1:
            names.append("unique_contrast")
        if pairs[candidates[g.family]] == 1:
            names.append("unique_options")
        groups[g.family] = tuple(names)
    return groups


def measure(dest: Path = REPORTS) -> None:
    """Compare on identical sets and report the effect of removing any author."""
    counts = Table("set", "study", "scope")
    matched = Table("set", "study", "other", "scope")
    authors = Table("set", "study", "author")
    rows = []
    groups = scope()
    effects: dict[tuple[str, ...], Counter[str]] = defaultdict(Counter)
    for g, marks in predictions():
        t = g.track
        author = g.family.partition("-")[0]
        row = [t, g.family, g.sign]
        for name, score in marks.items():
            for group in groups[g.family]:
                counts.add((t, name, group), **score.events())
            if name in {*PRIMARY, *COMPARE}:
                authors.add((t, name, author), **score.events())
        for name in (
            "single/literal",
            "single/exact",
            "joint/exact",
            "joint/reverse",
            "joint/shorter",
            "joint/longer",
            "joint/article",
        ):
            row.append(marks[name].result)
            row.extend(marks[name].direct)
        rows.append(row)
        for name in PRIMARY:
            a = marks[name]
            for other in COMPARE:
                if other == name or (
                    name.startswith("single") and other.startswith("joint")
                ):
                    continue
                b = marks[other]
                for group in groups[g.family]:
                    if group not in {"all", "supported", "single", "swap"}:
                        continue
                    tag = (t, name, other, group)
                    matched.add(
                        tag,
                        n=1,
                        a_better=a.result > b.result,
                        b_better=b.result > a.result,
                        improve=a.result - b.result,
                        away=a.result == 1 and b.result == -1,
                        against=a.result == -1 and b.result == 1,
                        both_resolved=bool(a.result and b.result),
                        choices_compared=min(len(a.direct), len(b.direct)),
                        choices_gain=sum(
                            int(x > 0) - int(y > 0)
                            for x, y in zip(a.direct, b.direct, strict=False)
                        ),
                        doubled_choice_gain=sum(
                            x - y for x, y in zip(a.direct, b.direct, strict=False)
                        ),
                    )
                    effects[tag][author] += a.result - b.result
    for tag, authors_effects in effects.items():
        net = authors_effects.total()
        matched.add(
            tag,
            authors=len(authors_effects),
            above=sum(n > 0 for n in authors_effects.values()),
            below=sum(n < 0 for n in authors_effects.values()),
            omit_low=net - max(authors_effects.values()),
            omit_high=net - min(authors_effects.values()),
        )
    counts.save(dest, "recognition")
    matched.save(dest, "recognition_changes")
    authors.save(dest, "recognition_authors")
    tsv(
        dest / "recognition_items.tsv",
        (
            "set",
            "family",
            "assignment",
            "literal",
            "literal_left",
            "literal_right",
            "single",
            "single_left",
            "single_right",
            "exact",
            "reverse",
            "shorter",
            "longer",
            "article",
        ),
        rows,
    )


if __name__ == "__main__":
    measure()

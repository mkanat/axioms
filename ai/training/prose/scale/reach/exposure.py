"""Distinguish available observations, observations requiring both draws and writer changes."""

from __future__ import annotations

from collections import Counter
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.scale.reach.facts import DRAWS, POOLS, A, B
from ai.training.prose.scale.reach.panels import CRITERIA
from ai.training.prose.scale.shared import TAGS

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.scale.reach.panels import Panel


type Row = tuple[str | int, ...]
type Series = Iterator[Row]

TRAJECTORIES = (
    *pairwise((*A, "full")),
    *pairwise((*B, "full")),
    (A[0], "full"),
    (B[0], "full"),
)
REAL = ("one", "six")
MASKS = ("mass", "signed", "target", "one", "whole")
MEMBERS = ("both", "left_only", "right_only", "split", "absent")
PART = ("panel", "task", "scope")


def conditions(p: Panel) -> Series:
    """Count admissions before reading whether the writer succeeded."""
    yield (*PART, "source", "n", *CRITERIA)
    for panel, task, label, rows in p.exposures():
        for tag in DRAWS:
            yield (
                panel,
                task,
                label,
                tag,
                rows.bit_count(),
                *((rows & p.truth.mask(k, tag)).bit_count() for k in CRITERIA),
            )


def usages(p: Panel) -> Series:
    """On the same openings, record admissions and agreements at each tested size."""
    yield (
        *PART,
        "writer",
        "draw",
        "n",
        "hits",
        *("hit_" + k for k in CRITERIA),
        "hit_signed_with_h",
        "hit_target_in_h",
        "hit_only_h",
        "hit_new",
        "hit_whole_with_h",
    )
    from_article = p.truth.mask("target", "h")
    for panel, task, label, rows in p.exposures():
        for rule in p.rules:
            for tag in TAGS:
                success = rows & p.hits[rule].on(tag)
                present = p.truth.mask("target", tag)
                yield (
                    panel,
                    task,
                    label,
                    rule,
                    tag,
                    rows.bit_count(),
                    success.bit_count(),
                    *((success & p.truth.mask(k, tag)).bit_count() for k in CRITERIA),
                    (success & p.truth.mask("signed", tag + "+h")).bit_count(),
                    (success & from_article).bit_count(),
                    (success & from_article & ~present).bit_count(),
                    (success & ~(present | from_article)).bit_count(),
                    (success & p.truth.mask("whole", tag + "+h")).bit_count(),
                )


def membership(left: int, right: int, union: int) -> tuple[int, ...]:
    """Partition complete evidence, with individual requirements allowed to differ."""
    if (left | right) & ~union:
        raise ValueError("Lost observation in union")
    return left & right, left & ~right, right & ~left, union & ~(left | right), ~union


def pools(p: Panel) -> Series:
    """Count how many questions require witnesses from both disjoint pools."""
    yield (*PART, "left", "right", "union", "criterion", "n", *MEMBERS)
    for panel, task, label, rows in p.exposures():
        for a, b, u in (
            *zip(A, B, POOLS, strict=True),
            *((tag, "h", tag + "+h") for tag in TAGS),
        ):
            for field in CRITERIA:
                masks = membership(*(p.truth.mask(field, t) for t in (a, b, u)))
                values = tuple((m & rows).bit_count() for m in masks)
                if sum(values) != rows.bit_count():
                    raise ValueError("Missing pool cases")
                yield panel, task, label, a, b, u, field, rows.bit_count(), *values


def final_pool(p: Panel) -> Series:
    """Measure the uses of each availability class at full size separately."""
    yield (
        *PART,
        "criterion",
        "class",
        "n",
        "a_hits",
        "b_hits",
        "full_hits",
        "literal_hits",
        "neither_then_full",
        "both_lost",
        "none_correct",
        "only_a_then_lost",
        "only_b_then_lost",
    )
    a, b, pool = A[-1], B[-1], "full"
    controls = (
        "mass",
        "adjacent",
        "signed",
        "triples",
        "combined",
        "target",
        "one",
        "whole",
    )
    primary, literal = p.rules
    hits = p.hits[primary]
    x, y, pooled = hits.on(a), hits.on(b), hits.on(pool)
    summaries = (
        x,
        y,
        pooled,
        p.hits[literal].on(pool),
        pooled & ~(x | y),
        x & y & ~pooled,
        ~(x | y | pooled),
        x & ~(y | pooled),
        y & ~(x | pooled),
    )
    for panel, task, label, rows in p.exposures():
        for field in controls:
            classes = membership(*(p.truth.mask(field, t) for t in (a, b, pool)))
            for key, m in zip(MEMBERS, classes, strict=True):
                selected = m & rows
                yield (
                    panel,
                    task,
                    label,
                    field,
                    key,
                    selected.bit_count(),
                    *((c & selected).bit_count() for c in summaries),
                )


class Comparison(NamedTuple):
    """Exact agreements from the smaller and larger training collection."""

    earlier: int
    later: int

    def counts(self, rows: int) -> tuple[int, ...]:
        """Report gains and losses on precisely the selected openings."""
        x, y = self.earlier & rows, self.later & rows
        return (
            rows.bit_count(),
            x.bit_count(),
            y.bit_count(),
            (y & ~x).bit_count(),
            (x & ~y).bit_count(),
        )

    def signs(self, p: Panel, rows: int) -> tuple[int, ...]:
        """Group multiple dense openings before counting signs of the change."""
        n = len(p.pages)
        tally: Counter[int] = Counter()
        indices = rows.to_bytes(n, "little")
        before = self.earlier.to_bytes(n, "little")
        after = self.later.to_bytes(n, "little")
        i = indices.find(b"\1")
        while i != -1:
            tally[p.pages[i]] += after[i] - before[i]
            i = indices.find(b"\1", i + 1)
        return (
            len(tally),
            sum(x > 0 for x in tally.values()),
            sum(x < 0 for x in tally.values()),
            max(map(abs, tally.values()), default=0),
        )


def classify(
    p: Panel, task: str, old: str, new: str, rows: int
) -> list[tuple[str, str, int]]:
    """Hold the same set of positions for both decisions under comparison."""
    levels = [("any", "all", rows)]
    if task in REAL:
        for field in MASKS:
            for suffix in ("", "+h"):
                early = p.truth.mask(field, old + suffix)
                late = p.truth.mask(field, new + suffix)
                if early & ~late:
                    raise ValueError("Declining support")
                for label_id, part in (
                    ("already", early),
                    ("acquired", late & ~early),
                    ("absent", ~late),
                ):
                    levels.append((field + suffix, label_id, part & rows))
    return levels


def changes(p: Panel) -> Series:
    """Use availability of the author alone to classify changes in writer success."""
    yield (
        *PART,
        "writer",
        "from",
        "to",
        "criterion",
        "phase",
        "n",
        "before",
        "after",
        "gains",
        "losses",
        "pages",
        "pages_better",
        "pages_worse",
        "max_abs",
    )
    for panel, task, label, rows in p.exposures():
        if label not in {"all", "new", "clear"}:
            continue
        for old, new in TRAJECTORIES:
            levels = classify(p, task, old, new, rows)
            for rule, hits in p.hits.items():
                pair = Comparison(hits.on(old), hits.on(new))
                for field, phase, part in levels:
                    counts = pair.counts(part)
                    if panel == "main":
                        signs = (
                            counts[0],
                            counts[-2],
                            counts[-1],
                            int(any(counts[-2:])),
                        )
                    else:
                        signs = pair.signs(p, part)
                    yield (
                        panel,
                        task,
                        label,
                        rule,
                        old,
                        new,
                        field,
                        phase,
                        *counts,
                        *signs,
                    )

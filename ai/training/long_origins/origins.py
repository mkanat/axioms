"""Extend a Collection only while two documents attest the same positions."""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
from itertools import accumulate, groupby
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.completion.run import aligned_rows, choose

if TYPE_CHECKING:
    from ai.training.completion.index import Index
    from ai.training.completion.run import Evidence


METHODS = (
    "nearest",
    "docs",
    "run",
    "skip",
    "pair",
    "block",
    "veto",
    "both",
    "reverse",
    "rotate",
)


def document_ends(corpus: str, index: Index) -> list[int]:
    """Map training paragraphs to their enclosing books or articles."""
    directory = ROOT / corpus
    if corpus == "pg19":
        ledger = (directory / "books.tsv").read_text(encoding="utf-8")
        lengths = [
            int(line.split("\t")[2])
            for line in ledger.splitlines()
            if line.startswith("train\t")
        ]
    else:
        with (directory / "train.ids").open(encoding="utf-8") as ids:
            groups = [(doc, sum(1 for _ in rows)) for doc, rows in groupby(ids)]
        if len({doc for doc, _ in groups}) != len(groups):
            raise ValueError("Training articles must occupy contiguous rows")
        lengths = [size for _, size in groups]
    ends = list(accumulate(lengths))
    if ends[-1] != len(index.starts) - 1:
        raise ValueError("Index and training document ledger disagree")
    return ends


@dataclass(frozen=True)
class Decision:
    """A Mass, additional distances to the left and example training rows."""

    word: int
    extra: tuple[int, ...] = ()
    rows: tuple[int, ...] = ()


def confirm(
    pool: list[Evidence], ends: list[int], extra: tuple[int, ...]
) -> Decision | None:
    """Require the same candidate in two documents, then count paragraphs."""
    by_word: dict[int, dict[int, int]] = {}
    for obs in pool:
        by_word.setdefault(obs.word, {}).setdefault(obs.row, obs.pos)
    best = (0, 0)
    choice = None
    for word, positions in by_word.items():
        if len(positions) < 2:
            continue
        score = (len(positions), -min(positions.values()))
        if score <= best:
            continue
        first, other = min(positions), max(positions)
        if other >= ends[bisect_right(ends, first)]:
            best = score
            choice = Decision(word, extra, (first, other))
    return choice


def extend(
    index: Index,
    ends: list[int],
    prefix: list[int],
    pool: list[Evidence],
    rule: str,
) -> tuple[Decision | None, list[Evidence]]:
    """Move left one column at a time. Accepted columns must hold jointly."""
    choice = None
    extra: tuple[int, ...] = ()
    distance = 4
    last = 3
    t = index.text
    starts = index.starts
    while distance <= len(prefix):
        far = distance + int(rule == "pair" and distance > last + 1)
        if far > len(prefix):
            break
        subset = [
            obs
            for obs in pool
            if obs.pos - far >= starts[obs.row]
            and t[obs.pos - distance] == prefix[-distance]
            and (far == distance or t[obs.pos - far] == prefix[-far])
        ]
        result = confirm(subset, ends, (*extra, *range(distance, far + 1)))
        if result:
            pool, choice, last = subset, result, far
            extra = result.extra
            distance = far + 1
        elif rule == "run":
            break
        else:
            distance += 1
    return choice, pool


def controls(prefix: list[int]) -> dict[str, list[int]]:
    """Keep the same Masses and final three positions in both controls."""
    old, local = prefix[:-3], prefix[-3:]
    half = len(old) // 2
    return {
        "reverse": old[::-1] + local,
        "rotate": old[half:] + old[:half] + local,
    }


def veto(local: Decision, result: tuple[Decision | None, list[Evidence]]) -> Decision:
    """Retain the local winner if even one long witness still allows it."""
    proposed, survivors = result
    if not proposed or any(obs.word == local.word for obs in survivors):
        return local
    return proposed


def witnesses(index: Index, prefix: list[int]) -> list[Evidence]:
    """Draw the shared local witnesses, abstaining for unknown final Masses."""
    if not prefix or prefix[-1] <= 0:
        return []
    return list(aligned_rows(index, prefix[-3:], set()))


def predict(index: Index, ends: list[int], prefix: list[int]) -> dict[str, Decision]:
    """Use all sampled training evidence for each comparison."""
    return select(index, ends, prefix, witnesses(index, prefix))


def select(
    index: Index, ends: list[int], prefix: list[int], rows: list[Evidence]
) -> dict[str, Decision]:
    """Keep sampled witnesses identical for the local rule and all extensions."""
    nearest = choose(rows, set(), "paired")
    if not nearest:
        return {}
    local = Decision(nearest.word, rows=tuple(obs.row for obs in nearest.support))
    pool = [obs for obs in rows if obs.aligned == 3]
    docs = confirm(pool, ends, ())
    if not docs:
        return dict.fromkeys(METHODS, local)
    result = {"nearest": local, "docs": docs}
    for rule in ("skip", "pair"):
        decision, _ = extend(index, ends, prefix, pool, rule)
        result[rule] = decision or local

    run = extend(index, ends, prefix, pool, "run")
    result["run"] = run[0] or local
    result["veto"] = veto(local, run)
    block = len(result["run"].extra) >= 2
    result["block"] = result["run"] if block else local
    result["both"] = result["veto"] if block else local
    for name, words in controls(prefix).items():
        result[name] = veto(local, extend(index, ends, words, pool, "run"))
    return result

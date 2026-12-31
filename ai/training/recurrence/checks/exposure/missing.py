"""Locate the shortest missing Collection in answers assembled from known words."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.recurrence.checks.exposure.parts import sequences, spans
from ai.training.recurrence.checks.exposure.prepare import OUT, numbers
from ai.training.recurrence.checks.exposure.project import letters
from ai.training.recurrence.checks.exposure.score import (
    Site,
    duplicated,
    indexes,
    issued,
    labels,
    report,
    sites,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.checks.exposure.project import Words
    from ai.training.recurrence.checks.exposure.score import Case, Sites


def locations() -> Iterator[tuple[Words, Site]]:
    """Require complete correspondence of the requests and evidence."""
    with (
        (OUT / "pieces").open(encoding="utf-8") as pieces,
        (OUT / "locations").open(encoding="utf-8") as results,
    ):
        for q, written, raw in zip(sequences(), pieces, results, strict=True):
            if written.split() != [str(len(q)), *q]:
                raise ValueError("Unexpected subsequence")
            site = Site(*numbers(raw))
            if not site.valid(q):
                raise ValueError("Malformed witness")
            yield q, site


def found(projected: dict[Words, Sites]) -> set[Words]:
    """Check full alphabetic sequences against their independent search results."""
    table = dict(locations())
    for q, evidence in projected.items():
        alpha = letters(q)
        if alpha and table[alpha] != evidence.alpha:
            raise ValueError("Different alphabetic witnesses")
    hits = {q for q, site in table.items() if site.row >= 0}
    for q in hits:
        if len(q) > 1 and (q[1:] not in hits or q[:-1] not in hits):
            raise ValueError("Missing necessary part of a witnessed Collection")
    print(
        len(table), "requests", len(hits), "present", len(table) - len(hits), "absent"
    )
    return hits


def shortest(case: Case, seen: set[Words]) -> tuple[int, int, str]:
    """Return word count, shortest unseen width and any unseen pair locations."""
    words = letters(case.reply)
    opening = letters(case.opening())
    left = len(letters(case.reply[: case.step]))
    right = left + len(opening)
    if case.step + case.width > 6 or words[left:right] != opening:
        raise ValueError("Incomplete X")
    width = 0
    edges: set[str] = set()
    for i, j in spans(words):
        if words[i:j] in seen:
            continue
        if not (i < left < j or i < right < j):
            raise ValueError("An unseen span does not touch an edge of X")
        if width == 0:
            width = j - i
        if j - i == 2:
            edges.add("left" if i < left < j else "right")
    if not width:
        raise ValueError("No missing span")
    return len(words), width, "_".join(sorted(edges))


def run(split: str, projected: dict[Words, Sites], seen: set[Words]) -> None:
    """Restrict to the same strict clear panel with X seen in full."""
    rows = list(issued(split))
    raw = indexes(split, rows)
    known = set((OUT / "known").read_text(encoding="utf-8").splitlines())
    repeated = duplicated(split)
    groups: dict[str, list[Case]] = defaultdict(list)
    for case in rows:
        if "strict.clear.known_x" not in labels(case, repeated, raw, known, projected):
            continue
        words, missing, pair = shortest(case, seen)
        groups["all"].append(case)
        groups[f"words{words}.shortest{missing}"].append(case)
        if missing == words:
            groups["proper_parts_seen"].append(case)
        if missing == 2:
            groups["unseen_pair"].append(case)
            groups[f"unseen_pair.{pair}"].append(case)
        else:
            groups["all_pairs_seen"].append(case)
    for label, cases in sorted(groups.items()):
        report(split, label, cases)


if __name__ == "__main__":
    evidence = sites()
    present = found(evidence)
    print(
        "split group issued future6 hits pages pages_hit events events_hit replies replies_hit first_reply_hit alpha_strings_hit"
    )
    for panel in ("dev", "test"):
        run(panel, evidence, present)

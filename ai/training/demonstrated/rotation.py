"""Rotate the original eight training buckets, rebuilding both sources of movements."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import number
from ai.training.corpus.tatoeba import DEST
from ai.training.demonstrated.alignment import load
from ai.training.demonstrated.motion import (
    WIDTH,
    Move,
    demonstrated,
    english,
    moves,
    unlinked,
)
from ai.training.demonstrated.sensitivity import predict
from ai.training.demonstrated.transfer import Inventory, questions, score, subsets

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.completion.index import Index
    from ai.training.demonstrated.alignment import Corpus, IDs, Text
    from ai.training.demonstrated.transfer import Panel

BUCKETS = range(2, 10)
type Masks = dict[Move, int]


def bucket(group: int) -> int:
    """Recover the original split using the same numeric component ID."""
    part = number(str(group)) % 10
    if part not in BUCKETS:
        raise ValueError("Unexpected development or test component")
    return part


def usable(part: int, *, ck: bool) -> int:
    """Mark the seven training sets containing this bucket, twice for the owner check."""
    first = 255 ^ (1 << (part - 2))
    return first if ck else first | (first << 8)


def observed(table: Index) -> dict[Text, int]:
    """Mark exactly which rows each training set can use, preserving duplicate owners."""
    texts: dict[Text, int] = {}
    starts = table.starts
    with (
        (DEST / "train.groups").open(encoding="utf-8") as groups,
        (DEST / "train.owners").open(encoding="utf-8") as owners,
    ):
        for i, group, owner in zip(range(len(starts) - 1), groups, owners, strict=True):
            text = tuple(
                table.words[x] for x in table.text[starts[i] : starts[i + 1] - 1]
            )
            texts[text] = texts.get(text, 0) | usable(
                bucket(int(group)), ck=owner.strip() == "CK"
            )
    return texts


def whole_rows(rows: dict[Text, int]) -> Masks:
    """Require both opposite orders to be present inside each permitted training set."""
    masks: Masks = defaultdict(int)
    for row, where in rows.items():
        for i, mass in enumerate(row[:-1]):
            if not mass.isalpha() or row[i + 1] == mass:
                continue
            for j in range(i + 1, min(len(row), i + WIDTH + 1)):
                if not row[j][0].isalpha():
                    break
                if row[j] == mass:
                    continue
                candidate = row[:i] + row[i + 1 : j + 1] + (mass,) + row[j + 1 :]
                together = where & rows.get(candidate, 0)
                if together:
                    for movement in moves(row, candidate):
                        masks[movement] |= together
    return dict(masks)


def linked(data: Corpus) -> tuple[Masks, dict[int, list[IDs]]]:
    """Record English links in the bucket of their whole component."""
    masks: Masks = defaultdict(int)
    references: dict[int, list[IDs]] = defaultdict(list)
    for i, j in data.direct:
        a, b = data.rows[i], data.rows[j]
        if a.group != b.group:
            raise ValueError("A link crosses components")
        part = bucket(a.group)
        references[part].append((i, j))
        where = usable(part, ck="CK" in {a.owner, b.owner})
        for move in moves(a.text, b.text):
            masks[move] |= where
    return dict(masks), dict(references)


def available(masks: Masks, part: int, *, exclude: bool = False) -> set[Move]:
    """Choose exactly one of the 16 training sets."""
    slot = (8 if exclude else 0) + part - 2
    return {m for m, mask in masks.items() if mask & (1 << slot)}


class Result(NamedTuple):
    """Record one independent bucket's source counts and component averages."""

    part: int
    source: str
    screen: str
    rule: str
    size: int
    groups: int
    copied: int
    right: int
    average: float


def evaluate(part: int, panel: Panel, direct: Masks, text: Masks) -> Iterable[Result]:
    """Keep all evaluation screens independent of which training evidence is supplied."""
    observations = available(text, part)
    cases = subsets(panel, observations, set())
    for remove in (False, True):
        data = available(direct, part, exclude=remove)
        all_rows = available(text, part, exclude=remove)
        if data - all_rows:
            raise ValueError("An observed link lacks both English rows")
        for name, source in (("text", all_rows), ("linked", data)):
            inventory = Inventory(source)
            prompts = cases["others"] if remove else cases["all"]
            outputs = {
                i: predict(inventory, panel.corpus.rows[i].text) for i in prompts
            }
            can_copy = {i for i, pred in outputs.items() if "exact" in pred}
            if not remove and name == "text":
                cases["new_no_copy"] = cases["new"] - can_copy
            for label, ids in cases.items():
                if label not in {
                    "all",
                    "new",
                    "others",
                    "new_others",
                    "new_frame",
                    "new_no_copy",
                }:
                    continue
                if remove and label not in {"others", "new_others"}:
                    continue
                if not ids:
                    continue
                groups = len({panel.corpus.rows[i].group for i in ids})
                for rule in (
                    "fixed",
                    "origins",
                    "frame",
                    "reverse_origins",
                    "agreement",
                ):
                    outcome = score(panel, ids, outputs, rule)
                    yield Result(
                        part,
                        ("remove_" if remove else "") + name,
                        label,
                        rule,
                        len(ids),
                        groups,
                        len(can_copy & ids),
                        outcome.right,
                        outcome.groups,
                    )


def summarize(results: list[Result]) -> None:
    """Weight the bucket rates by their exact source and component counts."""
    summaries: dict[tuple[str, str, str], list[Result]] = defaultdict(list)
    for r in results:
        summaries[(r.source, r.screen, r.rule)].append(r)
        print("bucket", *r[:-1], f"{r.average:.2f}")
    for key, items in sorted(summaries.items()):
        rates = [100 * r.right / r.size for r in items]
        groups = sum(r.groups for r in items)
        pooled = sum(r.average * r.groups for r in items) / groups
        print(
            "total",
            *key,
            len(items),
            sum(r.size for r in items),
            sum(r.copied for r in items),
            sum(r.right for r in items),
            groups,
            f"{pooled:.2f}",
            f"{min(rates):.2f}",
            f"{max(rates):.2f}",
        )


def main() -> None:
    """Audit the union of buckets before scoring held-out direct links."""
    data = load("train")
    supplied, links = linked(data)
    index = english(exclude=False)
    unmarked = whole_rows(observed(index))
    for flag in (False, True):
        kept = [
            (i, j)
            for i, j in data.direct
            if not flag or "CK" not in {data.rows[i].owner, data.rows[j].owner}
        ]
        union = set().union(*(available(supplied, k, exclude=flag) for k in BUCKETS))
        if union != demonstrated(data, kept):
            raise ValueError("Incomplete direct training inventory")
        union = set().union(*(available(unmarked, k, exclude=flag) for k in BUCKETS))
        if union != unlinked(index, exclude=flag, build=False):
            raise ValueError("Incomplete English training inventory")
    results = []
    covered: set[int] = set()
    for part in BUCKETS:
        panel = questions(data, links[part])
        if covered.intersection(panel.alternatives):
            raise ValueError("Repeated source across buckets")
        covered.update(panel.alternatives)
        print(
            "training",
            part,
            len(links[part]),
            panel.all_sources,
            len(panel.alternatives),
            len(available(supplied, part)),
            len(available(unmarked, part)),
            flush=True,
        )
        results.extend(evaluate(part, panel, supplied, unmarked))
    summarize(results)


if __name__ == "__main__":
    main()

"""Measure spelling, position changes and answers absent from the prompt."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations, groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.prompts import extra, labels
from ai.training.prose.prompts.audit import DIRECT, bundle
from ai.training.prose.prompts.issue import STUDIES
from ai.training.prose.prompts.prepare import ASSIGNMENTS, choices, roles
from ai.training.prose.prompts.prepare import labels as accounts
from ai.training.prose.prompts.source import SLOTS, fold, rows
from ai.training.prose.prompts.tables import REPORTS, Table

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.prompts.audit import Book
    from ai.training.prose.prompts.prepare import TestCase
    from ai.training.prose.prompts.stream import Response, Strings


def recognized(q: TestCase, reply: Response) -> int:
    """Require the entire name starting at the next position."""
    matches = [
        i for i, name in enumerate(q.options) if reply.words[: len(name)] == name
    ]
    if len(matches) > 1:
        raise ValueError("Overlapping names")
    return matches[0] if matches else -1


class Readout(NamedTuple):
    """Keep the third possible answer separate from the two opposing labels."""

    desired: int
    observed: int
    reply: Response

    def good(self) -> bool:
        """Judge the required unit and leave everything following it unchecked."""
        return self.observed == self.desired


def compare(a: Readout, b: Readout) -> dict[str, int]:
    """Separate following a change, following a distraction and giving no name."""
    return {
        "n": 1,
        "different": a.reply != b.reply,
        "different_first": a.reply.first(1) != b.reply.first(1),
        "different_word": bool(
            a.reply.words and b.reply.words and a.reply.words[0] != b.reply.words[0]
        ),
        "both_provided": min(a.observed, b.observed) >= 0,
        "both_good": a.good() and b.good(),
        "one_good": a.good() != b.good(),
        "both_none": max(a.observed, b.observed) < 0,
        "same_provided": a.observed == b.observed >= 0,
        "other_way": a.desired != b.desired
        and a.observed == b.desired
        and b.observed == a.desired,
    }


def main_label(q: TestCase) -> str:
    """Read the author ID, removing any added replication suffix."""
    return q.family.rsplit("-", 1)[0].rstrip("1234")


def pair_kind(left: Strings, right: Strings) -> str:
    """Use the actual changed positions, independent of the author's theme."""
    changes = sum(a != b for a, b in zip(left, right, strict=True))
    if changes == 1:
        return "single"
    if Counter(left) == Counter(right):
        return "swap" if changes == 2 else "reorder"
    return "other"


def choices_score(book: Book, dest: Path = REPORTS) -> None:
    """Compare full open responses that received no proposed targets."""
    scores = Table("set", "method", "scope")
    for track, validated in (
        ("pairs", labels.vote(labels.PAIRS)),
        ("more", extra.vote()),
    ):
        for family, items in groupby(choices(track), lambda q: q.family):
            first, second = items
            kind = pair_kind(
                tuple(first.text.prompt.split()), tuple(second.text.prompt.split())
            )
            groups = ["all", kind, main_label(first)]
            if family in validated.families:
                groups.append("supported")
            for m in STUDIES[track]:
                a, b = [
                    Readout(
                        q.correct,
                        recognized(q, book[q.text.code()][m]),
                        book[q.text.code()][m],
                    )
                    for q in (first, second)
                ]
                results = compare(a, b)
                expected = [first.expected, second.expected]
                replies = (a.reply, b.reply)
                results.update(
                    opened=2,
                    target=a.good() + b.good(),
                    competing=sum(x.observed >= 0 and not x.good() for x in (a, b)),
                    neither=sum(x.observed < 0 for x in (a, b)),
                    any_written=sum(bool(x.words) for x in replies),
                    through6=sum(
                        x.first(6) == y.first(6)
                        for x, y in zip(replies, expected, strict=True)
                    ),
                    through12=sum(
                        x == y.first(12) for x, y in zip(replies, expected, strict=True)
                    ),
                )
                for k in (6, 12):
                    results[f"eligible{k}"] = sum(len(y.words) >= k for y in expected)
                    results[f"real{k}"] = sum(
                        len(y.words) >= k and x.first(k) == y.first(k)
                        for x, y in zip(replies, expected, strict=True)
                    )
                for scope in groups:
                    scores.add((track, m, scope), **results)
    scores.save(dest, "open_choices")


def swaps(
    tag: tuple[str, ...],
    entries: dict[tuple[str, int], Readout],
    scores: Table,
    related: Table,
) -> None:
    """Hold one role fixed while two exchange occupants."""
    if len(entries) != 18:
        raise ValueError(tag)
    trios = sum(
        all(entries[(order, slot)].good() for slot in SLOTS) for order in ASSIGNMENTS
    )
    stable = sum(
        all(entries[(order, slot)].good() for order in ASSIGNMENTS) for slot in SLOTS
    )
    scores.add(
        tag,
        families=1,
        complete=trios == 6,
        any_correct=any(a.good() for a in entries.values()),
        triples=6,
        triple_right=trios,
        positions=3,
        position_right=stable,
    )
    for left, right in combinations(ASSIGNMENTS, 2):
        if sum(a != b for a, b in zip(left, right, strict=True)) != 2:
            continue
        for slot in SLOTS:
            a, b = entries[(left, slot)], entries[(right, slot)]
            effect = "retain" if a.desired == b.desired else "change"
            related.add((*tag, effect), **compare(a, b))


def cue_opportunities() -> dict[tuple[str, str], str]:
    """Classify rewordings by the last Mass before the name in the record."""
    out = {}
    for line in rows("roster"):
        last = [fold(line.fields[i])[-1] for i in (1, 2, 3)]
        past = fold(line.fields[0])
        for slot in SLOTS:
            token = fold(line.fields[4 + slot])[-1]
            if token == last[slot]:
                cue = "unique" if last.count(token) == 1 else "shared"
            elif token in last:
                cue = "other"
            else:
                cue = "elsewhere" if token in past else "absent"
            out[(line.key, str(slot))] = cue
    return out


def names(book: Book, unknown: set[str], dest: Path = REPORTS) -> None:
    """Rotate a fixed set of names through three roles with two wordings each."""
    scores = Table("spelling", "wording", "location", "method")
    related = Table("spelling", "wording", "location", "method", "effect")
    balance = Table("spelling", "wording", "location", "method", "role")
    opportunities = cue_opportunities()
    wording = Table("spelling", "location", "method", "cue")
    inventory: dict[str, set[str]] = defaultdict(set)
    for _family, variants in groupby(roles(), lambda q: q.family):
        blocks: dict[tuple[str, ...], dict[tuple[str, int], Readout]] = defaultdict(
            dict
        )
        for q in variants:
            mode, form, place, order, slot = q.tag.split("/")
            goal = q.goal()
            inventory[mode].update(goal)
            for m, r in book[q.text.code()].items():
                tag = mode, form, place, m
                a = Readout(q.correct, recognized(q, r), r)
                blocks[tag][(order, int(slot))] = a
                unseen = any(w in unknown for w in goal)
                scores.add(
                    tag,
                    n=1,
                    first=goal[:1] == r.words[:1],
                    correct=a.good(),
                    wrong=a.observed >= 0 and not a.good(),
                    none=a.observed < 0,
                    period=r.words[: len(goal) + 1] == (*goal, "."),
                    closed=r == q.expected,
                    unknown=unseen,
                    unknown_good=unseen and a.good(),
                    at_limit=r.stop == "limit",
                    abstain=r.stop == "abstain",
                )
                balance.add(
                    (*tag, slot),
                    n=1,
                    good=a.good(),
                    none=a.observed < 0,
                    closed=r == q.expected,
                )
                if form == "reword":
                    wording.add(
                        (mode, place, m, opportunities[(q.family, slot)]),
                        n=1,
                        good=a.good(),
                        wrong=a.observed >= 0 and not a.good(),
                        none=a.observed < 0,
                    )
        for tag, entries in blocks.items():
            swaps(tag, entries, scores, related)
    inventory_table(inventory, dest, unknown)
    scores.save(dest, "roles")
    related.save(dest, "swaps")
    balance.save(dest, "balance")
    wording.save(dest, "opportunities")


def inventory_table(
    inventory: dict[str, set[str]], dest: Path, unknown: set[str]
) -> None:
    """Count distinct observed and available name spellings separately."""
    counts = Table("spelling")
    for name, pool in inventory.items():
        counts.add(
            (name,),
            distinct=len(pool),
            absent=len(pool & unknown),
            present=len(pool - unknown),
        )
    counts.save(dest, "names")


def versions(book: Book, dest: Path = REPORTS) -> None:
    """Exchange the final label while preserving the paragraphs' order."""
    scores = Table("spelling", "where", "method")
    for _, variants in groupby(accounts(), lambda q: q.family):
        blocks: dict[tuple[str, ...], list[Readout]] = defaultdict(list)
        for q in variants:
            mode, place, order, slot, orientation = q.tag.split("/")
            for m, r in book[q.text.code()].items():
                tag = (mode, place, m, order, slot)
                if int(orientation) != len(blocks[tag]):
                    raise ValueError(tag)
                blocks[tag].append(Readout(q.correct, recognized(q, r), r))
        for (mode, place, m, _, _), pair in blocks.items():
            x, y = pair
            events = compare(x, y)
            events.update(
                questions=2,
                correct=x.good() + y.good(),
                obsolete=(x.observed == y.desired) + (y.observed == x.desired),
                third=sum(z.observed not in {-1, x.desired, y.desired} for z in pair),
                none=sum(z.observed < 0 for z in pair),
                always_first=x.observed == y.observed == x.desired,
                always_last=x.observed == y.observed == y.desired,
            )
            scores.add((mode, place, m), **events)
    scores.save(dest, "versions")


if __name__ == "__main__":
    run = bundle().book("pairs", "more", "roles", "labels")
    choices_score(run)
    names(run, set((DIRECT / "spellings.tsv").read_text(encoding="utf-8").splitlines()))
    versions(run)

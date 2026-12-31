"""Suppress one admitted pair at a time on every reversal in exactness."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.links.lookup import Paragraphs
from ai.training.revisions.locations import replay
from ai.training.revisions.locations.score import panel
from ai.training.revisions.locations.write import METHODS, SCOPE, base, pages

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.corpus.revisions.controls import Location
    from ai.training.revisions.locations.score import Reply, Result
    from ai.training.revisions.locations.write import Task


class Witness(NamedTuple):
    """One edge, its time of admission and a resulting proposal."""

    x: int
    y: int
    round_no: int
    outcome: int

    def show(self) -> str:
        """Serialize numeric evidence with a single unambiguous separator."""
        return ",".join(map(str, self))


class Effect(NamedTuple):
    """Compare interventions to the complete proposal and to the first pass."""

    changes: tuple[Witness, ...]
    restores: tuple[Witness, ...]
    flips: tuple[Witness, ...]
    nearest: Witness


def bounded(item: Task, state: replay.Matches, p: int) -> int:
    """Treat an out-of-bounds position as an abstention, as in the writer."""
    q = replay.project(state, p)[0]
    return q if 0 <= q < len(item.y) else -1


def remove(item: Task, p: int, edge: Location, round_no: int) -> Witness:
    """Re-run the reciprocal expansion from the initial state under one veto."""
    states = replay.stages(item, "last", edge)
    if any(state.get(edge[0]) == edge[1] for state in states):
        raise ValueError("Forbidden pair still present")
    return Witness(*edge, round_no, bounded(item, states[-1], p))


def evaluate(item: Task, p: int, one: int, final: int, targets: set[int]) -> Effect:
    """Keep all interventions, including unsuccessful reversals of an error."""
    history = replay.stages(item, "last")
    if (
        len(history) < 3
        or bounded(item, history[1], p) != one
        or bounded(item, history[-1], p) != final
        or (one in targets) == (final in targets)
    ):
        raise ValueError("No recorded reversal in exactness")
    first_round = sorted(history[1].items() - history[0].items())
    changed = tuple(
        witness
        for edge in first_round
        if (witness := remove(item, p, edge, 1)).outcome != final
    )
    restored = tuple(w for w in changed if w.outcome == one)
    flipped = tuple(w for w in changed if (w.outcome in targets) != (final in targets))
    a = replay.nearest(sorted(history[-1]), p)[0]
    b = history[-1][a]
    r = next(r for r, h in enumerate(history) if a in h)
    if r < 2:
        raise ValueError("The final nearest origin was already available")
    return Effect(changed, restored, flipped, remove(item, p, (a, b), r))


def examples(split: str, scope: str) -> Iterator[tuple[Task, Result]]:
    """Associate every scored query with its masked writer input."""
    held: dict[int, Task] = {}

    def answers() -> Iterator[Reply]:
        for task, rows in replay.checked(base(split, scope)):
            held[task.old] = task
            yield from rows

    stream = answers()
    for source in pages(split, scope):
        for result in panel(source, stream, scope):
            if ("one" in result.hits) != ("last" in result.hits):
                item = held[result.offer.old]
                if item.new != result.offer.new:
                    raise ValueError("Wrong masked paragraph")
                yield item, result
        held.clear()
    if next(stream, None):
        raise ValueError("Unused queries")


def first(witnesses: tuple[Witness, ...]) -> str:
    """Distinguish absence of a witness from a witness issuing no answer."""
    return witnesses[0].show() if witnesses else "-"


def run(split: str, scope: str) -> None:
    """Retain auditable numeric addresses and aggregate while re-scoring."""
    folder = base(split, scope)
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    with (
        (folder / "removals.tsv").open("w", encoding="ascii") as file,
        Paragraphs(split) as later,
    ):
        print(
            "page",
            "revision",
            "old",
            "at",
            "new",
            "targets",
            "effect",
            "one",
            "last",
            "ordinal",
            "triple",
            "forward",
            "backward",
            "changed",
            "restored",
            "flipped",
            "nearest",
            sep="\t",
            file=file,
        )
        for item, result in examples(split, scope):
            offer = result.offer
            actual = {q for j, q in result.present if j == result.j}
            options = dict(zip(METHODS, offer.proposals, strict=True))
            one, final = options["one"], options["last"]
            effect = evaluate(item, offer.at, one, final, actual)
            tag = "gain" if "last" in result.hits else "loss"
            page = later.by_row(item.new)
            print(
                page.page,
                page.revision,
                item.old,
                offer.at,
                item.new,
                ",".join(map(str, sorted(actual))),
                tag,
                one,
                final,
                options["ordinal"],
                options["triple"],
                options["forward"],
                options["backward"],
                first(effect.changes),
                first(effect.restores),
                first(effect.flips),
                effect.nearest.show(),
                sep="\t",
                file=file,
            )
            t = totals[tag]
            t["n"] += 1
            t["trials"] += offer.one
            t["changed"] += bool(effect.changes)
            t["restored"] += bool(effect.restores)
            t["flipped"] += bool(effect.flips)
            t["nearest_changed"] += effect.nearest.outcome != final
            t["nearest_flipped"] += (effect.nearest.outcome in actual) != (
                final in actual
            )
            t["nearest_later"] += effect.nearest.round_no > 2
            t["ordinal_or_triple"] += bool({"ordinal", "triple"} & result.hits)
            t["either_direction"] += bool({"forward", "backward"} & result.hits)
            t["either_simple"] += bool(
                {"ordinal", "triple", "forward", "backward"} & result.hits
            )
    with (folder / "effects.tsv").open("w", encoding="ascii") as out:
        names = tuple(next(iter(totals.values()), {}))
        print("effect", *names, sep="\t", file=out)
        for key, values in sorted(totals.items()):
            print(key, *(values[k] for k in names), sep="\t", file=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--scope", choices=SCOPE, default="full")
    args = parser.parse_args()
    run(args.split, args.scope)

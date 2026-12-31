"""Read only source-side positions, including a local rotation of followers."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.expand.align import Origins
from ai.training.initials.expand.context import INITIALS
from ai.training.initials.expand.continuation import Direct, Inherited, propose
from ai.training.initials.expand.internal.source import (
    CATALOG,
    EXPANDED,
    FOLDER,
    LIST,
    partition,
)
from ai.training.initials.expand.longer import Longer, projected
from ai.training.initials.expand.observe import ROOT
from ai.training.initials.expand.write import Answer, tag

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.initials.expand.align import Groups
    from ai.training.initials.expand.context import Prompt
    from ai.training.initials.expand.continuation import Totals
    from ai.training.initials.expand.observe import Form

LEDGER = FOLDER / "answers.jsonl"
type Catalog = dict[int, tuple[str, str]]


def catalog() -> Catalog:
    """Use fresh IDs restricted to the selected source pages."""
    result: Catalog = {}
    with CATALOG.open(encoding="utf-8") as f:
        for line in f:
            n, x, name = line.rstrip("\n").split("\t")
            pair = x, name.casefold()
            if result.setdefault(int(n), pair) != pair:
                raise ValueError("Conflicting names")
    return result


class Pending(NamedTuple):
    """Keep the first and last links while the interval is open."""

    first: str
    last_name: str
    last: str


class Permissions:
    """Compare offsets and a shifted +1 column with unchanged local frequencies."""

    def __init__(self, questions: Sequence[Prompt]) -> None:
        """One instance holds just one short spelling."""
        self.data = Longer(questions)
        self.previous: Totals = defaultdict(Counter)
        self.shifted: Totals = defaultdict(Counter)
        self.tail: dict[str, Pending] = {}
        self.changed = self.n = 0

    def add(self, page: int, name: str, left: Form, right: str) -> None:
        """Give this follower to the preceding occurrence with this left neighbor."""
        self.n += 1
        self.data.add(page, name, left, right)
        before = left[-1] if left else ""
        self.previous[name][before] += 1
        last = self.tail.get(before)
        if last is not None:
            self.shifted[last.last_name][right] += 1
            self.changed += last.last != right
        self.tail[before] = Pending(last.first if last else right, name, right)

    def finish(self) -> None:
        """Close the cycles and verify the marginals before evaluating a pair."""
        for record in self.tail.values():
            self.shifted[record.last_name][record.first] += 1
            self.changed += record.last != record.first
        self.tail.clear()
        seen, displaced = Counter[str](), Counter[str]()
        for name, positions in self.data.group.items():
            expected = positions[()]
            actual = self.shifted[name]
            if actual.total() != expected.total():
                raise ValueError("Changed number of occurrences")
            seen.update(expected)
            displaced.update(actual)
        if seen != displaced or seen.total() != self.n:
            raise ValueError("Changed right column")

    def after(self) -> Totals:
        """Count each observed +1 at the long origin without any left condition."""
        result: Totals = defaultdict(Counter)
        for name, table in self.data.group.items():
            result[name] = table[()]
        return result


def load(
    j: str, mask: bytes, names: Catalog, requests: dict[str, list[Prompt]]
) -> dict[str, Permissions]:
    """No occurrence from the target pages may contribute to the counts."""
    evidence = {x: Permissions(qs) for x, qs in requests.items()}
    with (EXPANDED / (j + ".tsv")).open(encoding="utf-8") as f:
        for line in f:
            i, d, _, _, left, right = line.rstrip("\n").split("\t")
            p = int(d)
            if mask[p]:
                x, name = names[int(i)]
                if x in evidence:
                    evidence[x].add(
                        p, name, tuple(left.casefold().split()), right.casefold()
                    )
    for item in evidence.values():
        item.finish()
    return evidence


def raw(
    j: str, mask: bytes, training: Groups, requests: dict[str, list[Prompt]]
) -> dict[str, Direct]:
    """Filter the raw first occurrences to source articles before counting columns."""
    confirmed = {
        x: {r.page for r in training.earlier[x] if r.kind in {"contract", "immediate"}}
        | training.conflicts[x]
        for x in requests
    }
    result = {x: Direct(qs) for x, qs in requests.items()}
    with (ROOT / "train.first" / (j + ".tsv")).open(encoding="utf-8") as f:
        for line in f:
            x, d, _, _, left, right = line.rstrip("\n").split("\t")
            if x in result and mask[int(d)]:
                result[x].add(
                    tuple(left.casefold().split()),
                    right.casefold(),
                    marked=int(d) in confirmed[x],
                )
    return result


def answer(
    x: str, training: Groups, qs: list[Prompt], data: Longer, direct: Direct
) -> Iterator[Answer]:
    """Use precisely the reading and transfer decisions from the first experiment."""
    cases = training.earlier[x]
    passages = Origins(cases, qs)
    roles = Inherited(training.later[x], cases)
    for q in qs:
        result = passages.read(q)
        result.choices.update(data.confirm(q, passages, result))
        after = propose(q, result, direct, roles)
        after.update(projected(q, data, direct, result.choices))
        members = result.pages & passages.represented[result.choices["align"]]
        first = (members & -members).bit_length() - 1
        yield Answer(
            tag(q),
            result.choices,
            after,
            cases[first].page,
            result.fit,
            result.also,
            result.known,
            result.shared_label,
        )


def write() -> None:
    """Write a ledger in the same schema without receiving the names or followers."""
    mask, names = LIST.read_bytes(), catalog()
    n = moved = full = 0
    with LEDGER.open("w", encoding="utf-8") as out:
        for j in INITIALS:
            training, held = partition(mask, j)
            qs = {x: [r.prompt for r in rows] for x, rows in held.items()}
            direct = raw(j, mask, training, qs)
            observed = load(j, mask, names, qs)
            for x in sorted(qs):
                moved += observed[x].changed
                full += observed[x].n
                for prediction in answer(
                    x, training, qs[x], observed[x].data, direct[x]
                ):
                    if not mask[prediction.page]:
                        raise ValueError("Witness outside source")
                    out.write(json.dumps(prediction, separators=(",", ":")) + "\n")
                    n += 1
            print(j, "answers", n, "unlinked", full, "moved", moved, flush=True)
            del observed, direct, training, held, qs


if __name__ == "__main__":
    write()

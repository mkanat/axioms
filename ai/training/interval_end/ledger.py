"""Read predictions in request order and join only at scoring time."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.interval_end.write import HEADER, LOCAL, METHODS, RECORD

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.interval_end.population import Document


class Action(NamedTuple):
    """The selected opener is at distance d and has width one or two."""

    width: int
    d: int
    z: int
    witnesses: int

    def origin(self, prefix: list[int]) -> list[int]:
        """Recover the exact spelling numbers of the earlier observed Masses."""
        return prefix[1 - self.d - self.width : 1 - self.d]


class Case(NamedTuple):
    """One visible prefix, actual endpoint and precomputed alternatives."""

    row: int
    p: int
    given: list[int]
    answer: int
    direct: tuple[int, ...]
    width: int
    flags: int
    actions: dict[str, Action]

    def word(self, name: str) -> int:
        """Use the nearest answer when there is no override."""
        if name in LOCAL:
            return self.direct[LOCAL.index(name)]
        return self.actions[name].z if name in self.actions else self.direct[1]


def cases(source: Document, path: Path) -> Iterator[Case]:
    """Check coordinates and last visible spelling for each prefix."""
    data = path.read_bytes()
    k = 0
    for row, p, given in source.requests():
        entry = HEADER.unpack_from(data, k)
        if (row, p, given[-1]) != entry[:3]:
            raise ValueError("Predictions have different prompts")
        k += HEADER.size
        actions: dict[str, Action] = {}
        for _ in range(entry[9]):
            method, w, d, z, count = RECORD.unpack_from(data, k)
            k += RECORD.size
            actions[METHODS[int(method)]] = Action(w, d, z, count)
        line = source.rows[row]
        target = line[p] if p < len(line) else 0
        yield Case(row, p, given, target, entry[3:7], entry[7], entry[8], actions)
    if len(data) != k:
        raise ValueError("Unscored answers")

"""Give the writer known pairs to separate incorrect from missed associations."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.unpaired.cohort import OUT, joined, reverse, selection
from ai.training.editions.unpaired.controls import Inventories, exchange, load

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.corpus.editions.lookup import Row
    from ai.training.editions.unpaired.controls import Slots


def keys(rows: list[Row], edition: str) -> list[int]:
    """Recover the hidden row at each index. Ties here are indistinguishable."""
    return sorted(range(len(rows)), key=lambda i: rows[i].text[edition])


class Truth(NamedTuple):
    """Restore editorial addresses only after pairing the two inventories."""

    rows: list[Row]
    left: list[int]
    right: list[int]

    @classmethod
    def restore(cls, pair: str, data: Inventories) -> Truth:
        """Require the same two input multisets used in discovery."""
        a, b = pair.split("-")
        rows = list(joined(pair, "train"))
        result = cls(rows, keys(rows, a), keys(rows, b))
        for e, ids, lines in (
            (a, result.left, data.left),
            (b, result.right, data.right),
        ):
            if any(rows[i].text[e] != line for i, line in zip(ids, lines, strict=True)):
                raise ValueError("Prepared inventories and reference data differ")
        return result

    def pairs(self) -> Slots:
        """Recover the external one-to-one assignment, including repetitions."""
        indices = {idx: j for j, idx in enumerate(self.right)}
        return [(i, indices[idx]) for i, idx in enumerate(self.left)]


def reference_pairs(
    data: Inventories, second: Slots, oracle: Slots
) -> Iterator[tuple[str, Slots]]:
    """Correct discoveries one side at a time and hold selection size fixed."""
    source, target = dict(oracle), dict(exchange(oracle))
    x, y = Counter(data.left), Counter(data.right)
    if any(x[data.left[i]] != 1 or y[data.right[j]] != 1 for i, j in second):
        raise ValueError("Ambiguous wording in a unique reciprocal choice")
    yield "oracle", oracle
    yield "source", [(i, source[i]) for i, _ in second]
    yield "target", [(target[j], j) for _, j in second]
    yield "verified", [(i, j) for i, j in second if source[i] == j]
    yield "quota", data.sample(oracle, len(second))


def references(pair: str, out: Path = OUT) -> None:
    """Create only the explicitly privileged controls."""
    root = out / pair
    data = Inventories.open(root)
    second = load(root / "align" / "second.ids")
    oracle = Truth.restore(pair, data).pairs()
    for name, offered in reference_pairs(data, second, oracle):
        data.save(root, name, offered)
        other = {"source": "target", "target": "source"}.get(name, name)
        data.swap().save(out / reverse(pair), other, exchange(offered))
        print(pair, name, len(offered), flush=True)


if __name__ == "__main__":
    for subject in selection(__doc__):
        references(subject)

"""Look for the same one-word exchanges in separate linked utterances."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.frames import TATOEBA
from ai.training.bridges.readings import displays
from ai.training.bridges.sets import EDGES, ORDERS, read

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.bridges.sets import Link, Pair


class Source(NamedTuple):
    """Name and credit a Tatoeba utterance."""

    uid: str
    author: str
    text: str


def original() -> dict[str, Source]:
    """Confirm that each possible use of a word has a complete training witness."""
    targets = {s for d in displays() for s in (d.first, d.second)}
    seen: dict[str, Source] = {}
    with (
        (TATOEBA / "train.ids").open(encoding="utf-8") as ids,
        (TATOEBA / "train.owners").open(encoding="utf-8") as authors,
        (TATOEBA / "train.txt").open(encoding="utf-8") as rows,
    ):
        for uid, author, text in zip(ids, authors, rows, strict=True):
            s = text.strip().casefold()
            if s in targets and s not in seen:
                seen[s] = Source(uid.strip(), author.strip(), text.strip())
    if targets != seen.keys():
        raise ValueError("At least one common frame wasn't observed")
    return seen


def extract(x: str, y: str) -> Pair | None:
    """Require identical full positions except for the two spellings."""
    a, b = x.casefold().split(), y.casefold().split()
    if len(a) != len(b):
        return None
    diff = [(min(i, j), max(i, j)) for i, j in zip(a, b, strict=True) if i != j]
    return diff[0] if len(diff) == 1 else None


def observed(split: str) -> Iterator[tuple[str, Pair]]:
    """Keep direct and multiply linked evidence without pooling components."""
    with (
        (TATOEBA / f"{split}.ids").open(encoding="utf-8") as ids,
        (TATOEBA / f"{split}.txt").open(encoding="utf-8") as rows,
    ):
        sources = {i.strip(): row for i, row in zip(ids, rows, strict=True)}
    with (TATOEBA / f"{split}.links").open(encoding="utf-8") as f:
        for line in f:
            i, j, d, m = line.split()
            if int(d) or int(m) >= 2:
                pair = extract(sources[i], sources[j])
                if pair is not None:
                    yield "direct" if int(d) else "indirect", pair


def lookup() -> dict[Pair, tuple[int, Link]]:
    """Index each pair only once across all the disjoint sets."""
    result = {}
    for i, g in enumerate(read()):
        for j, k in EDGES:
            result[(g.words[j], g.words[k])] = i, (j, k)
    return result


def hits() -> dict[str, Counter[tuple[int, Link]]]:
    """Count both linked observations and distinct supported pairs."""
    index = lookup()
    result: dict[str, Counter[tuple[int, Link]]] = {
        "direct": Counter(),
        "indirect": Counter(),
        "either": Counter(),
    }
    for split in ("dev", "test"):
        for mode, words in observed(split):
            if words in index:
                result[mode][index[words]] += 1
                result["either"][index[words]] += 1
    return result


if __name__ == "__main__":
    print(len(original()), "distinct A rows")
    groups = read()
    for mode, counts in hits().items():
        print(
            mode,
            len({n for n, _ in counts}),
            "sets",
            len(counts),
            "pairs",
            counts.total(),
            "rows",
        )
        selected = [
            val for (n, e), val in counts.items() if e in ORDERS[groups[n].winner]
        ]
        print(
            "selected",
            len(selected),
            sum(selected),
            "other",
            len(counts) - len(selected),
            counts.total() - sum(selected),
        )

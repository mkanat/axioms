"""Derive a smaller exchange by aligning the ends of two larger Collections."""

from __future__ import annotations

import random
from collections import defaultdict
from dataclasses import dataclass
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import ROOT
from ai.training.corpus.tatoeba import DEST, words

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

OUT = ROOT / "demonstrated"
LIMIT = 3
type Text = tuple[str, ...]
type Pair = tuple[Text, Text]
type IDs = tuple[int, int]
type Seeds = dict[Pair, list[IDs]]


class Sentence(NamedTuple):
    """Keep attribution and partition labels separate from the Masses."""

    text: Text
    owner: str
    group: int


class Corpus(NamedTuple):
    """Read only direct English links in training."""

    rows: dict[int, Sentence]
    direct: list[IDs]
    indirect: list[IDs]


def load(panel: str) -> Corpus:
    """Restrict all independent indirect labels to evaluation."""
    direct: list[IDs] = []
    indirect: list[IDs] = []
    with (DEST / f"{panel}.links").open(encoding="utf-8") as links:
        for line in links:
            a, b, linked, shared = map(int, line.split())
            if linked:
                direct.append((a, b))
            elif panel != "train" and shared >= 2:
                indirect.append((a, b))
    wanted = {n for pair in direct + indirect for n in pair}
    rows: dict[int, Sentence] = {}
    with (
        (DEST / f"{panel}.txt").open(encoding="utf-8") as texts,
        (DEST / f"{panel}.ids").open(encoding="utf-8") as ids,
        (DEST / f"{panel}.owners").open(encoding="utf-8") as owners,
        (DEST / f"{panel}.groups").open(encoding="utf-8") as groups,
    ):
        for raw, uid, owner, group in zip(texts, ids, owners, groups, strict=True):
            if (index := int(uid)) in wanted:
                rows[index] = Sentence(
                    tuple(raw.casefold().split()), owner.strip(), int(group)
                )
    if wanted != rows.keys() or any(
        rows[a].group != rows[b].group for a, b in direct + indirect
    ):
        raise ValueError("Missing or mismatched linked rows")
    return Corpus(rows, direct, indirect)


def align(a: Text, b: Text) -> tuple[int, Text, Text]:
    """Remove the same Masses at Start, then those still in common at End."""
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    j = 0
    while j < min(len(a), len(b)) - i and a[-j - 1] == b[-j - 1]:
        j += 1
    return i, a[i : len(a) - j], b[i : len(b) - j]


def ordered(a: Text, b: Text) -> Pair:
    """Store a bidirectional observation once."""
    return (a, b) if a <= b else (b, a)


def extract(rows: dict[int, Sentence], links: Iterable[IDs]) -> Seeds:
    """Collect all different intervals with their source IDs."""
    seeds: Seeds = defaultdict(list)
    for i, j in links:
        _, a, b = align(rows[i].text, rows[j].text)
        if a or b:
            seeds[ordered(a, b)].append((i, j))
    return dict(seeds)


def narrow(a: Text, b: Text) -> bool:
    """Ask for nonempty intervals beginning with letters throughout."""
    return (
        min(len(a), len(b)) >= 1
        and max(len(a), len(b)) <= LIMIT
        and all(w[0].isalpha() for w in a + b)
    )


def distinct(a: Text, b: Text) -> bool:
    """Exclude shared words, contractions and common two-letter edges."""
    return (
        narrow(a, b)
        and all(w.isalpha() for w in a + b)
        and not any(x[:2] == y[:2] or x[-2:] == y[-2:] for x in a for y in b)
    )


def changed(row: Sentence, other: Sentence) -> bool:
    """Exclude differences that disappear after normalization of punctuation."""
    return words(" ".join(row.text)) != words(" ".join(other.text))


class Cut(NamedTuple):
    """An end alignment and the resulting smaller exchange."""

    start: bool
    left: int
    right: int
    anchor: Pair
    result: Pair


def cut(parent: Pair, m: int, n: int, *, start: bool) -> Cut:
    """Treat each of two unequal-length anchors as one position."""
    x, y = parent
    if start:
        anchor = ordered(x[:m], y[:n])
        _, u, v = align(x[m:], y[n:])
    else:
        anchor = ordered(x[-m:], y[-n:])
        _, u, v = align(x[:-m], y[:-n])
    return Cut(start, m, n, anchor, ordered(u, v))


def cuts(parent: Pair) -> Iterator[Cut]:
    """Enumerate possible anchor widths without access to any references."""
    x, y = parent
    for m, n in product(
        range(1, min(len(x), LIMIT + 1)), range(1, min(len(y), LIMIT + 1))
    ):
        yield cut(parent, m, n, start=True)
        yield cut(parent, m, n, start=False)


@dataclass(frozen=True)
class Proof:
    """Remember a first derivation for each link and its evidence at that pass."""

    depth: int
    supports: int
    wider: Pair | None = None
    step: Cut | None = None
    reason: str = "seed"


type Table = dict[Pair, Proof]


def crossed(known: Table, seed: int) -> set[Pair]:
    """Reassign right endpoints within each pair of widths, retaining multiplicity."""
    groups: dict[tuple[int, int], list[Pair]] = defaultdict(list)
    for u, v in sorted(known):
        if u and v and max(len(u), len(v)) <= LIMIT:
            groups[(len(u), len(v))].append((u, v))
    generator = random.Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] -- Reproducible shuffle.
    pairs = set()
    for key in sorted(groups):
        group = groups[key]
        ends = [v for _, v in group]
        generator.shuffle(ends)
        pairs.update(ordered(u, v) for (u, _), v in zip(group, ends, strict=True))
    return pairs


def proposals(parent: Pair, known: set[Pair], mode: str) -> Iterator[Cut]:
    """Compare the learned end alignments to cuts that do not require them."""
    for step in cuts(parent):
        if mode == "any" or step.anchor in known:
            if mode == "mirror":
                yield cut(parent, step.left, step.right, start=not step.start)
            else:
                yield step
        elif mode in {"mass", "combined"}:
            x, y = parent
            i, j = step.left, step.right
            if x[i] == y[j] if step.start else x[-1 - i] == y[-1 - j]:
                yield step


def extend(
    table: Table, depth: int, mode: str, seed: int, extra: set[Pair] | None = None
) -> int:
    """Use earlier passes only, with a single vote per distinct wider link."""
    known = crossed(table, seed) if mode == "crossed" else set(table)
    if mode == "mass":
        known.clear()
    if extra:
        known.update(extra)
    observations: dict[Pair, dict[Pair, Cut]] = defaultdict(dict)
    for parent in table:
        if min(map(len, parent)) < 2:
            continue
        for action in proposals(parent, known, mode):
            if action.result[0] and action.result not in table:
                observations[action.result].setdefault(parent, action)
    for child, parents in observations.items():
        first = next(iter(parents))
        step = parents[first]
        reason = mode
        if mode in {"combined", "linked"}:
            if step.anchor not in known:
                reason = "mass"
            elif step.anchor in table and table[step.anchor].depth < depth:
                reason = "linked"
            else:
                reason = "external"
        table[child] = Proof(depth, len(parents), first, step, reason)
    return len(observations)


def derive(
    seeds: Seeds,
    depth: int,
    mode: str = "linked",
    seed: int = 0,
    *,
    extra: set[Pair] | None = None,
) -> Table:
    """Repeat until no more links appear or until the requested pass."""
    table = {
        pair: Proof(0, len(donors)) for pair, donors in sorted(seeds.items()) if pair[0]
    }
    for level in range(1, depth + 1):
        if not extend(table, level, mode, seed, extra):
            break
    return table


def ancestors(pair: Pair, table: Table) -> Iterator[Pair]:
    """List every original end alignment supporting this particular trace."""
    proof = table[pair]
    if not proof.depth:
        yield pair
    else:
        if proof.wider is None or proof.step is None:
            raise ValueError("Missing derivation")
        inputs = [proof.wider]
        if proof.reason == "linked":
            inputs.append(proof.step.anchor)
        elif proof.reason != "mass":
            raise ValueError(
                "Only the learned and exact-Mass steps have complete seed traces"
            )
        for earlier in inputs:
            if table[earlier].depth >= proof.depth:
                raise ValueError("Circular explanation")
            yield from ancestors(earlier, table)

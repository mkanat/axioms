"""Independently reconstruct full candidate rankings for selected fresh questions."""

from __future__ import annotations

import struct
from collections import Counter, defaultdict
from itertools import groupby
from typing import NamedTuple

from ai.training.lexicon.observations.senses.augment.score import RULES, read
from ai.training.lexicon.observations.senses.cases import digest
from ai.training.lexicon.observations.senses.fresh import AUGMENT
from ai.training.lexicon.observations.senses.training import TRAIN

type Pair = tuple[int, int]


class Probe(NamedTuple):
    """A visible prefix and all earlier partner proposals."""

    origin: int
    previous: int
    identifier: int
    groups: list[list[int]]


def probes() -> dict[int, Probe]:
    """Choose an audit sample solely by prefix record identifiers."""
    sample: dict[int, Probe] = {}
    with (AUGMENT / "prompts.tsv").open(encoding="ascii") as f:
        rows = sorted(f, key=lambda line: digest("sample", int(line.split()[2])))
    for line in rows[:16]:
        head, previous, i, n, *others = map(int, line.split())
        sample[i] = Probe(
            head, previous, i, [others[j : j + n] for j in range(0, len(others), n)]
        )
    return sample


class Observation(NamedTuple):
    """Actual supports from a simple list of paired letters."""

    marginal: Counter[int]
    exact: dict[int, Counter[int]]
    rotated: dict[int, set[int]]


def cell(rows: list[Pair], alpha: bytes, anchors: set[int]) -> Observation:
    """Shift the complete following list before excluding any nonalphabetic replies."""
    actual: defaultdict[int, Counter[int]] = defaultdict(Counter)
    rotated: defaultdict[int, set[int]] = defaultdict(set)
    marginal: Counter[int] = Counter()
    for (left, now), (_, later) in zip(rows, rows[1:] + rows[:1], strict=True):
        if alpha[now]:
            marginal[now] += 1
            if left in anchors:
                actual[left][now] += 1
        if alpha[later] and left in anchors:
            rotated[left].add(later)
    return Observation(marginal, actual, rotated)


class Study(NamedTuple):
    """Book supports for one phase, including unrestricted other origins."""

    own: dict[int, Observation]
    donors: dict[int, Observation]
    available: dict[int, Counter[int]]


def studies(questions: list[Probe]) -> list[Study]:
    """Count each spelling at most once per observed frame in the broad comparison."""
    anchors = {q.previous for q in questions}
    active = {q.origin for q in questions}
    for q in questions:
        for group in q.groups:
            active.update(group)
    alpha = (TRAIN / "alpha.bin").read_bytes()
    observed: list[dict[int, Observation]] = [{}, {}, {}]
    broad: list[dict[int, Counter[int]]] = [
        {p: Counter() for p in anchors} for _ in range(3)
    ]
    with (
        (AUGMENT / "profiles.tsv").open(encoding="ascii") as info,
        (AUGMENT / "neighbors.bin").open("rb") as f,
    ):
        for line in info:
            word, n, cut = map(int, line.split())
            body = f.read(n * 8)
            if len(body) != n * 8:
                raise ValueError("Missing row")
            found = [set(), set()]
            for j, pair in enumerate(struct.iter_unpack("=II", body)):
                if pair[0] in anchors and alpha[pair[1]]:
                    found[int(j >= cut)].add(pair)
            for table, subset in zip(broad, [found[0] | found[1], *found], strict=True):
                for left, c in subset:
                    table[left][c] += 1
            if word in active:
                rows = list(struct.iter_unpack("=II", body))
                for record, items in zip(
                    observed, [rows, rows[:cut], rows[cut:]], strict=True
                ):
                    record[word] = cell(items, alpha, anchors)
        if f.read(1):
            raise ValueError("Additional profile data")
    return [
        Study(observed[i], observed[j], broad[j]) for i, j in ((0, 0), (1, 2), (2, 1))
    ]


def verify(q: Probe, src: Study, answers: dict[str, list[list[int]]]) -> int:
    """Rank every eligible spelling independently, including below the fifth."""
    own = src.own[q.origin]
    original, *shams = q.groups
    anchor = q.previous
    rankings: defaultdict[str, dict[int, tuple[int, ...]]] = defaultdict(dict)
    for word, n in own.marginal.items():
        j = own.exact[anchor][word]
        present = {
            w for g in q.groups for w in g if word in src.donors[w].exact[anchor]
        }
        broad = src.available[anchor][word] - int(
            word in src.donors[q.origin].exact[anchor]
        )
        w = sum(p in present for p in original)
        anywhere = sum(word in src.donors[p].marginal for p in original)
        rotated = sum(word in src.donors[p].rotated[anchor] for p in original)
        rankings["direct"][word] = (n,)
        rankings["literal"][word] = (j, n)
        rankings["partner"][word] = (j, w, n)
        rankings["last_partner"][word] = (j, n, w)
        rankings["marginal"][word] = (j, anywhere, n)
        rankings["rotated"][word] = (j, rotated, n)
        rankings["any"][word] = (j, broad, n)
        rankings["product"][word] = (j, n * w, n)
        rankings["product_any"][word] = (j, n * broad, n)
        rankings["hold"][word] = (j, n, broad, anywhere)
        rankings["hold_partner"][word] = (j, n, broad, anywhere, w)
        for i, group in enumerate(shams):
            rankings[f"replace{i}"][word] = (j, sum(p in present for p in group), n)
    for name in RULES:
        ranks = rankings[name]
        order = sorted(ranks, key=ranks.__getitem__, reverse=True)
        expected: list[list[int]] = []
        for _, level in groupby(order, key=ranks.__getitem__):
            expected.append(sorted(level))
            if sum(map(len, expected)) >= 5:
                break
        if expected != answers[name]:
            raise ValueError(("Wrong tie groups", name, q.identifier))
    return len(own.marginal)


def check(phase: int, src: Study, selected: dict[int, Probe]) -> int:
    """Read only the selected answers from the saved predictions."""
    total = 0
    seen: set[int] = set()
    with (AUGMENT / f"answers{phase}.tsv").open(encoding="ascii") as f:
        while True:
            start = f.tell()
            head = f.readline()
            if not head:
                break
            i = int(head.split()[0])
            if i in selected:
                f.seek(start)
                q = selected[i]
                candidates = set(src.own[q.origin].marginal)
                total += verify(q, src, read(f, i, candidates))
                seen.add(i)
            else:
                for _ in range(len(RULES) - 1):
                    f.readline()
    if seen != selected.keys():
        raise ValueError("Incomplete samples")
    return total


if __name__ == "__main__":
    items = probes()
    for p, data in enumerate(studies(list(items.values()))):
        n = check(p, data, items)
        print(
            "phase", p, "prefixes", len(items), "methods", len(RULES), "ranked words", n
        )

"""Make held-out questions whose possible answers match every prompt Mass equally."""

from __future__ import annotations

import argparse
import itertools
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.tatoeba import DEST, digest

if TYPE_CHECKING:
    from collections.abc import Iterator

OUT = DEST.parent / "linked"
type Words = tuple[str, ...]
type Pair = tuple[int, int]
type Mask = tuple[Words, tuple[int, ...]]


class Row(NamedTuple):
    """An English utterance with fields used only for balancing comparisons."""

    words: Words
    owner: str
    group: int


type Table = dict[int, Row]


def shape(words: Words) -> Mask:
    """Retain punctuation, repeat positions and length after folding case."""
    return (
        tuple("" if w[0].isalnum() else w for w in words),
        tuple(words.index(w) for w in words),
    )


def holes(words: Words, other: Words) -> Words:
    """Show every occurrence of a shared Mass, including repeats."""
    return tuple(w if w in other or not w[0].isalnum() else "" for w in words)


def residue(words: Words, other: Words) -> Words:
    """Return only words without a literal match in the other utterance."""
    return tuple(w for w in words if w[0].isalnum() and w not in other)


def distinct(a: Words, b: Words) -> bool:
    """Exclude apostrophes and matching two-letter starts or ends in the residue."""
    return not any(
        "'" in x or "'" in y or x[:2] == y[:2] or x[-2:] == y[-2:]
        for x in residue(a, b)
        for y in residue(b, a)
    )


def permitted(a: Words, b: Words, c: Words, *, separate: bool = True) -> bool:
    """Require every shared position fixed and no extra word in common."""
    return shape(b) == shape(c) and all(
        x == y
        if x in a or not x[0].isalnum()
        else y not in a and (not separate or y not in b)
        for x, y in zip(b, c, strict=True)
    )


def labels(part: str) -> dict[str, list[Pair]]:
    """Partition English links by the independent kind of observation."""
    pairs: dict[str, list[Pair]] = {"direct": [], "indirect": []}
    with (DEST / f"{part}.links").open(encoding="utf-8") as source:
        for record in source:
            a, b, direct, languages = map(int, record.split())
            if direct:
                pairs["direct"].append((a, b))
            elif languages >= 2:
                pairs["indirect"].append((a, b))
    return pairs


def utterances(part: str) -> Table:
    """Load one component-disjoint panel of English utterances."""

    def field(ext: str) -> list[str]:
        return (DEST / f"{part}.{ext}").read_text(encoding="utf-8").splitlines()

    return {
        int(uid): Row(tuple(txt.casefold().split()), owner, int(group))
        for uid, txt, owner, group in zip(
            field("ids"), field("txt"), field("owners"), field("groups"), strict=True
        )
    }


class Trial(NamedTuple):
    """The first answer, or the diagonal for a crossed comparison, is linked."""

    panel: str
    prompts: tuple[int, ...]
    answers: tuple[int, ...]

    def record(self) -> str:
        """Keep only IDs for later scoring."""
        return "\t".join(
            (
                self.panel,
                " ".join(map(str, self.prompts)),
                " ".join(map(str, self.answers)),
            )
        )

    def groups(self, table: Table) -> set[int]:
        """Identify all components participating in this question."""
        return {table[i].group for i in self.prompts + self.answers}

    def check(self, table: Table) -> None:
        """Recompute the matching constraints from both directions."""
        if len(self.groups(table)) != len(self.answers):
            raise ValueError("Repeated answer component")
        for i, a in enumerate(self.prompts):
            if table[a].group != table[self.answers[i]].group:
                raise ValueError("Separated true pair")
            if len({holes(table[a].words, table[b].words) for b in self.answers}) > 1:
                raise ValueError("Changed an anchor on the prompt")
            if len({holes(table[b].words, table[a].words) for b in self.answers}) > 1:
                raise ValueError("Changed an anchor on an answer")
        if self.panel != "crossed":
            b = self.answers[0]
            for c in self.answers[1:]:
                if table[c].owner != table[b].owner or not permitted(
                    table[self.prompts[0]].words,
                    table[b].words,
                    table[c].words,
                    separate=len(self.answers) == 2,
                ):
                    raise ValueError("Unmatched alternative")


@dataclass
class Bank:
    """Find held-out utterances with the same author, length and Mass constraints."""

    rows: Table
    shapes: dict[tuple[str, Mask], set[int]]
    positions: dict[tuple[int, str], set[int]]
    frequencies: Counter[str]

    @classmethod
    def index(cls, rows: Table, frequencies: Counter[str]) -> Bank:
        """Keep two ways of reaching the same candidate set."""
        masks: dict[tuple[str, Mask], set[int]] = defaultdict(set)
        positions: dict[tuple[int, str], set[int]] = defaultdict(set)
        for uid, (words, owner, _) in rows.items():
            masks[(owner, shape(words))].add(uid)
            for i, word in enumerate(words):
                positions[(i, word)].add(uid)
        return cls(rows, masks, positions, frequencies)

    def alternatives(self, a: int, b: int, *, separate: bool) -> Iterator[int]:
        """Require the same contributor for both answers and unrelated components."""
        if self.rows[b].owner == r"\N":
            return
        prompt, target = self.rows[a].words, self.rows[b].words
        pool = self.shapes[(self.rows[b].owner, shape(target))]
        smallest = pool
        for i, w in enumerate(target):
            if w in prompt and len(self.positions[(i, w)]) < len(smallest):
                smallest = self.positions[(i, w)]
        for uid in sorted(smallest):
            row = self.rows[uid]
            if (
                uid in pool
                and row.group != self.rows[a].group
                and permitted(prompt, target, row.words, separate=separate)
            ):
                yield uid

    def matching(self, a: int, b: int, c: int, panel: str) -> bool:
        """Check mirrored eligibility conditions without access to predicted scores."""
        if panel == "clean-frequency":
            return all(
                self.frequencies[w].bit_length() == self.frequencies[v].bit_length()
                for w, v in zip(self.rows[b].words, self.rows[c].words, strict=True)
            )
        if panel == "clean-ids":
            return abs(a - b).bit_length() == abs(a - c).bit_length()
        return True

    def sample(
        self, kind: str, edges: list[Pair], seed: int, *, size: int = 2
    ) -> Iterator[Trial]:
        """Draw at most one question per component and never reuse a distractor."""
        rng = random.Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
        by_group: dict[int, list[Pair]] = defaultdict(list)
        clean = kind.startswith("clean")
        restricted = {i for edge in edges for i in edge} if "linked" in kind else None
        for a, b in edges:
            x, y = self.rows[a].words, self.rows[b].words
            if not residue(x, y) or not residue(y, x) or (clean and not distinct(x, y)):
                continue
            by_group[self.rows[a].group].extend(((a, b), (b, a)))
        order = list(by_group)
        rng.shuffle(order)
        used: set[int] = set()
        for group in order:
            if group in used:
                continue
            rng.shuffle(by_group[group])
            for a, b in by_group[group]:
                options = [
                    c
                    for c in self.alternatives(a, b, separate=size == 2)
                    if self.rows[c].group not in used
                    and (restricted is None or c in restricted)
                    and (not clean or distinct(self.rows[a].words, self.rows[c].words))
                    and self.matching(a, b, c, kind)
                ]
                if len(options) < size - 1:
                    continue
                rng.shuffle(options)
                other: dict[int, int] = {}
                for c in options:
                    other.setdefault(self.rows[c].group, c)
                    if len(other) == size - 1:
                        trial = Trial(kind, (a,), (b, *other.values()))
                        used.update(trial.groups(self.rows))
                        yield trial
                        break
                else:
                    continue
                break


def crossed(rows: Table, edges: list[Pair], seed: int) -> Iterator[Trial]:
    """Reassign two authentic links while fixing all literal Mass alignments."""
    buckets: dict[tuple[tuple[Words, Mask], ...], list[Pair]] = defaultdict(list)
    for a, b in edges:
        x, y = rows[a].words, rows[b].words
        if not residue(x, y) or not residue(y, x):
            continue
        first, second = (holes(x, y), shape(x)), (holes(y, x), shape(y))
        if first > second:
            buckets[(second, first)].append((b, a))
        else:
            buckets[(first, second)].append((a, b))
    candidates: list[Trial] = []
    for items in buckets.values():
        for (a, b), (c, d) in itertools.combinations(items, 2):
            if rows[a].group == rows[c].group:
                continue
            if not permitted(rows[a].words, rows[b].words, rows[d].words):
                continue
            if not permitted(rows[c].words, rows[d].words, rows[b].words):
                continue
            if not permitted(rows[b].words, rows[a].words, rows[c].words):
                continue
            candidates.append(Trial("crossed", (a, c), (b, d)))
    random.Random(seed).shuffle(candidates)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    used: set[int] = set()
    for trial in candidates:
        groups = trial.groups(rows)
        if groups.isdisjoint(used):
            used.update(groups)
            yield trial


def questions(bank: Bank, pairs: dict[str, list[Pair]], seed: int) -> Iterator[Trial]:
    """Make the primary, disjoint within-panel comparisons and sensitivity checks."""
    all_edges = pairs["direct"] + pairs["indirect"]
    yield from crossed(bank.rows, all_edges, seed)
    for name, edges in pairs.items():
        for prefix in ("", "clean-", "linked-"):
            yield from bank.sample(prefix + name, edges, seed)
    for panel in ("clean-linked", "clean-frequency", "clean-ids"):
        yield from bank.sample(panel, all_edges, seed)
    yield from bank.sample("ten", all_edges, seed, size=10)
    yield from bank.sample("clean-ten", all_edges, seed, size=10)


def read(part: str, seed: int) -> list[Trial]:
    """Read only the numbered questions, with no training data."""
    path = OUT / f"{part}-{seed}.tsv"
    trials: list[Trial] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        name, left, right = line.split("\t")
        trials.append(
            Trial(name, tuple(map(int, left.split())), tuple(map(int, right.split())))
        )
    return trials


def build(part: str, seeds: list[int]) -> None:
    """Write question IDs and check the disjointness of each panel."""
    OUT.mkdir(exist_ok=True)
    frequencies: Counter[str] = Counter()
    with (DEST / "train.txt").open(encoding="utf-8") as stream:
        for line in stream:
            frequencies.update(line.casefold().split())
    bank = Bank.index(utterances(part), frequencies)
    pairs = labels(part)
    for seed in seeds:
        counts: Counter[str] = Counter()
        seen: dict[str, set[int]] = defaultdict(set)
        path = OUT / f"{part}-{seed}.tsv"
        with path.open("w", encoding="utf-8") as stream:
            for trial in questions(bank, pairs, seed):
                trial.check(bank.rows)
                ids = trial.groups(bank.rows)
                if not seen[trial.panel].isdisjoint(ids):
                    raise ValueError("Repeated a component in the same panel")
                seen[trial.panel].update(ids)
                counts[trial.panel] += 1
                stream.write(trial.record() + "\n")
        print(path, dict(counts), digest(path), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["dev", "test"])
    parser.add_argument("seeds", type=int, nargs="*", default=[0])
    args = parser.parse_args()
    build(args.part, args.seeds)

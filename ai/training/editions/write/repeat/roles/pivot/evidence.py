"""Recount the two stages of the pivot decision and check how often a shortcut suffices."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.repeat.cases import TRANSFER
from ai.training.editions.write.repeat.roles.matrix import observations
from ai.training.editions.write.repeat.roles.pivot.inputs import DATA, all_blocks
from ai.training.editions.write.repeat.roles.pivot.run import (
    ARMS,
    answered,
)
from ai.training.editions.write.repeat.roles.run import command, compile_tools
from ai.training.editions.write.run import WIDE

if TYPE_CHECKING:
    from ai.training.editions.write.run import Seq

type Frequencies = dict[str, Counter[int]]
type Support = dict[tuple[str, int], Counter[int]]


def top(counts: Counter[int]) -> int:
    """Count the two classes in a fresh traversal of the training intervals."""
    if counts[1] >= 2 and counts[1] > counts[0]:
        return 1
    if counts[0] >= 2 and counts[0] > counts[1]:
        return 0
    return -1


class Proof(NamedTuple):
    """A separate reading of the alignment file."""

    labels: dict[str, int]
    immediate: Frequencies
    pooled: Support
    rarer: int

    @classmethod
    def read(cls) -> Proof:
        """Rebuild the observations using full integer counts."""
        forms = {
            w: int(value)
            for w, value, _ in (
                line.split()
                for line in (DATA / "forms").read_text(encoding="utf-8").splitlines()
            )
        }
        _, exe = compile_tools(DATA)
        data = TRANSFER.folder / "train"
        lines = command([exe, data, "align"]).splitlines()
        counts: Frequencies = defaultdict(Counter)
        eligible = []
        for row, line in zip(
            data.read_text(encoding="utf-8").splitlines(), lines, strict=True
        ):
            x, y = (s.split() for s in row.split("\t"))
            for (i, j), (u, v) in pairwise(observations(line)):
                if (
                    0 < i < len(x)
                    and x[i] == "you"
                    and j < len(y)
                    and y[j] in forms
                    and max(u - i, v - j) <= WIDE
                ):
                    z = forms[y[j]]
                    counts[x[i - 1]][z] += 1
                    eligible.append((x[max(0, i - WIDE) : i], z))
        return cls.build(forms, counts, eligible)

    @classmethod
    def build(
        cls,
        forms: dict[str, int],
        counts: Frequencies,
        eligible: list[tuple[list[str], int]],
    ) -> Proof:
        """Assemble the two different sets of evidence for the same initial forms."""
        c = Counter(top(counts[w]) for w in counts if w.isalpha())
        smaller = int(c[1] < c[0])
        print(
            "immediate groups by alphabetic source type",
            c[0],
            c[1],
            "unresolved",
            c[-1],
        )
        pooled: Support = defaultdict(Counter)
        for words, t in eligible:
            for k in range(len(words) - 2):
                p, e = words[k : k + 2]
                if (
                    p.isalpha()
                    and e.isalpha()
                    and (g := top(counts.get(p, Counter()))) >= 0
                ):
                    pooled[(e, g)][t] += 1
        return cls(forms, counts, pooled, smaller)

    def inspect(self, x: Seq) -> tuple[str, int, int]:
        """Return the selected evidence, group and the shortcut based on any appearance."""
        j = x.index("you", 1)
        best = 1
        result = -1
        entry = "?"
        present = False
        for k in range(1, j - 2):
            p, e = x[k : k + 2]
            g = top(self.immediate.get(p, Counter()))
            support = min(self.pooled.get((e, h), Counter()).total() for h in (0, 1))
            if support < 2 or g < 0 or not (p.isalpha() and e.isalpha()):
                continue
            present = present or g == self.rarer
            if support >= best:
                entry = f"{p} {e} {j - k} {g} {support}"
                result = top(self.pooled[(e, g)])
                best = support
        return entry, result, 1 - self.rarer if present else self.rarer

    def display(self) -> None:
        """Keep the actual lexical variation inspectable."""
        rows = list(all_blocks())
        origins = {w for b in rows for w in (b.one, b.two, b.check)}
        origins.add("in")
        print("P immediate_group_0 immediate_group_1")
        for p in sorted(origins):
            m = self.immediate[p]
            print(p, m[0], m[1])
        print("E sequence_00 sequence_01 sequence_10 sequence_11")
        for e in sorted({b.x[b.pivot() + 1] for b in rows}):
            print(e, *(self.pooled[(e, g)][t] for g in (0, 1) for t in (0, 1)))
        terms = Counter((b.one, b.two) for b in rows)
        detailed = Counter((b.one, b.two, b.x[b.pivot() + 1]) for b in rows)
        print("P and Q pairs", len(terms), "also specifying E", len(detailed))
        for (p, q), n in sorted(terms.items()):
            print(p, q, n)


def check(proof: Proof) -> None:
    """Compare each actual pronoun choice to an independently inferred group."""
    records = list(answered("change"))
    index = ARMS.index("scan")
    total = correct = available = 0
    chosen: Counter[tuple[str, str]] = Counter()
    examples = []
    for b in all_blocks():
        for p in b.prompts():
            for n in range(4):
                t, v, c = records[total]
                total += 1
                if t.q.x != p.source:
                    raise ValueError("Wrong request")
                if v.current < 0 or v.earlier < 0:
                    continue
                available += 1
                trace, result, shortcut = proof.inspect(t.q.x)
                actual = proof.labels[v.answer[index][v.current]]
                expected = result if result >= 0 else proof.labels[t.y[0]]
                if actual != expected or trace != c:
                    raise ValueError("Different choice or evidence")
                correct += shortcut == proof.labels[t.y[t.q.j]]
                if n == 1 and p.key[-1] in "ab":
                    chosen[(p.key[-2], trace.split()[1] if trace != "?" else "?")] += 1
                if b.key in {"glass01", "dawn05"} and n % 2 and p.key[-1] in "ab":
                    if n == 1:
                        examples.extend(
                            (
                                f"{p.key} source {' '.join(t.q.x)}",
                                f"chosen P E distance group coverage {trace}",
                            )
                        )
                    examples.append(
                        f"after {t.q.prefix[0]} "
                        + " ".join(v.answer[index][v.current :])
                    )
    print("all requests", total, "reached and verified", available)
    print("rarer immediate group anywhere, shortcut right", correct)
    for k, n in sorted(chosen.items()):
        print("chosen E", *k, n)
    print()
    print(*examples, sep="\n")


if __name__ == "__main__":
    evidence = Proof.read()
    evidence.display()
    check(evidence)

"""Verify each two-source construction and try all single pages from End."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.write.combine.ledger import cases
from ai.training.descriptions.write.encode import root
from ai.training.descriptions.write.moves import by_page
from ai.training.descriptions.write.score import verify
from ai.training.descriptions.write.verify.load import Pairs
from ai.training.descriptions.write.verify.positions import (
    Boundaries,
    Move,
    choose,
    contained,
    transplant,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.write.combine.ledger import TrialRow
    from ai.training.descriptions.write.score import Words
    from ai.training.descriptions.write.verify.positions import Words as Ids


def ends(start: int, width: int) -> int:
    """Mark every occupied source position by a separate bit."""
    return ((1 << width) - 1) << start


def admits(prompt: Ids, old: Ids, options: list[Move], desired: Ids) -> bool:
    """Search backward, keeping distinct consumed positions in the two long rows."""
    sites: dict[int, list[Move]] = defaultdict(list)
    for m in options:
        sites[m.d + m.v].append(m)
    possible = {(len(old), len(desired), 0, 0)}
    while possible:
        i, j, taken, used = possible.pop()
        while i and j and old[i - 1] == desired[j - 1]:
            i -= 1
            j -= 1
        if i == j == 0:
            return True
        if not i or not j:
            continue
        for s in sites[i]:
            if s.w > j or prompt[s.x : s.x + s.w] != desired[j - s.w : j]:
                continue
            x = ends(s.x, s.w)
            y = ends(s.y, s.v)
            if not (x & taken or y & used):
                possible.add((s.d, j - s.w, x | taken, y | used))
    return False


class Donor(NamedTuple):
    """Original description, all possible moves and actual two-flank exchanges."""

    old: Ids
    options: list[Move]
    chosen: list[Move]
    altered: Ids

    @classmethod
    def read(cls, questions: Boundaries, table: Pairs, page: int) -> Donor:
        """Enumerate changes by the independent boundary table."""
        original = table.names.row(page)
        options = sorted(
            questions.intervals(table.prose.row(page), original), key=Move.rank
        )
        chosen = choose(options, "less")
        return cls(original, options, chosen, transplant(questions.a, original, chosen))


class Evidence:
    """Use observed training IDs. Unknown spellings get distinct new numbers."""

    def __init__(self, index: Path) -> None:
        """Read the two physical rows and their spellings, without sorted sites."""
        self.table = Pairs(index)
        with (index / "words").open(encoding="utf-8") as f:
            self.codes = {word.rstrip("\n"): i for i, word in enumerate(f)}

    def ids(self, words: Words) -> Ids:
        """Map the supplied and written words to the shared inventory."""
        return tuple(self.codes.setdefault(w, len(self.codes)) for w in words)


class Proof:
    """Verify a single article without using its true description."""

    def __init__(self, data: Evidence, row: TrialRow, sources: tuple[int, ...]) -> None:
        """Choose all witnesses from the independently checked alignment ledger."""
        self.table = data.table
        self.row = row
        self.sources = sources
        self.text = {
            name: data.ids(answer.words) for name, answer in row.replies.items()
        }
        self.prompt = data.ids(row.prompt)
        self.questions = Boundaries(self.prompt)
        self.donors: dict[int, Donor] = {}

    def page(self, page: int) -> Donor:
        """Prepare potential placements only for needed pages."""
        if page not in self.donors:
            if page not in self.sources:
                raise ValueError("Unretained source")
            self.donors[page] = Donor.read(self.questions, self.table, page)
        return self.donors[page]

    def repair(self) -> None:
        """Ensure the offered replacement follows a physical transferred occurrence."""
        m = self.row.repair
        source = self.page(m.donor)
        old = self.page(self.row.counts.elected)
        proposal = old.altered
        x = self.prompt[m.x : m.x + m.w]
        previous = proposal[m.d : m.d + m.v]
        if contained(self.prompt, previous) or not contained(
            self.table.prose.row(self.row.counts.elected), previous
        ):
            raise ValueError("A correction needs an absent repeated reference")
        if (
            proposal != self.text["selected"]
            or source.altered != self.text["repair_supplier"]
        ):
            raise ValueError("Different repair source")
        delta = 0
        offered = set()
        for step in source.chosen:
            if (step.x, step.w) == (m.x, m.w):
                offered.add(step.d + delta)
            delta += step.w - step.v
        delta = 0
        for step in old.chosen:
            if ends(m.d, m.v) & ends(step.d + delta, step.w) or ends(m.x, m.w) & ends(
                step.x, step.w
            ):
                raise ValueError("Reusing a transferred interval")
            delta += step.w - step.v
        options = Boundaries(source.altered).intervals(proposal, proposal)
        if not any(
            (s.x in offered and s.d == s.y and (s.w, s.d, s.v) == (m.w, m.d, m.v))
            for s in options
        ):
            raise ValueError("No two-flank slot for repair")
        if self.text["repair"] != proposal[: m.d] + x + proposal[m.d + m.v :]:
            raise ValueError("Different placement in repair")

    def combine(self, name: str) -> None:
        """Reassemble the factorial comparisons from the two original short rows."""
        p = self.row.pairs[name]
        left = self.page(p.left)
        right = self.page(p.right)
        x = left.chosen[0]
        z = right.chosen[-1]
        if p.left == p.right or p.x != x.x:
            raise ValueError("Coincident donors or mismatched place")
        if (x.x, x.w, x.d, x.v, z.x, z.w, z.d, z.v) != (
            p.x,
            p.w,
            p.d,
            p.v,
            p.z,
            p.u,
            p.h,
            p.k,
        ):
            raise ValueError("Different placements")
        first = self.prompt[x.x : x.x + x.w]
        last = self.prompt[z.x : z.x + z.w]
        if (
            ends(x.x, x.w) & ends(z.x, z.w)
            or any(contained(w, last) for w in (left.old, left.altered))
            or any(contained(w, first) for w in (right.old, right.altered))
        ):
            raise ValueError("Overlapping offers")
        anchors = {
            words[start : start + p.width]
            for words, start in (
                (left.old, p.old_a),
                (right.old, p.old_b),
                (left.altered, p.a),
                (right.altered, p.b),
            )
        }
        if len(anchors) != 1 or len(next(iter(anchors))) != p.width or not p.width:
            raise ValueError("Changed or missing shared origin")
        middle = (
            left.old[x.d + x.v : p.old_a + p.width] + right.old[p.old_b + p.width : z.d]
        )
        before = left.old[: x.d]
        after = right.old[z.d + z.v :]
        old_a = left.old[x.d : x.d + x.v]
        old_b = right.old[z.d : z.d + z.v]
        if self.text[name] != before + first + middle + last + after:
            raise ValueError("Both offers do not reconstruct the answer")
        if name == "joined":
            return
        for label, value in {
            "left": left.altered,
            "right": right.altered,
            "neither": before + old_a + middle + old_b + after,
            "first": before + first + middle + old_b + after,
            "last": before + old_a + middle + last + after,
            "swapped": before + last + middle + first + after,
        }.items():
            if self.text[name + "_" + label] != value:
                raise ValueError(("Different control", label))

    def check(self) -> bool:
        """Reject a claimed exclusive construction if any retained row can supply it."""
        if self.row.active("repair"):
            self.repair()
        for name in self.row.pairs:
            if self.row.active(name):
                self.combine(name)
        formed = self.text["formed"]
        exclusive = self.text["exclusive"]
        if not formed:
            return False
        obtainable = False
        for source in self.sources:
            page = self.page(source)
            standard = transplant(self.prompt, page.old, choose(page.options))
            if formed in {page.old, standard, page.altered}:
                raise ValueError("Conventional proposal overlooked")
            if exclusive and admits(self.prompt, page.old, page.options, exclusive):
                raise ValueError(("Single source suffices", self.row.page, source))
            if formed != exclusive and not obtainable:
                obtainable = admits(self.prompt, page.old, page.options, formed)
        if obtainable != (formed != exclusive):
            raise ValueError(("Unexplained exclusion", self.row.page))
        return obtainable


def sources(
    groups: Iterator[tuple[int, Iterator[str]]], row: TrialRow
) -> tuple[int, ...]:
    """Read the same retained article ordinals in the original order."""
    if not row.counts.retained:
        return ()
    page, lines = next(groups)
    result = tuple(int(line.split("\t", 2)[1]) for line in lines)
    if (
        row.page != page
        or len(result) != row.counts.retained
        or len(set(result)) != len(result)
    ):
        raise ValueError("Different witnesses")
    return result


def check(base: Path, split: str, *, pilot: bool = False) -> Counter[str]:
    """Reconstruct support without consulting the reference file."""
    verify(base / f"{split}.blank.sha256")
    evidence = Evidence(base / "index")
    summary = Counter()
    with (base / f"{split}.evidence.tsv").open(encoding="utf-8") as f:
        groups = by_page(f)
        for row in cases(base, split, pilot=pilot):
            ids = sources(groups, row)
            summary["requests"] += 1
            if row.counts.pairs or row.counts.repairs:
                obtained = Proof(evidence, row, ids).check()
                summary["repair"] += row.active("repair")
                summary["joined"] += row.active("joined")
                summary["formed"] += row.active("formed")
                summary["exclusive"] += row.active("exclusive")
                summary["formed_reachable"] += obtained
                summary["pages_checked"] += len(ids) * row.active("formed")
        if next(groups, None):
            raise ValueError("Excess witnesses")
    with (base / "combine" / f"{split}.proof.tsv").open(
        "w", encoding="utf-8", newline=""
    ) as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(summary)
        writer.writerow(summary.values())
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use dev for the rehearsal")
    print(check(root(pilot=args.pilot), args.split, pilot=args.pilot))

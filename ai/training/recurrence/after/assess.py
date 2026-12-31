"""Check the prefix through the returned phrase, then score the new continuation."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.recurrence.after.prepare import OUT, read
from ai.training.recurrence.after.write import KINDS
from ai.training.recurrence.ledger import SOURCE, clean, load, numbers, records
from ai.training.recurrence.measure import Score

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.after.prepare import Opening
    from ai.training.recurrence.ledger import Record, Seq
    from ai.training.recurrence.openings import Vocab

ARMS = ("first", "voters", "span", "same", "mask", "renew")
HORIZON = 6


class Item(NamedTuple):
    """An unaltered request, a precommitted first interval and the subsequent answers."""

    p: Opening
    line: Seq
    clear: bool
    outputs: dict[str, Seq]

    @property
    def right(self) -> bool:
        """Check all positions through X, including the words written on the way."""
        return self.line[: len(self.p.visible)] == self.p.visible

    @property
    def actual(self) -> Seq:
        """The next six positions after X, ending on End when applicable."""
        q = len(self.p.visible)
        return self.line[q : q + HORIZON]

    @property
    def remaining(self) -> int:
        """Count only real tokens."""
        return len(self.line) - 1 - len(self.p.visible)

    @property
    def agreed(self) -> int:
        """Count post-return positions within the original vote, absent for observations."""
        if not self.p.count:
            return 0
        return max(0, HORIZON - self.p.step - self.p.width)


def proposals(premise: Opening, d: Record, s: Record) -> dict[str, Seq]:
    """Allow silence separately in every arm, with an explicit common fallback."""
    p = {
        arm + suffix: numbers(d[arm + suffix])
        for arm in ARMS
        for suffix in ("", "_col")
    }
    if premise.count != int(d["voters_n"]):
        raise ValueError("Incorrect number of votes")
    if not premise.count:
        for arm in ("first", "first_col", "voters", "voters_col"):
            if p.pop(arm):
                raise ValueError("Original vote supplied to the observed writer")
    p["whole"] = numbers(s["whole"])
    p["column"] = numbers(s["column"])
    p["refresh"] = numbers(s["refresh"])
    default = p.get("voters") or p["whole"]
    p["prior"] = default
    p["again"] = p["renew"] or default
    p["length"] = p["mask"] or default
    p["keep"] = p["same"] or default
    p["next"] = p["same_col"] or p.get("voters_col") or p["column"]
    p["direct"] = p["whole"] if int(s["width"]) > premise.width else p["again"]
    return p


def answers(
    split: str, v: Vocab, suffix: Iterator[Record], group: int
) -> Iterator[Item]:
    """Join each opening exactly once to the unseen row. Check all visible positions."""
    current = -1
    full: Seq = ()
    kept = clean(split)
    kind = KINDS[group]
    following = records(OUT / f"{split}.{kind}.next")
    with (SOURCE / f"{split}.txt").open(encoding="utf-8") as source:
        for i, (p, m) in enumerate(zip(read(split, kind), following, strict=True)):
            s = next(suffix)
            if (int(m["row"]), int(m["cut"])) != (p.row, p.cut):
                raise ValueError("Misaligned site")
            if (int(s["row"]), int(s["cut"])) != (i * 2 + group, len(p.visible)):
                raise ValueError("Misaligned suffix")
            if (kind == "observed") != (p.count == 0):
                raise ValueError("Misidentified request")
            while current < p.row:
                current += 1
                full = (*v.encode(next(source)), 0)
            boundary = len(p.visible) if not p.count else p.cut
            if full[:boundary] != p.visible[:boundary]:
                raise ValueError("Bad visible text")
            yield Item(p, full, p.row in kept, proposals(p, m, s))


@dataclass
class Panel:
    """Rows with enough room to supply a new answer. Upstream errors count as misses."""

    scores: dict[str, Score] = field(default_factory=lambda: defaultdict(Score))
    issued: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    details: dict[str, Score] = field(default_factory=lambda: defaultdict(Score))
    beyond: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    farther: int = 0
    present: int = 0
    two: int = 0
    three: int = 0
    long: int = 0
    right: int = 0
    right_long: int = 0
    rows: set[int] = field(default_factory=set)

    def add(self, t: Item) -> None:
        """Measure the full path and the counts conditional on reaching X correctly."""
        end = t.remaining
        ok = t.right
        self.present += 1
        self.right += ok
        self.rows.add(t.p.row)
        self.two += end >= 2
        self.three += end >= 3
        self.long += end >= 6
        self.right_long += ok and end >= 6
        new = t.agreed + 1
        self.farther += end >= new
        for arm, p in t.outputs.items():
            self.issued[arm] += bool(p)
            a = self.scores[arm]
            if ok:
                a.add(t.p.row, end, t.actual, p, t.outputs["prior"])
                self.beyond[arm] += end >= new and p[:new] == t.actual[:new]
        if ok:
            for key, before, after in (
                ("realign", "keep", "again"),
                ("identity", "length", "again"),
                ("immediate", "mask", "renew"),
                ("return", "span", "same"),
                ("return_col", "span_col", "same_col"),
                ("next_literal", "column", "next"),
            ):
                self.details[key].add(
                    t.p.row, end, t.actual, t.outputs[after], t.outputs[before]
                )

    def show(self, name: str) -> None:
        """Show each horizon and the paired six-token differences."""
        print(
            name,
            len(self.rows),
            self.present,
            self.two,
            self.three,
            self.long,
            self.right,
            self.right_long,
            self.farther,
        )
        for arm, a in self.scores.items():
            print(arm, self.issued[arm], *a.counts(), self.beyond[arm])
        for key, a in self.details.items():
            print("paired", key, *a.counts()[5:])


def panels(t: Item) -> Iterator[str]:
    """Use the same targets for comparisons that share support."""
    yield "all"
    if t.clear:
        yield "clear"
    if t.p.width > 1:
        yield "multi"
    if t.p.width + t.p.step > 6:
        yield "crossing"
    if t.p.count:
        yield "overlap" if t.agreed else "outside"
    if t.right:
        yield "reached"
    if t.outputs["renew"]:
        yield "renewable"
        if t.outputs["whole"]:
            yield "both"
        if t.p.step:
            yield "moved"
    if t.p.step == 0:
        yield "immediate"


def known(index: Index, x: Seq) -> bool:
    """Test for an observed sequence, rejecting new IDs before the lookup."""
    return max(x) < len(index.words) and index.contains(x)


def exposure(t: Item, index: Index) -> Iterator[str]:
    """Diagnose transfer to new combinations using the training introductions."""
    if not t.right or t.remaining < 1:
        return
    x = t.p.visible[: t.p.width]
    if not known(index, x):
        yield "new_x"
    if not known(index, x + t.actual[:1]):
        yield "new_pair"
        if t.actual[0] < len(index.words) and index.words[t.actual[0]].isalpha():
            yield "new_word"
    if t.remaining >= HORIZON and not known(index, x + t.actual):
        yield "new_join"


def run(split: str) -> None:
    """Score the two separate prefix sources."""
    v = load(split)
    index = Index(SOURCE / "index")
    if index.words != v.words[: v.first_new]:
        raise ValueError("Different vocabularies")
    suffix = records(OUT / f"{split}.suffix.tsv")
    print("panel pages all two three six right right6 available_beyond")
    print(
        "writer issued one two three six full changed6_reached wins losses plus minus beyond"
    )
    print("paired contrast changed6_reached wins losses plus minus")
    for group, k in enumerate(KINDS):
        result: dict[str, Panel] = defaultdict(Panel)
        sites: set[tuple[int, int, int]] = set()
        pages: set[int] = set()
        for t in answers(split, v, suffix, group):
            for key in (*panels(t), *exposure(t, index)):
                result[key].add(t)
            site = (t.p.row, t.p.start, t.p.width)
            if site not in sites:
                result["first_site"].add(t)
                sites.add(site)
            if t.p.row not in pages:
                result["first_page"].add(t)
                pages.add(t.p.row)
        for key, panel in result.items():
            panel.show(k + "-" + key)
    if next(suffix, None) is not None:
        raise ValueError("Unused suffix answers")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)

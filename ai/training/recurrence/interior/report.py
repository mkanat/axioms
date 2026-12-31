"""Score sealed interior votes, including unchanged responses and early endings."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple, override

from ai.training.prose.literal.audit import binary
from ai.training.prose.literal.prior import EARLIER
from ai.training.recurrence.after.assess import answers
from ai.training.recurrence.after.prepare import OUT as AFTER
from ai.training.recurrence.after.write import KINDS
from ai.training.recurrence.interior.request import WORK, useful
from ai.training.recurrence.ledger import load, numbers, records, trials
from ai.training.recurrence.measure import Score
from ai.training.recurrence.novel import exposures
from ai.training.recurrence.structure.collect import WORK as STRUCTURE
from ai.training.recurrence.structure.collect import Sites

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Record, Seq, Trial

ARMS = (
    "edge",
    "length",
    "mass",
    "left",
    "right",
    "either",
    "slide",
    "reflect",
    "both",
    "reverse",
    "tie",
    "matched",
    "matched_both",
    "matched_reverse",
    "deep_mass",
    "deep_both",
    "deep_reverse",
    "tie_length",
    "tie_mass",
    "tie_either",
    "tie_slide",
    "tie_reverse",
    "tie_deep_mass",
    "tie_deep",
    "tie_deep_reverse",
    "last",
    "same_count",
    "column",
    "column_mass",
    "column_both",
    "column_reverse",
)
POST = ("again", "raw_mass", "raw_both", "raw_reverse", "raw_tie")
DIAGNOSTIC = (
    "edge",
    "mass",
    "both",
    "reverse",
    "deep_both",
    "tie",
    "tie_mass",
    "tie_reverse",
    "tie_deep",
    "column",
    "column_both",
    "column_reverse",
)
COMPARISONS = (
    ("tie", "tie_mass"),
    ("tie", "tie_reverse"),
    ("tie", "tie_slide"),
    ("tie", "tie_either"),
    ("tie", "tie_length"),
    ("tie", "same_count"),
    ("tie", "last"),
    ("tie", "column"),
    ("tie_deep", "tie_deep_mass"),
    ("tie_deep", "tie_deep_reverse"),
    ("column_both", "column"),
    ("column_both", "column_mass"),
    ("column_both", "column_reverse"),
    ("both", "mass"),
    ("both", "reverse"),
    ("both", "slide"),
    ("both", "either"),
    ("matched_both", "matched"),
    ("matched_both", "matched_reverse"),
    ("deep_both", "deep_mass"),
    ("deep_both", "deep_reverse"),
)
POST_PAIRS = (
    ("raw_tie", "again"),
    ("edge", "again"),
    ("raw_both", "again"),
    ("raw_both", "raw_mass"),
    ("raw_both", "raw_reverse"),
)


class Outcome(NamedTuple):
    """All forecasts on an opening, inclusive of any common precondition."""

    row: int
    real: int
    target: Seq
    reached: bool
    choices: dict[str, Seq]


@dataclass
class Paired(Score):
    """Preserve first-position gains and losses as well as exact sixes."""

    changed: int = 0
    better: int = 0
    worse: int = 0
    first: Counter[int] = field(default_factory=Counter)

    @override
    def add(self, row: int, n: int, answer: Seq, reply: Seq, comparison: Seq) -> None:
        """Require the same earlier path for every writer."""
        super().add(row, n, answer, reply, comparison)
        if reply[:1] != comparison[:1]:
            self.changed += 1
            gain = reply[:1] == answer[:1]
            loss = comparison[:1] == answer[:1]
            self.better += gain
            self.worse += loss
            if gain or loss:
                self.first[row] += int(gain) - int(loss)

    @override
    def counts(self) -> tuple[int, ...]:
        """Append the earlier-position changes, endpoints and page signs."""
        return (
            *super().counts(),
            self.changed,
            self.better,
            self.worse,
            sum(x > 0 for x in self.first.values()),
            sum(x < 0 for x in self.first.values()),
        )


@dataclass
class Counts:
    """Measure agreement by horizon, paired differences and page signs."""

    total: int = 0
    two: int = 0
    three: int = 0
    six: int = 0
    reached: int = 0
    pages: set[int] = field(default_factory=set)
    scores: dict[str, Paired] = field(default_factory=lambda: defaultdict(Paired))
    paired: dict[str, Paired] = field(default_factory=lambda: defaultdict(Paired))

    def add(self, t: Outcome, *, reduced: bool = False, extra: bool = False) -> None:
        """Compare on the same requests. A failed first stage can never earn credit."""
        self.total += 1
        self.two += t.real >= 2
        self.three += t.real >= 3
        self.six += t.real >= 6
        if t.real >= 6:
            self.pages.add(t.row)
        if not t.reached:
            return
        self.reached += t.real >= 6
        a = t.choices
        for name in DIAGNOSTIC if reduced else a:
            self.scores[name].add(t.row, t.real, t.target, a[name], a["edge"])
        if reduced:
            return
        for trial, base in COMPARISONS + POST_PAIRS if extra else COMPARISONS:
            self.paired[trial + "-" + base].add(
                t.row, t.real, t.target, a[trial], a[base]
            )

    def show(self, name: str) -> None:
        """Print group sizes first. All ordinary results pair against Edge."""
        print(
            "panel",
            name,
            self.total,
            self.two,
            self.three,
            self.six,
            self.reached,
            len(self.pages),
        )
        for k, s in self.scores.items():
            print(k, *s.counts())
        for k, s in self.paired.items():
            print("pair", k, *s.counts()[5:])


def show(name: str, counts: dict[str, Counts]) -> None:
    """Describe all denominators before each family of comparisons."""
    print("task", name)
    print("panel name all two three six reached6 pages6")
    print(
        "writer one two three six full changes6 gains6 losses6 pages+ pages- changes1 gains1 losses1 pages+ pages-"
    )
    print(
        "pair trial-control changes6 gains6 losses6 pages+ pages- changes1 gains1 losses1 pages+ pages-"
    )
    for k, c in counts.items():
        c.show(k)


def through_end(a: Seq) -> Seq:
    """Stop with End, if present."""
    return a[: a.index(0) + 1] if 0 in a else a


def proposal(s: Sites, site: int, x: Seq, *, post: bool) -> tuple[Seq, bool]:
    """Use the selected training site to identify the literal or transferred words."""
    row, cut, width, step = s.raw[4 * site : 4 * site + 4]
    begin = s.starts[row] + cut
    end = s.starts[row + 1]
    if post:
        if step:
            raise ValueError("Expected immediate return")
        begin += width
        return tuple(s.text[begin : min(end, begin + 6)]), False
    words = tuple(s.text[begin : min(end, begin + 6 + width)])
    if step >= 6:
        return words[:6], False
    return (words[:step] + x + words[step + width :])[:6], True


def voted(
    s: Sites, v: Record, x: Seq, *, post: bool = False
) -> tuple[dict[str, Seq], bool]:
    """Expand symbolic answers only after the voting has ended."""
    letters: dict[int, tuple[Seq, bool]] = {}
    output: dict[str, Seq] = {}
    again = False
    for key in ARMS + POST if post else ARMS:
        first = int(v[key].rsplit(" ", 1)[-1])
        if first not in letters:
            letters[first] = proposal(s, first, x, post=post)
        out, moved = letters[first]
        output[key] = out
        if key == "tie":
            again = moved
    return output, again


def check(v: Record, i: int, row: int, cut: int) -> None:
    """Enforce the identity, order and extent of each request."""
    if tuple(int(v[k]) for k in ("index", "row", "cut")) != (i, row, cut):
        raise ValueError("Opening mismatch")


class Case(NamedTuple):
    """Pair the unrestricted answers and the closed comparison at one prefix."""

    unrestricted: Outcome
    fixed: Outcome
    interior: int
    right: int
    same: bool
    tied: bool
    returning: bool
    singleton: bool
    clear: bool
    absent: bool
    unseen: bool


class Evidence:
    """Read only one row of the precommitted decisions at a time."""

    def __init__(self, split: str) -> None:
        """Open literal records, training text and votes."""
        earlier = EARLIER / "prose"
        self.one = binary(earlier / "literal" / f"{split}.one")
        self.starts = binary(earlier / split / "starts")
        self.votes = records(WORK / f"{split}.prefix.votes")
        self.sites = Sites()
        self.seen = exposures(split)

    def literal(self, t: Trial, d: Record) -> tuple[int, Seq]:
        """Locate the exact words after the longest eligible suffix."""
        if (t.row, t.cut) != (int(d["row"]), int(d["cut"])):
            raise ValueError("Different Exact opening")
        idx = 8 * (self.starts[t.row] + t.cut - t.row - 3)
        w = self.one[idx]
        p = self.one[idx + 3]
        if not p or w < int(d["c"]):
            raise ValueError("No literal occurrence")
        return w, through_end(tuple(self.sites.text[p + 1 : p + 7]))

    def match(
        self, i: int, t: Trial, d: Record, w: int
    ) -> tuple[dict[str, Seq], bool, int, int, bool]:
        """Check every retained ballot against the earlier writer."""
        edge = numbers(d["move"])
        moves = numbers(d["move_vote"])
        if not useful(d, w):
            return dict.fromkeys(ARMS, edge), moves[3] < 6, 0, 0, False
        r = next(self.votes)
        check(r, i, t.row, t.cut)
        if int(r["edges"]) != int(d["matched"]) or numbers(r["edge"]) != (
            int(d["sites"]),
            *moves[:3],
        ):
            raise ValueError("Support or vote mismatch")
        size = int(r["size"])
        z = int(r["z"])
        if z < w or size != max(0, t.cut - int(d["w"]) - int(r["a"]) - z):
            raise ValueError("Interior mismatch")
        raw, moved = voted(self.sites, r, t.visible[: int(d["w"])])
        if raw["edge"] != edge:
            raise ValueError("Different continuation")
        return raw, moved, size, z, int(r["a"]) + z == int(d["matched"])

    def at(self, i: int, t: Trial, d: Record, location: str) -> Case:
        """Preserve the original choice between the suffix and the two origins."""
        w, literal = self.literal(t, d)
        raw, moved, size, z, same = self.match(i, t, d, w)
        u = Outcome(
            t.row,
            len(t.answer) - int(0 in t.answer),
            t.answer,
            reached=True,
            choices=raw,
        )
        votes = numbers(d["move_vote"])
        selected = int(d["matched"]) > w or votes[3] < 6
        choices = raw.copy() if selected else dict.fromkeys(ARMS, literal)
        choices["one"] = literal
        choices["independent"] = (
            raw["tie"] if int(d["matched"]) > w or moved else literal
        )
        return Case(
            u,
            u._replace(choices=choices),
            size if selected else 0,
            z,
            same,
            bool(votes[1]),
            votes[3] < 6,
            votes[0] == 1,
            t.clear,
            numbers(location)[0] < 0,
            u.real >= 6 and self.seen[t.answer].paragraph < 0,
        )


def cases(split: str) -> Iterator[Case]:
    """Require the earlier saved prefix and all eligibility choices to agree."""
    ledger = Evidence(split)
    exact = records(STRUCTURE / f"{split}.exact.tsv")
    with (STRUCTURE / f"{split}.replay").open(encoding="utf-8") as known:
        for i, (t, d, location) in enumerate(
            zip(trials(split, load(split)), exact, known, strict=True)
        ):
            yield ledger.at(i, t, d, location)
    if next(ledger.votes, None):
        raise ValueError("Unused votes")


def diagnostics(c: Case) -> Iterator[str]:
    """Check support, exposure, ties and the distance of the last interior position."""
    yield "tie" if c.tied else "sole"
    yield "returned" if c.returning else "literal"
    if c.tied:
        yield "singleton" if c.singleton else "repeated"
    if c.clear:
        yield "inside_clear"
    if c.absent:
        yield "absent"
    if c.right >= 12:
        yield "far"
    if c.same:
        yield "same_edges"
    if c.interior >= 3:
        yield "deep"


def broad(split: str) -> None:
    """Keep the parent rule for taking Edge fixed across its alternatives."""
    counts: dict[str, Counts] = defaultdict(Counts)
    previous = -1
    first_tie: set[int] = set()
    first: set[int] = set()
    different: set[int] = set()
    for c in cases(split):
        counts["unrestricted"].add(c.unrestricted)
        out = c.fixed
        counts["eligible"].add(out)
        if previous != out.row:
            counts["first_page"].add(out)
        previous = out.row
        if c.clear:
            counts["clear"].add(out)
        if c.unseen:
            counts["unseen"].add(out)
        if not c.interior:
            continue
        counts["inside"].add(out)
        if out.row not in first:
            counts["first_inside"].add(out)
            first.add(out.row)
        if c.tied and out.row not in first_tie:
            counts["first_tie"].add(out, reduced=True)
            first_tie.add(out.row)
        if out.choices["tie"] != out.choices["edge"] and out.row not in different:
            counts["first_change"].add(out, reduced=True)
            different.add(out.row)
        for key in diagnostics(c):
            counts[key].add(out, reduced=True)
    show("prefix", counts)


def after(split: str) -> None:
    """Test the post-return task, holding all upstream words constant."""
    v = load(split)
    sites = Sites()
    suffix = records(AFTER / f"{split}.suffix.tsv")
    for group, kind in enumerate(KINDS):
        counts: dict[str, Counts] = defaultdict(Counts)
        new = records(WORK / f"{split}.{kind}.votes")
        previous = -1
        first: set[int] = set()
        for i, t in enumerate(answers(split, v, suffix, group)):
            p = t.p
            size = 0
            if t.outputs["renew"]:
                d = next(new)
                check(d, i, p.row, p.start)
                predictions, _ = voted(sites, d, p.visible[: p.width], post=True)
                size = int(d["size"])
                if predictions["again"] != t.outputs["again"]:
                    raise ValueError("Different renewed vote")
            else:
                predictions = dict.fromkeys(ARMS + POST, t.outputs["again"])
            predictions["prior"] = t.outputs["prior"]
            out = Outcome(p.row, t.remaining, t.actual, t.right, predictions)
            counts["all"].add(out, extra=True)
            if p.row != previous:
                counts["first_page"].add(out, extra=True)
            previous = p.row
            if t.clear:
                counts["clear"].add(out, extra=True)
            if size:
                counts["inside"].add(out, extra=True)
                if p.row not in first:
                    counts["first_inside"].add(out, extra=True)
                    first.add(p.row)
        if next(new, None):
            raise ValueError("Unused renewal")
        show(kind, counts)
    if next(suffix, None):
        raise ValueError("Unused earlier decisions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--post", action="store_true")
    args = parser.parse_args()
    if args.post:
        after(args.split)
    else:
        broad(args.split)

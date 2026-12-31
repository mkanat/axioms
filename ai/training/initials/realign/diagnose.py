"""Describe which choices changed and when correct letters conceal a different reading."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.initials.collect import compress, sign
from ai.training.initials.controls import marked
from ai.training.initials.inventory import following, omissions
from ai.training.initials.realign.assess import digits, trials
from ai.training.initials.realign.cycle import FIXED
from ai.training.initials.realign.grid import base, load
from ai.training.initials.realign.inverse import inputs as expansions
from ai.training.initials.realign.learn import inputs
from ai.training.initials.realign.panel import reviewed
from ai.training.initials.realign.paths import WORK, Uses, paths
from ai.training.initials.realign.writing import (
    WRITERS,
    Generated,
    replay,
    restore,
    winners,
)
from ai.training.initials.score import Comparison, records
from ai.training.initials.write import EMPTY

if TYPE_CHECKING:
    from ai.training.initials.realign.predict import Index
    from ai.training.initials.score import Row


def target() -> dict[Index, str]:
    """Keep every definite letter agreement, including any non-final selections."""
    return {
        key: a.letters
        for key, (a, b) in reviewed().items()
        if a.letters == b.letters and a.letters.isdigit()
    }


def small(answers: dict[Index, str]) -> None:
    """Read using smaller, previously proposed lists of words allowed to be omitted."""
    uses = Uses()
    for src in inputs():
        if len(src.options) == 1:
            uses.add(src.prior, src.options[0])
    lower = sorted(
        (w for w in uses.markers() if sign(w) == "l"),
        key=lambda w: (-uses.omitted[w], w),
    )
    print("lowercase frequent", *lower[:4], "all", len(lower))
    controls = {"two": set(lower[:2]), "four": set(lower[:4]), "lower": set(lower)}
    pairs: dict[str, Comparison] = defaultdict(Comparison)
    counts: Counter[str] = Counter()
    for key, t in trials("test").items():
        if key not in answers:
            continue
        opts = paths(t.e.prior, t.e.answer())
        goal = answers[key]
        for method, skip in controls.items():
            prediction = digits(base(t.e.prior, opts, skip)["keep"])
            pairs[method].add(t.where.page, t.answers["single"], prediction, goal)
            counts[method] += prediction == goal
    print("method right compared_with_single changed single_wins control_wins")
    for method, v in pairs.items():
        print(method, counts[method], *v.totals()[:3])


def extra(line: str, r: Row) -> dict[str, Generated]:
    """Require identical coordinates and parent literal responses in the two runs."""
    a, b, z, p, *out = line.rstrip("\n").split("\t")
    if (int(a), int(b), z, p) != (
        r.example.row,
        r.example.column,
        r.outputs["z.literal"],
        r.outputs["pair.literal"],
    ):
        raise ValueError("Inconsistent additional responses")
    return {w: Generated.parse(v) for w, v in zip(FIXED, out, strict=True)}


def route(a: Generated, b: Generated) -> str:
    """Identify whether the checked pair switch or the actual letters changed."""
    if a.pair_checked != b.pair_checked:
        return "on" if a.pair_checked else "off"
    return "different spelling" if a.pair_checked else "literal"


def pair(v: Generated, literal: str) -> str:
    """Write the projected spelling only when the parent Prefer switch is on."""
    return v.text + " )" if v.pair_checked else literal


class Queries:
    """Count exact positions, spelling collisions and the result after checking support."""

    def __init__(self, answers: dict[Index, str]) -> None:
        """Read the original training winners and both stable combinations."""
        self.answers = answers
        self.tables = restore()
        self.tables.update({k: winners(load("write-" + k)) for k in FIXED})
        self.marks = omissions()
        self.counts: dict[str, Counter[str]] = defaultdict(Counter)
        self.open: dict[tuple[str, str], Comparison] = defaultdict(Comparison)
        self.n = 0

    def examine(self, row: Row, proposals: dict[str, Generated], goal: str) -> None:
        """Compare unrestricted masks with readers who saw the abbreviation."""
        e = row.example
        shape = marked(e.prior, self.marks)
        for w, g in proposals.items():
            mask = self.tables[w].get(shape, EMPTY).text
            if compress(e.prior, mask) != g.text:
                raise ValueError("Mismatch in projected spelling")
            same = digits(mask) == goal
            correct = g.text == e.answer()
            if same and not correct:
                raise ValueError("Agreed words did not reproduce the author's spelling")
            c = self.counts[w]
            c["n"] += 1
            c["candidate"] += bool(g.text)
            c["same"] += same
            c["spelling"] += correct
            c["other"] += correct and not same
            c["project"] += g.pair_checked
            c["exact"] += g.pair_checked and same
            c["alias"] += g.pair_checked and correct and not same
            c["literal"] += (
                not g.pair_checked and row.outputs["pair.literal"] == e.answer() + " )"
            )

    def add(self, row: Row, proposals: dict[str, Generated]) -> None:
        """Count differences at the original openings with and without a target cue."""
        self.n += 1
        e = row.example
        goal = self.answers.get((e.row, e.column))
        if goal:
            self.examine(row, proposals, goal)
        baseline = row.outputs["pair.literal"]
        for new, old in (("cross", "near"), ("later", "previous"), FIXED):
            a = proposals[new]
            b = proposals[old]
            label = new + "-" + old
            if e.answer() and a.text != b.text:
                self.open[(label, "form")].add(
                    row.location.page, a.text, b.text, e.answer()
                )
            if a.pair_checked == b.pair_checked and (
                not a.pair_checked or a.text == b.text
            ):
                continue
            x = pair(a, baseline)
            y = pair(b, baseline)
            if x != y:
                answer = following(e.later, 2)
                self.open[(label, "overall")].add(row.location.page, x, y, answer)
                self.open[(label, route(a, b))].add(row.location.page, x, y, answer)

    def report(self) -> None:
        """Show both the direct proposal and the contribution from actual projections."""
        columns = (
            "n",
            "candidate",
            "same",
            "spelling",
            "other",
            "project",
            "exact",
            "alias",
            "literal",
        )
        print("writer", *columns)
        for w in (*WRITERS, *FIXED):
            print(w, *(self.counts[w][k] for k in columns))
        print("openings", self.n)
        print("writer against condition changed gained lost net")
        for (label, case), v in sorted(self.open.items()):
            print(label, case, *v.totals()[:4])


def inspect(answers: dict[Index, str]) -> None:
    """Read the sealed outputs of the main writer and diagnostic variants together."""
    queries = Queries(answers)
    with (
        (WORK / "test.writing").open(encoding="utf-8") as file,
        (WORK / "test.fixed").open(encoding="utf-8") as fixed,
    ):
        next(file)
        for line, other, row in zip(file, fixed, records("test"), strict=True):
            queries.add(row, {**replay(line, row), **extra(other, row)})
    queries.report()


def early(split: str) -> None:
    """Ask whether reversing a name also beats shorter existing literal completions."""
    cases = 0
    comparison: dict[str, Comparison] = defaultdict(Comparison)
    raw: Counter[str] = Counter()
    inserted: Counter[str] = Counter()
    for row, _, data in expansions(split):
        if data["literal"] or not data["cross"]:
            continue
        cases += 1
        for width, span in ((1, "z"), (2, "pair")):
            new = " ".join(data["cross"].split()[:width])
            goal = following(row.example.later, width)
            for variant in ("literal", "prefer"):
                name = span + "." + variant
                old = row.outputs[name]
                raw[name] += old == goal
                inserted[name] += new == goal
                comparison[name].add(row.location.page, new, old, goal)
    print(split, "reverse cases", cases, "original expanded changed gained lost net")
    for method, p in comparison.items():
        print(method, raw[method], inserted[method], *p.totals()[:4])


if __name__ == "__main__":
    labels = target()
    small(labels)
    inspect(labels)
    early("dev")
    early("test")

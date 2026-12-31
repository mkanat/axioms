"""Apply the smaller glyph inventories to the same sealed word completions."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.revisions.spell import panels
from ai.training.revisions.spell.hidden import MASKS, Masks
from ai.training.revisions.spell.metrics import Scores
from ai.training.revisions.spell.produce import SETS, SPLITS, files
from ai.training.revisions.spell.scale import FRACTIONS
from ai.training.revisions.spell.stability import Consequences

if TYPE_CHECKING:
    from ai.training.revisions.spell.panels import Cut
    from ai.training.revisions.spell.produce import Files
    from ai.training.revisions.spell.spelling import Words

TESTS = (
    ("natural", "initial_map"),
    ("closure", "round_one"),
    ("residual", "column"),
    ("residual", "turn"),
    ("residual", "initial_map"),
)


class Panel:
    """The vocabulary and the supplied letters stay fixed across all sizes."""

    def __init__(self, paths: Files, divide: int) -> None:
        """Prepare each group before examining the target continuations."""
        data = paths.catalog if divide == 1 else paths.catalog / str(divide)
        self.masks = Masks(data)
        self.score = Scores("popular", TESTS)
        self.net: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
        self.late: dict[str, Counter[str]] = {
            x: Counter()
            for x, answers in self.masks.guesses.items()
            if answers["closure"] and not answers["round_one"]
        }
        self.pages: dict[str, set[int]] = defaultdict(set)

    def submit(self, q: Cut, replies: dict[str, Words], groups: list[str]) -> None:
        """Consider every supplied discrepancy with the same two possible replies."""
        x, p = q.row.old[q.i], q.body[0]
        a, b = replies["popular"], replies["graft"]
        shifts = set(self.masks.active(x, p))
        moves = {key: b if key in shifts else a for key in MASKS}
        visible = {"popular": a, **moves}
        self.score.add(q.row.page, q.ref, visible, groups)
        if "closure" in shifts and "round_one" not in shifts and "hidden" in groups:
            glyph = x[len(p) - 1]
            self.pages[glyph].add(q.row.page)
            self.late[glyph].update(
                n=1,
                initial=int(len(p) == 1),
                changed=int(a[0] != b[0]),
                win=int(b[0] == q.ref[0] and a[0] != q.ref[0]),
                lose=int(a[0] == q.ref[0] and b[0] != q.ref[0]),
            )
        if shifts and len(q.ref[0]) > len(p) and a[:1] != b[:1]:
            which = x[len(p) - 1]
            for trial, base in TESTS:
                credit = moves[trial][0] == q.ref[0]
                debit = moves[base][0] == q.ref[0]
                self.net[(trial, base)][which] += credit - debit


def replay(paths: Files) -> None:
    """Check that all full-data replays reproduce the issued answers exactly."""
    reports = {d: Panel(paths, d) for d in FRACTIONS}
    alternatives = Consequences()
    ledger = panels.Ledger(paths.dest / "partial.tsv")
    for row in panels.rows(paths):
        for q in ledger.for_row(row):
            replies = panels.partial(q)
            p = q.body[0]
            alternatives.add(row.old[q.i], p, replies, q.ref, row.page)
            active = set(reports[1].masks.active(row.old[q.i], p))
            for key in MASKS:
                pred = replies["graft" if key in active else "popular"]
                if replies["mask_" + key] != pred:
                    raise ValueError("Earlier answers and replay differ")
            scope = []
            if len(q.ref[0]) > len(p):
                scope.append("hidden")
                if q.body[1] == "0":
                    scope.append("no_direct_hidden")
            for panel in reports.values():
                panel.submit(q, replies, scope)
    if ledger.at:
        raise ValueError("Missing paragraphs")
    summarize(paths, reports)
    alternatives.write(paths)


def summarize(paths: Files, reports: dict[int, Panel]) -> None:
    """Preserve article and glyph signs. A single common glyph can move many answers."""
    with (
        (paths.dest / "scales.counts.tsv").open("w", encoding="utf-8") as f,
        (paths.dest / "scales.glyphs.tsv").open("w", encoding="utf-8") as g,
        (paths.dest / "scales.late.tsv").open("w", encoding="utf-8") as h,
    ):
        print("divide", "trial", "base", "up", "down", "drop", sep="\t", file=g)
        fields = ("n", "initial", "changed", "win", "lose")
        print("divide", "a", "b", "pages", *fields, sep="\t", file=h)
        for d, panel in reports.items():
            scratch = paths.dest / "latest.scale.tsv"
            panel.score.write(scratch)
            with scratch.open(encoding="utf-8") as tmp:
                head = next(tmp)
                if d == FRACTIONS[0]:
                    f.write("divide\t" + head)
                for line in tmp:
                    f.write(f"{d}\t" + line)
            for trial, base in TESTS:
                counts = panel.net[(trial, base)]
                delta = counts.total() - max(0, max(counts.values(), default=0))
                print(
                    d,
                    trial,
                    base,
                    sum(v > 0 for v in counts.values()),
                    sum(v < 0 for v in counts.values()),
                    delta,
                    sep="\t",
                    file=g,
                )
            for a, total in sorted(panel.late.items()):
                b = panel.masks.guesses[a]["closure"]
                print(
                    d,
                    a,
                    b,
                    len(panel.pages[a]),
                    *(total[k] for k in fields),
                    sep="\t",
                    file=h,
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument("kind", choices=SETS)
    args = parser.parse_args()
    replay(files(args.split, args.kind))

"""Show the evidence for one continuation or one edited interior on its fixed ballot."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.recurrence.interior.audit import donor, leading, replay, scope, select
from ai.training.recurrence.interior.origins import project
from ai.training.recurrence.interior.request import KINDS, WORK, Request
from ai.training.recurrence.ledger import DATA, load, numbers, records
from ai.training.recurrence.structure.collect import Sites

if TYPE_CHECKING:
    from ai.training.recurrence.interior.audit import Donor
    from ai.training.recurrence.ledger import Record, Seq


class View(NamedTuple):
    """Original anchors and the winner before spelling out any proposal."""

    q: Request
    names: Record
    words: list[str]

    def show(self, content: Seq) -> str:
        """Render negative occurrence labels as their visible words."""
        return " ".join(
            self.words[k if k >= 0 else self.q.visible[-1 - k]] or "End"
            for k in content
        )


class Reader:
    """Load only a training corpus and the selected partition."""

    def __init__(self, split: str) -> None:
        """Make both sets of article numbers and training spellings available."""
        self.pool = Sites()
        self.train = Articles("train")
        self.pages = Articles(split)
        self.v = load(split)
        self.letters = (DATA / "characters").read_bytes()

    def details(self, v: View, entries: list[Donor]) -> None:
        """Display the selected intervals and the strongest signed matches."""
        q, d = v.q, v.names
        a = int(d["a"])
        z = int(d["z"])
        x = q.visible[q.width + a : -z]
        print("Page", self.pages.at(q.row).page, "row", q.row, "cut", q.cut)
        print(
            v.show(q.visible[: q.width + a]),
            "[",
            v.show(x),
            "]",
            v.show(q.visible[-z:]),
        )
        print("Selected sites", len(entries))
        for t in entries:
            item = t.site
            winners = [
                k
                for k in (
                    "edge",
                    "tie",
                    "tie_mass",
                    "tie_reverse",
                    "tie_slide",
                    "column",
                    "column_both",
                )
                if numbers(d[k])[3] == item
            ]
            if len(entries) > 12 and not winners:
                continue
            span = t.p[a:-z]
            r = project(x, span, self.letters)
            row = self.pool.raw[4 * item]
            print(item, self.train.at(row).page, v.show(span), "|", v.show(t.answer))
            print(" ", r.anywhere, r.ends, " ".join(winners))
            for shift, indices in list(r.offsets.items())[:3]:
                print(
                    " ",
                    shift,
                    *(f"{i + q.width + a}={self.v.words[x[i]]}" for i in indices),
                )

    def view(
        self,
        split: str,
        kind: str,
        key: tuple[int, int],
        change: tuple[int, str] | None,
    ) -> None:
        """Recompute the complete ballot, optionally replacing a residual Mass."""
        votes = records(WORK / f"{split}.{kind}.votes")
        with (WORK / f"{split}.{kind}").open(encoding="utf-8") as f:
            for line, d in zip(f, votes, strict=True):
                if (int(d["row"]), int(d["cut"])) != key:
                    continue
                q = Request.parse(line)
                items = [donor(self.pool, q, i) for i in scope(self.pool, q)]
                group = select(q, items)
                v = View(q, d, self.v.words)
                self.details(v, leading(group.entries))
                if change:
                    index, word = change
                    if not q.width + group.a <= index < q.cut - group.z:
                        raise ValueError(
                            "Position must lie inside the trimmed interval"
                        )
                    values = list(q.visible[q.width :])
                    values[index - q.width] = self.v.encode(word)[0]
                    results = replay(tuple(values), group.entries, group.a, group.z)
                    print("On the same sites after replacing", index, "with", word)
                    for label in ("edge", "tie", "tie_mass", "tie_reverse", "column"):
                        r = results[label]
                        first = next(t for t in items if t.site == r.first)
                        print(label, r.first, v.show(first.answer))
                return
        raise ValueError("Opening absent from the interior ballots")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("kind", choices=KINDS)
    parser.add_argument(
        "coordinates",
        type=int,
        nargs="+",
        help="pairs of row and cut, before the second X for the later tasks",
    )
    parser.add_argument("--change", nargs=2, metavar=("POSITION", "WORD"))
    args = parser.parse_args()
    edit = (int(args.change[0]), args.change[1]) if args.change else None
    engine = Reader(args.split)
    for address in zip(args.coordinates[::2], args.coordinates[1::2], strict=True):
        engine.view(args.split, args.kind, address, edit)

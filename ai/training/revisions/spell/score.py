"""Only after writing, compare answers with the editor's actual words."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.revisions.spell import panels, policy
from ai.training.revisions.spell.catalog import Table
from ai.training.revisions.spell.displacement import Displacement
from ai.training.revisions.spell.initials import Initials
from ai.training.revisions.spell.metrics import Scores
from ai.training.revisions.spell.prefix import SPANS
from ai.training.revisions.spell.produce import ACTIVE, SETS, SPLITS, files
from ai.training.revisions.spell.spelling import change, family, visible

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.spell.panels import Cut, Row
    from ai.training.revisions.spell.spelling import Words

type Replies = dict[str, Words]
PARTIAL_PAIRS = (
    ("joint", "letters"),
    ("joint", "support"),
    ("joint", "mirror"),
    ("joint", "frequency"),
    ("framed", "reversed"),
    ("counterpart", "forward"),
    ("long", "counterpart"),
    ("applied", "long"),
    ("earlier", "joint"),
    ("applied", "framed"),
    ("applied", "popular"),
    ("single", "applied"),
    ("all_letters", "single"),
    ("inward", "single"),
    ("outward", "single"),
    ("located", "single"),
    ("located", "applied"),
    ("mask_residual", "mask_column"),
    ("mask_closure", "mask_round_one"),
    ("mask_residual", "popular"),
    ("mask_residual", "mask_initial_map"),
    ("mask_residual", "mask_turn"),
    ("mask_natural", "mask_initial_map"),
    ("edge_selected", "edge_start"),
    ("edge_selected", "edge_middle"),
    ("edge_selected", "edge_end"),
    ("edge_selected", "edge_turn"),
    ("edge_selected", "popular"),
    ("edge_known", "counterpart"),
    ("complete", "applied"),
    ("complete", "benchmark"),
)
INITIAL_PAIRS = (
    ("follow", "copy"),
    ("start", "end"),
    ("start", "rare"),
    ("combined", "start"),
    ("combined", "pair"),
    ("start_run", "start"),
    ("combined_run", "combined"),
    ("inner", "role"),
    ("glyphs", "ordered"),
)
BASELINES = ("carry", "equal_length", "same_tail", "missing", "matched")
MERGED = (
    ("all_channels", "joined"),
    ("all_channels", "same_tail"),
    ("adjusted", "carry"),
    ("adjusted", "missing"),
    ("marks", "carry"),
    ("adjusted", "marks"),
    ("spelling", "uniform"),
    ("uniform", "carry"),
    ("adjusted", "spelling"),
    ("matched", "missing"),
    ("control", "matched"),
    ("once", "control"),
    ("neighbor", "once"),
    ("revised", "neighbor"),
    ("revised", "missing"),
    ("revised", "control"),
    ("revised", "adjusted"),
)


def coverage(row: Row) -> Counter[str]:
    """Count every literal answer. A true End can be a first Mass."""
    totals: Counter[str] = Counter()
    x, y = row.old, row.new
    totals["rows"] = 1
    totals["identical"] = x == y
    a = (*x, "")
    b = (*y, "")
    totals["n"] = len(b)
    totals["n2"] = max(len(y) - 1, 0)
    totals["n6"] = max(len(y) - 5, 0)
    missing = anchors = first = two = six = full = 0
    for j, p in enumerate(row.origins):
        if not p:
            missing += 1
            continue
        anchors += p >= ACTIVE
        i = (p & (ACTIVE - 1)) - 1
        if a[i] != b[j]:
            continue
        first += 1
        two += j + 1 < len(y) and a[i + 1] == b[j + 1]
        if a[i : i + 6] == b[j : j + 6]:
            full += 1
            six += j + 6 <= len(y)
    totals.update(
        abstain=missing, anchored=anchors, first=first, two=two, six=six, full=full
    )
    return totals


def close(q: Cut) -> tuple[str, str] | None:
    """Isolate comparable changes using the actual right context after scoring."""
    a, b = q.row.old, q.row.new
    i, j = q.i, q.j
    options = []
    for w, v in SPANS:
        if i + w + 2 > len(a) or j + v + 2 > len(b):
            continue
        if a[i + w : i + w + 2] != b[j + v : j + v + 2]:
            continue
        x, y = " ".join(a[i : i + w]), " ".join(b[j : j + v])
        if change(x, y):
            options.append((x, y))
    return options[0] if len(options) == 1 else None


class Study:
    """Reconstruct the predeclared shifts and the diagnostic subgroups."""

    def __init__(self, split: str, kind: str) -> None:
        """Keep age and alignment metadata separate from the writers."""
        self.paths = files(split, kind)
        self.initials = Initials(self.paths.catalog)
        self.exact = Table(self.paths.catalog, "literal")
        self.vocab = Table(self.paths.catalog, "counts")
        self.age = panels.dates(split)
        self.openings = panels.leads(split)
        self.tags: list[str] = []
        self.moved: set[tuple[str, str]] = set()
        self.typed: set[tuple[str, str]] = set()
        self.paired: set[tuple[str, str]] = set()
        self.early = Scores("copy", (("joint", "letters"), ("joint", "mirror")))
        self.forward = Scores("follow", INITIAL_PAIRS)
        self.letters = Scores("common", PARTIAL_PAIRS)
        self.joined = Scores("copy", MERGED)
        self.split = Displacement(self.exact, self.vocab, split=True)
        self.join = Displacement(self.exact, self.vocab, split=False)
        self.totals: Counter[str] = Counter()

    def _novel(self, w: str) -> bool:
        return self.vocab.both(w) == (0, 0)

    def _prior(self, q: Cut) -> Iterator[str]:
        _, _, _, _, old, _, x, y, _, _, _, _, _ = q.body
        yield family(x, y)
        yield "same" if old == x else "different"
        if (
            old != x
            and old.casefold() not in x.casefold()
            and x.casefold() not in old.casefold()
        ):
            yield "separate"
        if (x, y) not in self.moved:
            self.moved.add((x, y))
            yield "first_exchange"
        if not self.exact.frequency(x + "\t" + y):
            yield "fresh"
        if self._novel(y.partition(" ")[0]):
            yield "novel_offer"

    def _near(self, q: Cut, *, hidden: bool) -> Iterator[str]:
        if result := close(q):
            x, y = result
            yield "near"
            yield family(x, y)
            if hidden:
                yield "near_hidden"
            if not self.exact.frequency(x + "\t" + y):
                yield "near_fresh"
                if hidden:
                    yield "near_fresh_hidden"
                if x.casefold() != y.casefold():
                    yield "fresh_beyond_case"

    def _typed(self, q: Cut, replies: Replies) -> Iterator[str]:
        p, direct, offered, prior = q.body[:4]
        x, y = q.row.old[q.i], q.row.new[q.j]
        if not p or visible(x, y) != p:
            raise ValueError("Incorrect first discrepancy")
        if (x, p) not in self.typed:
            self.typed.add((x, p))
            yield "first_old_prefix"
        hidden = len(y) > len(p)
        yield "hidden" if hidden else "no_letters_left"
        yield "initial" if len(p) == 1 else "long" if len(p) >= 4 else "short"
        if direct == "0" and hidden:
            yield "no_direct_hidden"
        if hidden and 1 < len(p) < len(x):
            yield "interior_hidden"
            if direct == "0":
                yield "interior_unrecorded"
        yield from self._availability(direct, offered, prior, replies)
        if self._novel(x):
            yield "novel_old"
        if self._novel(y):
            yield "novel_target"
            if hidden and y not in q.row.old and y not in q.row.new[: q.j]:
                yield "novel_hidden"
        if self._novel(replies["applied"][0]):
            yield "novel_offer"
        yield from self._near(q, hidden=hidden)
        yield from self._inside(x, p)

    @staticmethod
    def _availability(
        direct: str, offered: str, prior: str, replies: Replies
    ) -> Iterator[str]:
        if direct == "1":
            yield "direct"
        elif int(offered):
            yield "transfer"
            if int(offered) > 1:
                yield "competing"
        else:
            yield "no_witness"
        if prior == "1":
            yield "prior"
            if replies["earlier"] != replies["joint"]:
                yield "prior_intervention"

    def _inside(self, x: str, p: str) -> Iterator[str]:
        h = len(p)
        link = self.initials.alphabet.link
        if h < len(x) and link.get(x[h - 1]) == p[-1] and x[h] in link:
            yield "letter_pair"
            yield "first_glyph" if h == 1 else "later_glyph"

    def _next(self, q: Cut, replies: Replies) -> Iterator[str]:
        x, y, proposal, _, *_ = q.body
        yield "case" if x.casefold() == y.casefold() else "other"
        if replies["copy"] == ():
            yield "abstain"
        if not proposal:
            yield "no_partner"
            return
        z = q.row.old[q.i]
        yield "partner"
        if (x, z) not in self.paired:
            self.paired.add((x, z))
            yield "first_pair"
        if ("pair", x, z) not in self.initials.votes:
            yield "unused_pair"
        if ("word", "", z) not in self.initials.votes:
            yield "unused_word"
        yield "same" if x == z else "different"
        if x.casefold() not in z.casefold() and z.casefold() not in x.casefold():
            yield "separate"
        if replies["start"] != replies["follow"]:
            yield "marked"
        if replies["start"] != replies["rare"]:
            yield "frequency_disagrees"
        if not self.exact.frequency(z + "\t" + proposal):
            yield "fresh"
        if self._novel(proposal):
            yield "novel_offer"
        if replies["combined_run"] != replies["combined"]:
            yield "feedback"

    def _boundary(self, q: Cut) -> Replies:
        replies = panels.boundary(q)
        self.early.add(q.row.page, q.ref, replies, [*self.tags, *self._prior(q)])
        return replies

    def _letters(self, q: Cut, join: Replies | None) -> None:
        replies = panels.partial(q)
        if bool(join) != (len(q.body[0]) > len(q.row.old[q.i])):
            raise ValueError("Missing join comparison")
        result = policy.partial(replies, join)
        replies["complete"] = result.answer
        replies["benchmark"] = result.control
        self.letters.add(
            q.row.page, q.ref, replies, [*self.tags, *self._typed(q, replies)]
        )

    def _forward(self, q: Cut) -> Replies:
        replies = panels.initial(q, self.initials.alphabet)
        self.forward.add(
            q.row.page, q.ref, replies, [*self.tags, *self._next(q, replies)]
        )
        return replies

    def _carry(self, q: Cut) -> Replies:
        x, y = q.row.old[q.i - 1], q.row.new[q.j - 1]
        self.totals["prior_discrepancy"] += 1
        if x[0].isalpha() and y[0].isalpha():
            self.totals["split" if x.startswith(y) else "partial"] += 1
            self.totals["join"] += y.startswith(x)
        else:
            self.totals["outside_letters"] += 1
        return panels.carry(q)

    def _check(self) -> None:
        for k, book in (
            ("partial", self.letters),
            ("split", self.split.stats),
            ("join", self.join.stats),
        ):
            n = book.counts["all"].n if "all" in book.counts else 0
            if self.totals[k] != n:
                raise ValueError((k, n, self.totals[k]))

    def _combine(self, row: Row, j: int, channels: tuple[Replies | None, ...]) -> None:
        echo, follow, split, carry = channels
        if echo and follow:
            self.totals["overlap"] += 1
        if echo and split:
            self.totals["split_overlap"] += 1
        if follow and split:
            raise ValueError("Impossible first-letter change and truncation")
        copy = row.copy(j)
        panel = {
            "copy": copy,
            "echo": echo["joint"] if echo else copy,
            "strict": echo["strict"] if echo else copy,
            "continue": follow["follow"] if follow else copy,
            "start": follow["start"] if follow else copy,
            "one": follow["combined"] if follow else copy,
            "serial": follow["combined_run"] if follow else copy,
        }
        panel["joined"] = follow["combined_run"] if follow else panel["strict"]
        panel["split"] = split["run"] if split else copy
        panel["all_channels"] = split["run"] if split else panel["joined"]
        if (follow or split) and not carry:
            raise ValueError("Missing one-word control")
        for key in BASELINES:
            panel[key] = carry[key] if carry else copy
        panel["marks"] = split["mark"] if split else panel["carry"]
        panel["uniform"] = split["run"] if split else panel["carry"]
        panel["spelling"] = follow["combined_run"] if follow else panel["uniform"]
        panel["adjusted"] = (
            panel["strict"]
            if not (follow or split) and panel["strict"] != copy
            else panel["spelling"]
        )
        proposed = policy.boundary(copy, channels)
        panel["control"] = proposed.control
        panel["once"] = split["once"] if split else panel["matched"]
        panel["neighbor"] = follow["combined_run"] if follow else panel["once"]
        panel["revised"] = proposed.answer
        self.joined.add(
            row.page,
            row.new[j : j + 6] if j + 6 <= len(row.new) else (*row.new[j:], ""),
            panel,
            self.tags,
        )

    def run(self) -> None:
        """Check every recorded position, saving only grouped counts in the reports."""
        out = self.paths.dest
        ledgers = [
            panels.Ledger(out / f"{k}.tsv")
            for k in ("boundary", "partial", "initial", "join", "split", "carry")
        ]
        a, b, c, d, e, f = ledgers
        for row in panels.rows(self.paths):
            self.totals.update(coverage(row))
            revision, category = self.age[row.page]
            if revision != row.revision:
                raise ValueError("Wrong revision date")
            self.tags = [
                category,
                "lead" if (row.old_row, row.new_row) in self.openings else "body",
            ]
            before = {q.j: self._boundary(q) for q in a.for_row(row)}
            after = {q.j: self._forward(q) for q in c.for_row(row)}
            spaces = {q.j: self.split.score(q, self.tags) for q in e.for_row(row)}
            carry = {q.j: self._carry(q) for q in f.for_row(row)}
            for j in sorted(
                before.keys() | carry.keys() | after.keys() | spaces.keys()
            ):
                self._combine(
                    row, j, (before.get(j), after.get(j), spaces.get(j), carry.get(j))
                )
            joins = {q.j: self.join.score(q, self.tags) for q in d.for_row(row)}
            for q in b.for_row(row):
                self._letters(q, joins.pop(q.j, None))
            if joins:
                raise ValueError("Missing partial word")
        if any(k.at for k in ledgers):
            raise ValueError("Missing paragraphs")
        self._check()
        self.early.write(out / "boundary.counts.tsv")
        self.forward.write(out / "initial.counts.tsv")
        self.letters.write(out / "partial.counts.tsv")
        self.joined.write(out / "merged.counts.tsv")
        self.split.stats.write(out / "split.counts.tsv")
        self.join.stats.write(out / "join.counts.tsv")
        self.complete(out / "unconditional.tsv")

    def complete(self, dest: Path) -> None:
        """Add back every unmodified copy, abstention and unchanged paragraph."""
        with (self.paths.dest / "coverage.tsv").open("w", encoding="utf-8") as out:
            for k, v in sorted(self.totals.items()):
                print(k, v, sep="\t", file=out)
        counts = self.joined.counts["all"].records
        base = counts[("copy", "copy")]
        t = self.totals
        with dest.open("w", encoding="utf-8") as out:
            print(
                "trial",
                "n",
                "n2",
                "n6",
                "one",
                "two",
                "six",
                "full",
                sep="\t",
                file=out,
            )
            for (method, base_name), r in counts.items():
                if base_name != "copy":
                    continue
                print(
                    method,
                    t["n"],
                    t["n2"],
                    t["n6"],
                    t["first"] + r.first - base.first,
                    t["two"] + r.two - base.two,
                    t["six"] + r.six - base.six,
                    t["full"] + r.full - base.full,
                    sep="\t",
                    file=out,
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument("kind", choices=SETS)
    args = parser.parse_args()
    Study(args.split, args.kind).run()

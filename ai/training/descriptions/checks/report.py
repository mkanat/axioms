"""Publish small count tables and independently check their Markdown rendering."""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.descriptions.checks.controls import RULES
from ai.training.descriptions.checks.requests import WORK, file_digest
from ai.training.descriptions.write.breadth.selection import methods

if TYPE_CHECKING:
    from collections.abc import Iterator

DEST = Path(__file__).parent / "counts"
type Fields = dict[str, str]
type Fact = tuple[str, str, str, str]
RAW = "selected_raw"
MAIN = "selected"
KEY = ("shared", "repeated", "wider", RAW, MAIN)
SPARSE = ("meaning_raw", "meaning")
EXTRA = (
    "open_left_raw",
    "open_left",
    "open_right_raw",
    "open_right",
    "parallel_raw",
    "parallel",
)
PLACEMENT = {name: "breadth-" + key for name, key in methods("blank").items()}


def number(s: str) -> str:
    """Show fractions as percentages, integer counts with separators."""
    return f"{float(s):.2%}" if "." in s else f"{int(s):,}"


@dataclass(slots=True)
class Table:
    """Keep one human-readable label for each reported fact."""

    title: str
    note: str
    fields: str
    rows: dict[str, list[str]] = field(default_factory=dict)

    def add(self, name: str, data: Fields) -> None:
        """Require named, unique rows with numerical entries."""
        if name in self.rows:
            raise ValueError(("Repeated row", self.title, name))
        self.rows[name] = [data[k] for k in self.fields.split()]

    def facts(self) -> Iterator[Fact]:
        """Keep raw numbers in a single canonical long-form table."""
        for label, values in self.rows.items():
            for key, value in zip(self.fields.split(), values, strict=True):
                yield self.title, label, key, value

    def markdown(self) -> str:
        """Use the same rows and columns in the presentation."""
        names = [s.replace("_", " ").capitalize() for s in self.fields.split()]
        if not self.rows or not names:
            raise ValueError(("Empty table", self.title))
        lines = ["## " + self.title, "", self.note, ""]
        data = [["Panel", *names], ["---"] * (len(names) + 1)]
        data.extend(
            ["\x60" + k + "\x60", *(number(v) for v in cells)]
            for k, cells in self.rows.items()
        )
        lines.extend("| " + " | ".join(row) + " |" for row in data)
        return "\n".join(lines)


class Book:
    """Read only aggregate evidence, never quoted text or individual answers."""

    def __init__(self, split: str) -> None:
        """Use one split across every panel."""
        self.split = split
        self.files: dict[Path, list[Fields]] = {}
        self.tables: list[Table] = []

    def source(self, name: str) -> list[Fields]:
        """Look up a reproducible table of counts exactly once."""
        k = Path(name)
        path = WORK / k.parent / f"{self.split}.{k.name}.tsv"
        if path not in self.files:
            with path.open(encoding="utf-8") as f:
                self.files[path] = list(csv.DictReader(f, delimiter="\t"))
        return self.files[path]

    def row(self, name: str, **match: str) -> Fields:
        """Fail on an ambiguous or unavailable measurement."""
        rows = [
            r for r in self.source(name) if all(r[k] == v for k, v in match.items())
        ]
        if len(rows) != 1:
            raise ValueError((name, match, len(rows)))
        return rows[0]

    def table(self, title: str, note: str, fields: str) -> Table:
        """Choose columns by their computed names."""
        result = Table(title, note, fields)
        self.tables.append(result)
        return result

    def writing(self) -> None:
        """Keep base rates and the complete denominators visible."""
        t = self.table(
            "Coverage",
            "Each page has one request from Start. The scored column counts available publisher labels. With no reference, an empty reply earns nothing.",
            "n scored end passed limited",
        )
        for r in self.source("blank.chosen.groups"):
            if r["writer"] == MAIN and r["group"] in {
                "paired",
                "all_labels",
                "no_reference",
                "no_prose",
                "neither",
            }:
                t.add(r["group"], r)
        t = self.table(
            "From Start",
            "All complete pairs. Exact requires End. Forms are distinct requested rows. The percentage gives each such wording equal weight. The final column counts articles receiving a writer's ten most frequent finished proposals.",
            "n first exact forms forms_hit equally_weighted top_ten_finished",
        )
        for w in (*("control-" + k for k in RULES), "donor", *KEY):
            source = "blank.chosen.scores" if w in {RAW, MAIN} else "blank.scores"
            t.add(w, self.row(source, writer=w))
        t = self.table(
            "Changing the short row",
            "The selected writer on the same pages as its matched raw control. A win means only the changed rule recovered the whole row. A loss means only the raw control did. Subsets overlap.",
            "n raw exact win loss",
        )
        for g in (
            "paired",
            "first_form",
            "except_ten",
            "clear",
            "same_32",
            "same_paragraph",
            "untouched",
            "long",
            "hundred_up",
            "10_to_99",
            "2_to_9",
            "once",
            "unseen_label",
            "contiguous",
            "in_order",
            "reordered",
            "reused",
            "new_mass",
            "no_alphabetic_overlap",
            "new",
            "new_clear",
            "new_clear_three_words",
            "two_pieces",
            "three_or_more_pieces",
            "impossible_from_pieces",
            "missing_pair",
        ):
            score = self.row("blank.chosen.groups", writer=MAIN, group=g)
            raw = self.row("blank.chosen.groups", writer=RAW, group=g)
            t.add(g, {**score, "raw": raw["exact"]})
        t = self.table(
            "Reassigning whole answers",
            "Preserve visible properties named at left. Other exact counts recoveries using a different article's answer. Both exact counts the intersection. The writer is fixed throughout.",
            "n same_target same_output exact other_exact both_exact",
        )
        for r in self.source("blank.chosen.swaps"):
            if r["writer"] == MAIN:
                t.add(r["hold"], r)
        t = self.table(
            "Supplied openings",
            "Each nonempty publisher prefix is a separate question, including the last. Up and down count pages with more or fewer exact continuations under the selected writer than its matched raw rule.",
            "n pages first raw exact win loss up down",
        )
        for g in (
            "paired",
            "terminal",
            "nonterminal",
            "cut_1",
            "cut_2",
            "cut_3_up",
            "new_nonterminal",
            "new_remainder",
            "new_both_two_up",
            "new_remainder_two_up_clear",
        ):
            score = self.row("prefix.chosen.groups", writer=MAIN, group=g)
            raw = self.row("prefix.chosen.groups", writer=RAW, group=g)
            t.add(g, {**score, "raw": raw["exact"]})
        t = self.table(
            "How far can the writer continue?",
            "Rows starting with prefix exclude terminal questions. The denominators n2, n3 and n6 require at least that many remaining real words or punctuation tokens. Hits require every position from the current opening through the stated distance.",
            "n first n2 two n3 three n6 six",
        )
        for task, group in (("blank", "paired"), ("prefix", "nonterminal")):
            for w in KEY:
                r = self.row(task + ".chosen.groups", writer=w, group=group)
                t.add(task + " " + w, r)

    def exposure(self) -> None:
        """Report the hidden opportunities as well as proposed new answers."""
        t = self.table(
            "Novel whole answers",
            "Unseen label tests equality with a complete training description. New also rules out every inner interval in training descriptions and paragraphs, and every interval in the supplied paragraph. Only nonempty finished answers enter the proposal counts.",
            "eligible_new finished_nonempty unseen_label unseen_label_hits proposed_new exact_new distinct_exact",
        )
        for w in (*KEY, *EXTRA, *SPARSE):
            t.add(w, self.row("novel", writer=w, group="paired"))
        t = self.table(
            "Novel continuations",
            "At least two original tokens remain. Check only the part after the visible prefix. A witness in that prefix also disqualifies a continuation from being new.",
            "n eligible_new proposed_new exact_new distinct_exact",
        )
        for w in (*KEY, *SPARSE):
            t.add(w, self.row("prefix.novel", writer=w, group="two_up_tail"))
        t = self.table(
            "Removing dates and punctuation",
            "The selected writer on novel material. Apply the same filter to references and replies. Same words allows differences in deleted tokens. Exact retains them all. Hit forms counts distinct nonempty alphabetic projections among exact successes.",
            "targets proposed exact same_words hit_pages hit_forms",
        )
        for task in ("blank", "prefix"):
            for g in (
                "new",
                "with_digit",
                "without_digit",
                "entirely_alphabetic",
                "three_words",
                "known_after_removal",
                "visible_after_removal",
                "new_after_removal",
                "new_three",
                "new_three_clear",
                "new_three_clear_nonlocal_word",
            ):
                t.add(
                    task + " " + g, self.row("letters", writer=MAIN, task=task, group=g)
                )
        t = self.table(
            "Selective replies",
            "Attempted questions only. Compare the answering rule to each complete baseline on those same questions. Abstentions and full-roster performance are reported separately.",
            "n first exact win loss up down",
        )
        for task in ("blank", "prefix"):
            for w in SPARSE:
                for base in ("shared", MAIN):
                    t.add(
                        f"{task} {w} vs {base}",
                        self.row(
                            task + ".meaning.issued",
                            writer=w,
                            base=base,
                            condition="issued",
                            group="paired",
                        ),
                    )
        t = self.table(
            "Covering abstentions",
            "Use a sparse writer alone or apply the named fallback only on a pass. All complete pairs or their nonempty prefixes are retained.",
            "n passed first exact",
        )
        for task in ("blank", "prefix"):
            for w in SPARSE:
                for suffix in ("", "-on-shared", "-on-selected"):
                    t.add(
                        task + " " + w + suffix,
                        self.row(task + ".meaning.scores", writer=w + suffix),
                    )

    def movement(self) -> None:
        """Expose paired changes with and without a competing Mass."""
        t = self.table(
            "Replacing or swapping one word",
            "One and two refer to widths of the same new spelling. Place it at the expected short position. Four exact requires both target edits and both off-position controls. All exact adds the original and the familiar swap.",
            "n original_exact one_at two_at four_exact swap_exact swap_kept all_exact",
        )
        for w in KEY:
            t.add(w, self.row("move/joint", writer=PLACEMENT.get(w, w), group="author"))
        t = self.table(
            "Changing the occupied position",
            "Selected writer. The other rows put the same invented material at a nearby unused site. In those two controls placement of the new spelling at the target position is an error.",
            "n placed anywhere exact kept",
        )
        for g in ("author", "matched_frequency", "common_original", "own"):
            for mode in ("one", "other_one", "two", "other_two", "swap"):
                t.add(
                    g + " " + mode,
                    self.row(
                        "move/positions", writer=PLACEMENT[MAIN], group=g, mode=mode
                    ),
                )
        t = self.table(
            "Competing spellings",
            "Each two-letter code names the occupants of the earlier X and Z sites in that order. R and W are familiar substitutes. Q is new. Old columns test the original X. See the [design](../move/competition.md).",
            "n at old_at exact old_exact",
        )
        for r in self.source("move/competition/positions"):
            if r["writer"] == MAIN and r["group"] == "all":
                t.add(r["mode"], r)
        t = self.table(
            "Paired competition",
            "The selected writer on both conditions of every pair. Count placement of the requested occupant at the target position.",
            "n a b both only_a only_b",
        )
        for r in self.source("move/competition/paired"):
            if r["writer"] == MAIN and r["group"] == "all" and r["measure"] == "at":
                t.add(r["pair"], r)
        t = self.table(
            "Two separated words",
            "Four requires the two changes together at every combination of widths. Cross requires success before and after trading the two invented words. See the [design](../move/two.md).",
            "n four_at four_exact cross_at cross_exact split_cross_at split_cross_exact",
        )
        for w in KEY:
            for g in ("all", "reversed"):
                t.add(w + " " + g, self.row("move/two/linked", writer=w, group=g))
        t = self.table(
            "Do the two changes compose?",
            "Selected writer. Singles exact requires exact replies to both single changes. Joint exact counts exact replies with both changes present at once. Lowercase means two tokens instead of one.",
            "n singles_at joint_at both_at singles_exact joint_exact both_exact",
        )
        for g in ("all", "reversed"):
            for mode in ("AB", "Ab", "aB", "ab"):
                t.add(
                    g + " " + mode,
                    self.row("move/two/composed", writer=MAIN, group=g, mode=mode),
                )

    def iteration(self) -> None:
        """Keep arbitrary opening scores separate from recursing on written positions."""
        t = self.table(
            "One word at a time from Start",
            "Use the first position and request a fresh continuation after every accepted word. Compare exact recovery to the same starting proposal used in full. The name selected pairs the two development choices.",
            "n direct exact gains losses longer shorter",
        )
        for r in self.source("resume/selected.rolling"):
            if r["group"] == "blank" and r["width"] == "1":
                t.add(r["writer"], r)
        t = self.table(
            "One more request after one correct word",
            "Compare the rest of the first reply with a new reply after accepting one correct word. Count both whole-answer and supplied-prefix openings, with one revision only.",
            "n pages changed first_changed direct exact gains losses",
        )
        for w in ("shared", "repeated", "wider", "reopen"):
            t.add(w, self.row("resume/stable", writer=w, group="after_one"))
        for w in (MAIN, RAW, "columns-parallel", "columns-serial", "columns-reopen"):
            t.add(w, self.row("resume/selected.stable", writer=w, group="after_one"))
        t = self.table(
            "Intervals between requests",
            "Use the selected rules. Compare successive requests at fixed intervals with taking the whole first proposal. Supplied excludes terminal openings. Unseen two up requires a new sequence of at least two remaining tokens.",
            "n direct exact gains losses up down",
        )
        for g in ("blank", "new", "supplied", "unseen_two_up"):
            for k in ("1", "2", "3", "6"):
                t.add(
                    g + " " + k,
                    self.row("resume/selected.rolling", writer=MAIN, group=g, width=k),
                )
        t = self.table(
            "Where another request changes the answer",
            "One matching word advances a nonempty opening to another cut. The selected prefix writer can use a whole beginning, a matching suffix or a literal fallback.",
            "n changed next_changed length_changed direct revised gain loss",
        )
        for r in self.source("resume/changes"):
            if r["writer"] == MAIN:
                t.add(r["transition"], r)
        t = self.table(
            "Retrospective bound",
            "The possible column allows choosing when to ask again after looking at the label. Several necessary means exact recovery requires at least two additional requests even with this advantage.",
            "n direct iterated possible one_revision several_necessary actual_several_necessary",
        )
        for w in (MAIN, RAW, "columns-parallel", "columns-serial"):
            for g in ("blank", "supplied", "unseen_two_up"):
                t.add(w + " " + g, self.row("resume/bounds", writer=w, group=g))
        t = self.table(
            "Full live replay",
            "Generate past disagreements on a fixed sample at interval one or three. Verified counts paired first disagreements or exact recoveries checked against the calculation. Left counts cases that proceeded to another request after leaving the publisher's wording.",
            "n verified replan changed left exact end limit passed",
        )
        for w in (
            MAIN,
            RAW,
            "repeated",
            "wider",
            "columns-parallel",
            "columns-parallel_raw",
            "columns-serial",
        ):
            for k in ("1", "3"):
                t.add(w + " " + k, self.row("resume/live.scores", writer=w, width=k))

    def write(self, directory: Path) -> None:
        """Save aggregate numbers plus digests of the consumed count tables."""
        directory.mkdir(parents=True, exist_ok=True)
        stem = directory / self.split
        with stem.with_suffix(".tsv").open("w", encoding="utf-8") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow(("table", "row", "column", "value"))
            for t in self.tables:
                writer.writerows(t.facts())
        title = "Development" if self.split == "dev" else "Held-out"
        intro = f"# {title} counts\n\nRead these tables with the [study guide](../README.md), [eligibility rules](../plan.md) and [column definitions](../protocol.md). The accompanying [tab-separated data]({self.split}.tsv) retain counts and proportions to nine decimal places."
        stem.with_suffix(".md").write_text(
            "\n\n".join([intro, *(t.markdown() for t in self.tables)]) + "\n",
            encoding="utf-8",
        )
        stem.with_suffix(".sha256").write_text(
            "".join(f"{file_digest(f)}  {f}\n" for f in sorted(self.files)),
            encoding="ascii",
        )


def facts(path: Path) -> dict[tuple[str, str, str], str]:
    """Read a compact count sheet without consulting the original corpus."""
    out = {}
    with path.open(encoding="utf-8") as f:
        rows = csv.reader(f, delimiter="\t")
        if next(rows) != ["table", "row", "column", "value"]:
            raise ValueError("Unexpected count schema")
        for title, row, column, n in rows:
            key = (title, row, column.replace("_", " ").capitalize())
            if key in out:
                raise ValueError(("Duplicate measurement", key))
            out[key] = number(n)
    return out


def verify_sheet(stem: Path) -> None:
    """Reconcile every table value regardless of Markdown padding."""
    expected = facts(stem.with_suffix(".tsv"))
    lines = stem.with_suffix(".md").read_text(encoding="utf-8").splitlines()
    title = ""
    fields: list[str] = []
    n = len(expected)
    for line in lines:
        if line.startswith("## "):
            title = line[3:]
        elif line.startswith("|"):
            key, *values = [v.strip().strip("\x60") for v in line.strip("|").split("|")]
            if key == "Panel":
                fields = values
            elif key.strip("-"):
                for column, value in zip(fields, values, strict=True):
                    if expected.pop((title, key, column)) != value:
                        raise ValueError((title, key, column))
    if not n or expected:
        raise ValueError("Missing measurements")
    print(n, "printed numbers agree with the tabulated counts")


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("split", choices=("dev", "test"))
    cmd.add_argument("--write", action="store_true")
    cmd.add_argument("--directory", type=Path, default=DEST)
    args = cmd.parse_args()
    if args.write:
        book = Book(args.split)
        book.writing()
        book.exposure()
        book.movement()
        book.iteration()
        book.write(args.directory)
    verify_sheet(args.directory / args.split)

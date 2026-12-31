"""Check whether one short changed interval accounts for a new exact twelve."""

from __future__ import annotations

import csv
import subprocess
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.combined.chains.pieces import AREAS, QUERY, questions
from ai.training.prose.combined.chains.run import parse, records
from ai.training.prose.combined.chains.verify import References, numbers
from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.combined.chains.pieces import Question
    from ai.training.prose.combined.chains.run import Case

DEFAULT = "combined_whole_6"
EQUAL = sum(1 << (5 * w) for w in range(1, 4))
SOURCES = ("T", "E", "P")
GROUPS = ("all", "no_single", "two_turns", "two_no_single")
COLUMNS = (
    "hits",
    "internal",
    "equal",
    "changed",
    "both_widths",
    "permissive",
    "none",
    "none_articles",
    "none_disjoint",
    "new_pair",
    "separated",
    "separated_articles",
    "separated_disjoint",
)


def openings(case: Case) -> Iterator[Question]:
    """Share exactly the earlier twelve-position assessments across writers."""
    for q in questions(case):
        if q.h == 12:
            yield q


def search(case: Case, stage: Path) -> Path:
    """Use the common position index and the original article for each request."""
    inputs = stage / "requests"
    with inputs.open("wb") as out:
        for q in openings(case):
            out.write(QUERY.pack(q.n, q.row, q.visible, q.h))
    program = compile_program("combined/chains/interval")
    table = stage / "interval_rows.tsv"
    subprocess.run(
        [
            program,
            case.root,
            case.split,
            "pilot" if case.pilot else "full",
            inputs,
            table,
        ],
        check=True,
    )
    return table


@dataclass(slots=True)
class Spread:
    """Concentration among successful passages with or without a specified witness."""

    hits: int = 0
    articles: int = 0
    disjoint: int = 0
    last: int = -1
    limit: int = 0

    def enter(self, n: int, page: int) -> None:
        """Count a maximal set of disjoint intervals of length twelve."""
        self.hits += 1
        self.articles += page != self.last
        self.last = page
        if n >= self.limit:
            self.disjoint += 1
            self.limit = n + 12


@dataclass(slots=True)
class Counts:
    """One writer, selection and alphabetic or overlap screen."""

    scores: Counter[str] = field(default_factory=Counter)
    widths: Counter[tuple[int, str]] = field(default_factory=Counter)
    none: Spread = field(default_factory=Spread)
    separated: Spread = field(default_factory=Spread)

    def record(self, n: int, page: int, row: dict[str, int], *, report: bool) -> None:
        """Count a passage once even when several widths or sources are available."""
        inside = row["T_internal"] | row["E_internal"] | row["P_internal"]
        any_match = row["T_any"] | row["E_any"] | row["P_any"]
        same, different = bool(inside & EQUAL), bool(inside & ~EQUAL)
        self.scores["hits"] += 1
        self.scores["internal"] += bool(inside)
        self.scores["equal"] += same
        self.scores["changed"] += different
        self.scores["both_widths"] += same and different
        self.scores["permissive"] += bool(any_match)
        if not any_match:
            self.none.enter(n, page)
        missing = row["missing"]
        self.scores["new_pair"] += bool(missing)
        if missing.bit_length() - (missing & -missing).bit_length() > 3:
            if any_match:
                raise ValueError(
                    "A single interval could not cover all the missing pairs"
                )
            self.separated.enter(n, page)
        if report:
            for key in range(1, 16):
                bit = 1 << key
                if inside & bit:
                    self.widths[(key, "hits")] += 1
                    for s in SOURCES:
                        self.widths[(key, s)] += bool(row[s + "_internal"] & bit)

    def summary(self) -> Iterator[int]:
        """Return the columns in the stated order."""
        for tag, group in (("none", self.none), ("separated", self.separated)):
            self.scores[tag] = group.hits
            self.scores[tag + "_articles"] = group.articles
            self.scores[tag + "_disjoint"] = group.disjoint
        return (self.scores[c] for c in COLUMNS)


class Study:
    """Read the original sites again before admitting evidence to the tables."""

    def __init__(self, case: Case) -> None:
        """Use the earlier substitution control only in the specified subset."""
        self.ref = References(case)
        self.train = numbers(case.training / "text")
        self.letters = (case.text / "letters").read_bytes()
        self.screen = numbers(case.table("overlap", "rows"))
        self.both = {
            (int(r["number"]), f"combined_{r['voice']}_6"): int(r["new_pair"])
            for r in records(case.out / "cases.tsv")
            if r["history"] == "3"
        }
        self.groups: defaultdict[tuple[str, str, str], Counts] = defaultdict(Counts)

    def available(self, q: Question, source: str) -> tuple[int, int]:
        """Give exclusive boundaries on the original training or supplied sites."""
        if source == "T":
            return 2, len(self.train)
        first = self.ref.starts[q.row]
        if source == "P":
            return first, first + q.visible
        article = bisect_left(self.ref.pages, self.ref.pages[q.row])
        return self.ref.starts[article], first

    def confirm(
        self, q: Question, row: dict[str, int], before: dict[str, str]
    ) -> tuple[bool, bool]:
        """Compare exact sites, their indicated widths and the original Hamming masks."""
        start = self.ref.locate(q.n)
        words = self.ref.future(start)[:12]
        if (q.row, q.visible) != (start.row, start.visible):
            raise ValueError("Mismatched request")
        for s in SOURCES:
            mask = int(before[s])
            inside, any_mask = row[s + "_internal"], row[s + "_any"]
            if (
                mask != row[s + "_single"]
                or bool(mask) != bool(any_mask & 32)
                or bool(mask & 1020) != bool(inside & 32)
            ):
                raise ValueError(
                    f"Single-position alternatives disagree at {q.n} in {s}"
                )
            pos = row[s + "_where"]
            if not any_mask:
                if pos or inside:
                    raise ValueError("An interval witness lacks a width")
                continue
            code = row[s + "_code"]
            x, y = divmod(code, 4)
            left = row[s + "_left"]
            right = 12 - left - y
            if (
                not 0 < code < 16
                or right < 0
                or not any_mask & (1 << code)
                or inside & ~any_mask
            ):
                raise ValueError("Inconsistent witness widths")
            if inside and (min(left, right) < 2 or not inside & (1 << code)):
                raise ValueError("Missing internal witness")
            text = self.train if s == "T" else self.ref.text
            stop = pos + left + x + right
            if not self.within(q, s, pos, stop):
                raise ValueError("Witness outside initially available evidence")
            if (
                0 in text[pos:stop]
                or tuple(text[pos : pos + left]) != words[:left]
                or tuple(text[stop - right : stop]) != words[left + y :]
            ):
                raise ValueError("Mismatched witness at a declared interval")
            if any(
                row["missing"] & (1 << (k - 1)) and not left <= k <= left + y
                for k in range(1, 12)
            ):
                raise ValueError("Missing pair inside invariant flank")
        return (
            not any(self.screen[2 * q.row : 2 * q.row + 2]),
            sum(self.letters[w] for w in words) >= 10,
        )

    def within(self, q: Question, source: str, start: int, stop: int) -> bool:
        """Keep every position inside its own originally exposed portion."""
        a, b = self.available(q, source)
        return a <= start < stop <= b

    def visit(
        self, q: Question, recorded: dict[str, str], before: dict[str, str]
    ) -> None:
        """Check exactly the same starts and selection flags as in the earlier studies."""
        row = {k: int(v) for k, v in recorded.items()}
        if row["number"] != q.n or int(before["number"]) != q.n:
            raise ValueError("Mismatched occurrence tables")
        clear, alphabetic = self.confirm(q, row, before)
        none = not any(int(before[s]) for s in SOURCES)
        page = self.ref.pages[q.row]
        for writer in q.writers:
            needed = self.both.pop((q.n, writer), None)
            if needed is not None:
                missing = row["missing"]
                if needed != ((missing & -missing).bit_length() + 1 if missing else 0):
                    raise ValueError("Different first unavailable pair")
            two = needed is not None
            for area, active in zip(
                AREAS,
                (True, clear, alphabetic, clear and alphabetic),
                strict=True,
            ):
                if active:
                    for sample, use in zip(
                        GROUPS,
                        (True, none, two, two and none),
                        strict=True,
                    ):
                        if use:
                            self.groups[(writer, area, sample)].record(
                                q.n,
                                page,
                                row,
                                report=writer == DEFAULT,
                            )

    def write(self, case: Case, stage: Path) -> None:
        """Check totals against the original single-position and decision controls."""
        if self.both:
            raise ValueError("Missing two-turn examples")
        with (
            (stage / "interval.tsv").open("w", encoding="utf-8", newline="") as out,
            (stage / "interval_widths.tsv").open(
                "w", encoding="utf-8", newline=""
            ) as detail,
        ):
            table = csv.writer(out, delimiter="\t", lineterminator="\n")
            widths = csv.writer(detail, delimiter="\t", lineterminator="\n")
            table.writerow(("writer", "group", "sample", *COLUMNS))
            widths.writerow(("writer", "group", "sample", "X", "Y", "hits", *SOURCES))
            for r in records(case.out / "single.tsv"):
                writer, area = r["writer"], r["group"]
                eligible = writer in {DEFAULT, "combined_column_6"}
                for sample in GROUPS if eligible else GROUPS[:2]:
                    v = self.groups[(writer, area, sample)]
                    table.writerow((writer, area, sample, *v.summary()))
                    if writer == DEFAULT:
                        for key in range(1, 16):
                            counts = (v.widths[(key, k)] for k in ("hits", *SOURCES))
                            widths.writerow(
                                (writer, area, sample, *divmod(key, 4), *counts)
                            )


def check(case: Case, folder: Path) -> None:
    """Compare selected populations with independently defined marginals."""
    fresh = {
        row["writer"]: int(row["new_pair"])
        for row in records(case.out / "absence.tsv")
        if row["h"] == "12"
    }
    two = {
        row["writer"]: int(row["multiple"])
        for row in records(case.out / "required.tsv")
        if row["h"] == "12"
    }
    single = {
        (row["writer"], row["group"]): row for row in records(case.out / "single.tsv")
    }
    for row in records(folder / "interval.tsv"):
        w, area, sample = row["writer"], row["group"], row["sample"]
        prev = single[(w, area)]
        n = int(row["hits"])
        if sample == "all" and n != int(prev["hits"]):
            raise ValueError("New passage count differs")
        if sample == "no_single" and n != int(prev["none"]):
            raise ValueError("Hamming control differs")
        if area == "all":
            if sample == "all" and int(row["new_pair"]) != fresh[w]:
                raise ValueError("New pair count differs")
            if sample == "two_turns" and n != two[w]:
                raise ValueError("Two-turn count differs")
        total = int(row["equal"]) + int(row["changed"])
        if (
            n != int(row["permissive"]) + int(row["none"])
            or int(row["internal"]) + int(row["both_widths"]) != total
            or not int(row["separated"]) <= int(row["none"]) <= n
        ):
            raise ValueError(f"Inconsistent interval totals for {w} on {area} {sample}")


def run(case: Case) -> None:
    """Share only checked intervals and their aggregate counts."""
    with TemporaryDirectory(dir=case.out) as tmp:
        stage = Path(tmp)
        verified = search(case, stage)
        study = Study(case)
        baseline = (r for r in records(case.out / "piece_rows.tsv") if r["h"] == "12")
        for q, record, prior in zip(
            openings(case), records(verified), baseline, strict=True
        ):
            study.visit(q, record, prior)
        study.write(case, stage)
        check(case, stage)
        for path in stage.glob("*.tsv"):
            path.replace(case.out / path.name)


if __name__ == "__main__":
    run(parse(__doc__))

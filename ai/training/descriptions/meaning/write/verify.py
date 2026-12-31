"""Recover issued words directly from the visible questions and the raw donor rows."""

from __future__ import annotations

import argparse
import struct
from collections import Counter
from itertools import zip_longest
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.prepare import DATA
from ai.training.descriptions.meaning.write.effects import records
from ai.training.descriptions.meaning.write.input import output, source

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from ai.training.descriptions.meaning.write.effects import Pair, Trace
    from ai.training.descriptions.meaning.write.score import Words

METHODS = (
    "answers/main",
    "answers/raw",
    "answers/direct",
    "answers/twice",
    "cross/cross",
)
ENTRY = struct.Struct("<16I")
type Lexicon = dict[tuple[str, str], int]
type Text = dict[int, str]


def need(ok: object, reason: str) -> None:
    """Fail even with interpreter assertions disabled."""
    if not ok:
        raise ValueError(reason)


def vocabulary(bank: Path, examples: Path, ratio: int) -> Lexicon:
    """Unpack the inventory independently of the placement reader."""
    packed = (examples / "entries").read_bytes()
    ids = {w for r in ENTRY.iter_unpack(packed) for w in r[:6] if w}
    with (bank / "words").open(encoding="utf-8") as f:
        names = {i: s.rstrip("\n") for i, s in enumerate(f) if i in ids}

    def spelling(code: tuple[int, ...]) -> str:
        return " ".join(names[j] for j in code if j)

    kept: Lexicon = {}
    for row in ENTRY.iter_unpack(packed):
        if not ratio or row[12] * ratio >= row[13] + row[14]:
            pair = spelling(row[:3]), spelling(row[3:6])
            kept[pair] = kept.get(pair, 0) | row[6]
    return kept


def fetch(training: str, side: str, pages: list[int]) -> Text:
    """Read selected raw UTF-8 records without mapping the entire prose corpus."""
    ends = struct.Struct("<QQ")
    kept = {}
    with (
        (DATA / f"{training}.{side}.idx").open("rb") as idx,
        (DATA / f"{training}.{side}.txt").open("rb") as raw,
    ):
        for i in pages:
            idx.seek(i * 8)
            left, right = ends.unpack(idx.read(16))
            raw.seek(left)
            value = raw.read(right - left)
            need(value.endswith(b"\n") and value.count(b"\n") == 1, "Bad donor")
            kept[i] = value.decode().casefold().rstrip("\n")
    return kept


def location(row: Words, part: Words, i: int) -> bool:
    """Check that the claimed interval occurs once, at the reported position."""
    return [j for j in range(len(row)) if row[j : j + len(part)] == part] == [i]


def contact(a: Sequence[str], b: Sequence[str]) -> int:
    """One Start or End contact is possible after matching a whole margin."""
    total = 0
    for x, y in zip(a, b, strict=False):
        if x != y:
            return total
        total += 1
        if total == 8:
            return total
    return total + int(len(a) == len(b))


class Input(NamedTuple):
    """The request as independently supplied to the writer."""

    page: int
    paragraph: Words
    known: Words

    @classmethod
    def parse(cls, line: str) -> Input:
        """Check the explicit visible length."""
        page, cut, paragraph, start = line.removesuffix("\n").split("\t")
        known = tuple(start.casefold().split())
        need(len(known) == int(cut), "Wrong opening")
        return cls(int(page), tuple(paragraph.casefold().split()), known)


class Check(NamedTuple):
    """Independently reconstruct each issue without a reference description."""

    current: Input
    row: Trace
    donor: Pair
    book: Lexicon
    method: str

    def intervals(self) -> tuple[Words, Words, Words, Words]:
        """Recover the two interval pairs and check their prior election."""
        x = self.row["x"]
        y = self.row["y"]
        u = self.row.get("other_x", x)
        v = self.row.get("other_y", y)
        policy = {"answers/direct": 1, "answers/twice": 2}.get(self.method, 4)
        need(bool(self.book[(x, y)] & self.book[(u, v)] & policy), "Not elected")
        left, right, before, after = (tuple(s.split()) for s in (x, y, u, v))
        return left, right, before, after

    def validate(self) -> None:
        """Establish eligibility and contacts from raw text."""
        p = self.current.paragraph
        earlier, brief = (tuple(s.split()) for s in self.donor)
        i, a, b = (int(self.row[k]) for k in ("i", "p", "q"))
        left, right, before, after = self.intervals()
        need(location(p, left, i) and set(p).isdisjoint(right), "Bad visible role")
        need(
            location(earlier, before, a) and set(earlier).isdisjoint(after),
            "Bad source",
        )
        need(location(brief, after, b) and set(brief).isdisjoint(before), "Bad donor")
        prior = contact(p[:i][::-1], earlier[:a][::-1])
        following = contact(p[i + len(left) :], earlier[a + len(before) :])
        need(
            prior + following == int(self.row["agree"])
            and min(prior, following) == int(self.row["both"]),
            "Wrong outside matches",
        )
        if self.method == "cross/cross":
            need(
                min(prior, following) >= 1 and prior + following >= 3,
                "Contacts missing",
            )
            need(
                set(left).isdisjoint(before) and set(right).isdisjoint(after),
                "Overlapping role",
            )

    def offsets(self) -> list[int]:
        """Identify words referring to nearby prose positions."""
        earlier, brief = (tuple(s.split()) for s in self.donor)
        a = int(self.row["p"])
        before = self.intervals()[2]
        marked = []
        for word in brief:
            offset = 0
            if word.isalpha() and earlier.count(word) == 1:
                k = earlier.index(word)
                offset = k - (a if k < a else a + len(before) - 1)
                if abs(offset) > 8:
                    offset = 0
            marked.append(offset)
        return marked

    def render(self) -> Words:
        """Follow each displaced Mass and compare with the recorded moves."""
        self.validate()
        brief = tuple(self.donor[1].split())
        if self.method == "answers/raw":
            return brief
        result = list(brief)
        marked = self.offsets()
        left, right, _, after = self.intervals()
        p = self.current.paragraph
        i, b = int(self.row["i"]), int(self.row["q"])
        for j, offset in enumerate(marked):
            z = (i if offset < 0 else i + len(left) - 1) + offset
            if offset and 0 <= z < len(p) and p[z].isalpha():
                result[j] = p[z]
        if "marks" in self.row:
            marked[b : b + len(after)] = [0] * len(right)
            need(marked == list(map(int, self.row["marks"].split())), "Lost contact")
        if "edits" in self.row:
            edits = sum(1 << j for j, u in enumerate(result) if u != brief[j])
            need(edits == int(self.row["edits"]), "Changed different sites")
        result[b : b + len(after)] = right
        return tuple(result)


def questions(split: str, mode: str, *, pilot: bool) -> Iterator[Input]:
    """Read only the shared visible questions for the given run."""
    with (DATA / "checks" / f"{split}.{mode}.tsv").open(encoding="utf-8") as f:
        for row in f:
            if not pilot or int(row.split("\t", 1)[0]) % 10 == 9:
                yield Input.parse(row)


class Context(NamedTuple):
    """Verify a set of writers using one copy of their donor articles."""

    paragraphs: Text
    descriptions: Text
    book: Lexicon
    unseen: set[str]
    pilot: bool

    def inspect(self, prompt: Input, answer: str, row: Trace, method: str) -> None:
        """Require equal keys, eligible donor, exact opening and exact continuation."""
        donor = int(row["donor"])
        need(
            donor % 5 == 4 and (not self.pilot or donor % 10 == 4), "Wrong donor split"
        )
        source_row = self.paragraphs[donor], self.descriptions[donor]
        result = Check(prompt, row, source_row, self.book, method).render()
        future = tuple(answer.split())
        need(
            prompt.known + future == result,
            f"Issue mismatch for {method} at {prompt.page}",
        )
        unknown = sum(1 << i for i, w in enumerate(result) if w in self.unseen)
        need(unknown == int(row["new"]), "Unknown spelling error")

    def replay(self, folder: Path, mode: str, split: str, method: str) -> None:
        """Check that passes and issues cover the supplied stream in order."""
        postings = records(folder / (method + ".trace"))
        totals: Counter[str] = Counter()
        inputs = questions(split, mode, pilot=self.pilot)
        with (folder / (method + ".tsv")).open(encoding="utf-8") as f:
            for prompt, reply in zip_longest(inputs, f):
                if prompt is None or reply is None:
                    raise ValueError("Wrong number of replies")
                page, cut, status, answer = reply.removesuffix("\n").split("\t")
                need(
                    (prompt.page, len(prompt.known)) == (int(page), int(cut)),
                    "Lost prompt",
                )
                totals[status] += 1
                if status == "pass":
                    need(not answer, "Unexpected reply")
                    continue
                row = next(postings)
                need(
                    status == "end" and (row["page"], row["cut"]) == (page, cut),
                    "Wrong trace",
                )
                self.inspect(prompt, answer, row, method)
        need(next(postings, None) is None, "Extra trace")
        print(
            mode, method, totals["end"], "recovered replies,", totals["pass"], "passes"
        )


def audit(split: str, mode: str, ratio: int, *, pilot: bool) -> None:
    """Read donor ordinals first to keep disk access in increasing order."""
    if pilot and split != "dev":
        raise ValueError("Pilot only on dev")
    examples = output(pilot=pilot)
    dest = examples / (split + "." + mode)
    folder = dest / str(ratio)
    methods = [name for name in METHODS if (folder / (name + ".tsv")).is_file()]
    need(bool(methods), "No issued replies")
    pages = sorted(
        {
            int(r["donor"])
            for name in methods
            for r in records(folder / (name + ".trace"))
        }
    )
    training = "dev" if pilot else "train"
    with (dest / "additional").open(encoding="utf-8") as f:
        extra = {s.rstrip("\n") for s in f}
    study = Context(
        fetch(training, "first", pages),
        fetch(training, "clean", pages),
        vocabulary(source(pilot=pilot), examples, ratio),
        extra,
        pilot,
    )
    for name in methods:
        study.replay(folder, mode, split, name)


def main() -> None:
    """Check issues, without opening any of the hidden short descriptions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("mode", choices=("blank", "prefix"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--ratio", type=int, default=128)
    args = parser.parse_args()
    audit(args.split, args.mode, args.ratio, pilot=args.pilot)


if __name__ == "__main__":
    main()

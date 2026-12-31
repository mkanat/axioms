"""Prepare and score masked, independent readings of the fresh open continuations."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.prompts.audit import DIRECT, bundle
from ai.training.prose.prompts.issue import MAIN
from ai.training.prose.prompts.prepare import natural, other_cases
from ai.training.prose.prompts.source import HERE, key
from ai.training.prose.prompts.stream import WORK, digest
from ai.training.prose.prompts.tables import REPORTS, Table, tsv

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.prompts.audit import Book
    from ai.training.prose.prompts.prepare import TestCase
    from ai.training.prose.prompts.stream import Response, Strings

HORIZONS = (6, 36)
ALTER = ("combined", "word_combined")
ALTERNATES = tuple(
    f"{k}/{m}" for k in ("alone", "shuffled", "elsewhere") for m in ALTER
)
METHODS = (
    *MAIN,
    "whole_each",
    "column_six",
    "copy_last",
    "author",
    "displaced",
    *ALTERNATES,
)
READERS = range(40)
FOLDER = WORK / "reading"
VERDICTS = HERE / "judgments" / "reading"
END = {"End": "END", "limit": "MORE", "abstain": "BREAK"}


class View(NamedTuple):
    """Identical displayed continuations share verdicts for the same opening."""

    case: TestCase
    reply: Response
    sources: Strings
    borrowed: str

    def code(self) -> str:
        """Use neither provenance nor labels for the opaque case identifier."""
        return key(self.case.text.code(), *self.reply.fields())

    def fields(self) -> Strings:
        """Reproduce only the text a reader will see."""
        q = self.case.text
        return *q.earlier, q.prompt, " ".join(self.reply.words), END[self.reply.stop]

    def uses(self) -> set[str]:
        """Keep displaced authors out of their own unrelated packets."""
        return {x for x in (self.case.family, self.borrowed) if x}


def views(book: Book, horizon: int) -> list[View]:
    """Deduplicate before assignment. A new window gets new readers."""
    table = {}
    altered: dict[str, dict[str, Response]] = defaultdict(dict)
    for q in natural():
        if q.text.track == "free":
            table[q.family] = q
        elif q.text.track == "control":
            for m in ALTER:
                altered[q.family][q.tag + "/" + m] = book[q.text.code()][m]
    outside = other_cases()
    result = []
    for family, q in table.items():
        donor = outside[family].key
        replies = {
            **book[q.text.code()],
            **altered[family],
            "author": q.expected,
            "displaced": table[donor].expected,
        }
        unique: dict[Response, list[str]] = defaultdict(list)
        for name in METHODS:
            unique[replies[name].first(horizon)].append(name)
        for reply, names in unique.items():
            borrowed = any(
                n == "displaced" or n.startswith("elsewhere/") for n in names
            )
            result.append(View(q, reply, tuple(names), donor if borrowed else ""))
    return result


def assign(options: list[View], horizon: int) -> list[list[View]]:
    """Give every nonempty display two fresh readers without within-reader repeats."""
    packets: list[list[View]] = [[] for _ in READERS]
    used: list[set[str]] = [set() for _ in READERS]
    order = sorted(
        options, key=lambda v: (-len(v.uses()), key("choice", horizon, v.code()))
    )
    for v in order:
        if not v.reply.words:
            continue
        families = v.uses()
        label = v.code()
        ok = [i for i in READERS if not families & used[i]]
        if len(ok) < 2:
            raise ValueError("Insufficient packet capacity")
        for j in sorted(
            ok, key=lambda i, c=label: (len(packets[i]), key("who", horizon, c, i))
        )[:2]:
            packets[j].append(v)
            used[j] |= families
    for j, p in enumerate(packets):
        p.sort(key=lambda v, k=j: key("item", horizon, k, v.code()))
    return packets


def packet(p: list[View]) -> str:
    """No earlier method predictions, expected labels or alternatives are displayed."""
    return "".join("\t".join((str(i), *v.fields())) + "\n" for i, v in enumerate(p, 1))


def bind(folder: Path, verdicts: Path, *, create: bool = False) -> None:
    """Prevent reuse of verdicts from a reordered packet or changed rubric."""
    receipt = verdicts / "receipt.json"
    record = {
        "rubric": digest(HERE / "protocol" / "reading.md"),
        "answers": digest(DIRECT / "seal.json"),
    }
    for h in HORIZONS:
        record[str(h)] = digest(folder / f"{h}.index")
    if create and not receipt.exists():
        receipt.write_text(
            json.dumps(record, sort_keys=True, indent=2) + "\n", encoding="utf-8"
        )
    if json.loads(receipt.read_text(encoding="utf-8")) != record:
        raise ValueError("Reader materials have changed")


def packets(book: Book, folder: Path = FOLDER, verdicts: Path = VERDICTS) -> None:
    """Reproduce the original display from the sealed open ledger."""
    folder.mkdir(parents=True, exist_ok=True)
    for h in HORIZONS:
        indexes = []
        for j, p in enumerate(assign(views(book, h), h)):
            dest = folder / f"{h}-{j}.tsv"
            dest.write_text(packet(p), encoding="utf-8")
            indexes.append((dest.name, len(p), digest(dest)))
        tsv(folder / f"{h}.index", ("packet", "n", "sha256"), indexes)
        print(
            h,
            "positions",
            sum(row[1] for row in indexes),
            "readings",
            digest(folder / f"{h}.index"),
        )
    bind(folder, verdicts, create=True)


def decisions(
    horizon: int, idx: int, p: list[View], folder: Path = VERDICTS
) -> Iterator[tuple[str, str]]:
    """Reject malformed or incomplete verdict packets."""
    words = (folder / f"{horizon}-{idx}.txt").read_text(encoding="utf-8").split()
    for v, digits in zip(p, words, strict=True):
        if len(digits) != 3 or set(digits) - set("012"):
            raise ValueError((horizon, idx, digits))
        yield v.code(), digits


class Grade(NamedTuple):
    """Keep distinguishable verdicts and any absence of displayed words."""

    item: View
    left: str
    right: str

    def strict(self) -> bool:
        """All three aspects earn full credit from both readers."""
        return self.left == self.right == "222"

    def content(self) -> bool:
        """Both readers found specific, fitting content."""
        return self.left[2] == self.right[2] == "2"

    def grammar(self) -> bool:
        """Both found a natural continuation throughout."""
        return self.left[1] == self.right[1] == "2"

    def join(self) -> bool:
        """Both found a natural initial join."""
        return self.left[0] == self.right[0] == "2"

    def possible(self) -> bool:
        """Both readers allowed every aspect at least one point."""
        return "0" not in self.left + self.right

    def sustained(self) -> bool:
        """Require all requested positions and the strict reading."""
        return self.item.reply.stop == "limit" and self.strict()


def grades(book: Book, h: int, folder: Path = VERDICTS) -> Iterator[Grade]:
    """Empty replies are listed with mechanical misses and marked unread."""
    all_views = views(book, h)
    votes: dict[str, list[str]] = defaultdict(list)
    indexes = (FOLDER / f"{h}.index").read_text(encoding="utf-8").splitlines()[1:]
    for i, (p, row) in enumerate(zip(assign(all_views, h), indexes, strict=True)):
        source = FOLDER / f"{h}-{i}.tsv"
        if row.split("\t") != [
            source.name,
            str(len(p)),
            digest(source),
        ] or source.read_text(encoding="utf-8") != packet(p):
            raise ValueError("Packet order or wording changed")
        for code, mark in decisions(h, i, p, folder):
            votes[code].append(mark)
    for v in all_views:
        marks = votes[v.code()]
        if not v.reply.words:
            if marks:
                raise ValueError("Spurious vote")
            marks = ["000", "000"]
        x, y = marks
        yield Grade(v, x, y)


def measure(book: Book, dest: Path = REPORTS, folder: Path = VERDICTS) -> None:
    """Read existing verdicts without revising any text, grouping by original prompt."""
    bind(FOLDER, folder)
    scores = Table("window", "method", "scope")
    agreement = Table("window", "part")
    pairs = Table("window", "method", "comparator", "scope")
    listing = []
    for h in HORIZONS:
        window = str(h)
        examples: dict[str, dict[str, Grade]] = defaultdict(dict)
        for grade in grades(book, h, folder):
            v, x, y = grade
            f = v.case.family
            shown = bool(v.reply.words)
            if shown:
                for i, part in enumerate(("join", "grammar", "content")):
                    a, b = int(x[i]), int(y[i])
                    agreement.add(
                        (window, part),
                        n=1,
                        equal=a == b,
                        extreme=abs(a - b) == 2,
                        both_full=a == b == 2,
                        both_zero=a == b == 0,
                    )
                agreement.add(
                    (window, "all"),
                    n=1,
                    equal=x == y,
                    extreme=any(
                        abs(int(a) - int(b)) == 2 for a, b in zip(x, y, strict=True)
                    ),
                    both_full=grade.strict(),
                    both_zero=x == y == "000",
                )
            listing.append(
                (
                    window,
                    f,
                    ",".join(v.sources),
                    len(v.reply.words),
                    v.reply.stop,
                    x if shown else "-",
                    y if shown else "-",
                )
            )
            for m in v.sources:
                examples[f][m] = grade
                extent = "long" if int(f.rsplit("-", 1)[1]) <= 9 else "short"
                for group in ("all", extent, f.rsplit("-", 1)[0]):
                    scores.add(
                        (window, m, group),
                        n=1,
                        displayed=shown,
                        at_limit=v.reply.stop == "limit",
                        both_join=grade.join(),
                        both_grammar=grade.grammar(),
                        both_content=grade.content(),
                        content_and_join=grade.content() and grade.join(),
                        both_all=grade.strict(),
                        both_possible=grade.possible(),
                        either_full="222" in {x, y},
                        read_full=(x == "222") + (y == "222"),
                        all_unbroken=grade.strict() and v.reply.stop != "abstain",
                        all_at_limit=grade.strict() and v.reply.stop == "limit",
                    )
        for table in examples.values():
            if set(table) != set(METHODS):
                raise ValueError("Missing method")
            for m in ALTER:
                y = table[m]
                for j in METHODS:
                    if m == j:
                        continue
                    x = table[j]
                    paired(pairs, (window, m, j), x, y)
    scores.save(dest, "readings")
    agreement.save(dest, "agreement")
    pairs.save(dest, "reading_pairs")
    tsv(
        dest / "verdicts.tsv",
        ("window", "family", "methods", "length", "stop", "reader1", "reader2"),
        listing,
    )


def paired(pairs: Table, names: Strings, x: Grade, y: Grade) -> None:
    """Use the same passage for each paired assessment of a complete window."""
    extent = "long" if int(y.item.case.family.rsplit("-", 1)[1]) <= 9 else "short"
    for group in ("all", extent):
        pairs.add(
            (*names, group),
            n=1,
            changed=y.item.reply != x.item.reply,
            gain=y.strict() and not x.strict(),
            loss=x.strict() and not y.strict(),
            full_gain=y.sustained() and not x.sustained(),
            full_loss=x.sustained() and not y.sustained(),
            gram_gain=y.grammar() and not x.grammar(),
            gram_loss=x.grammar() and not y.grammar(),
            content_gain=y.content() and not x.content(),
            content_loss=x.content() and not y.content(),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packets", action="store_true")
    branch = parser.parse_args()
    runs = bundle().book("free", "control")
    if branch.packets:
        VERDICTS.mkdir(exist_ok=True, parents=True)
        packets(runs)
    else:
        measure(runs)

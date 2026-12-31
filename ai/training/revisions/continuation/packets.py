"""Draw independent reading items from frozen drafts before reading outcomes."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.continuation.novel import DRAFT, SCREEN, draft_text
from ai.training.revisions.continuation.prepare import ROOT
from ai.training.revisions.continuation.tables import Names, Written

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.continuation.tables import Words

SIZE = 16
WIDTH = 18
END = "⟦END⟧"
MAIN = ("straight", "join", "literal")
CHECKS = ("author_base", "author_marked")


class Prompt(NamedTuple):
    """One known page, visible prefix and two generated choices only."""

    page: int
    revision: int
    n: int
    row: int
    cut: int
    category: str
    base: Words
    marked: Words

    def rank(self, task: str) -> bytes:
        """Use a different stable page order for each draw."""
        return sha256(f"continuation/{task}/{self.page}".encode("ascii")).digest()


class Screen:
    """Read the issued sixes, their exposure and the two generated continuations."""

    def __init__(self, folder: Path, book: Written) -> None:
        """Do not inspect any author continuation to establish eligibility."""
        self.book = book
        self.folder = folder
        self.labels = (folder / "labels").read_text(encoding="ascii").splitlines()
        self.counts: Counter[str] = Counter()
        self.fresh = {
            n
            for n, train, old, prefix, _ in SCREEN.iter_unpack(
                mapped(folder / "written" / "issued6")
            )
            if not (train or old or prefix)
        }

    def kind(self, n: int) -> str:
        """Identify three mutually exclusive ballot outcomes."""
        before = self.book.record(n).before
        if before == 0:
            return "straight"
        if before == 6:
            return "literal"
        return "join" if n in self.fresh else "other"

    def eligible(self) -> Iterator[Prompt]:
        """Allow at most one question per article."""
        seen: set[int] = set()
        for packet in DRAFT.iter_unpack(mapped(self.folder / "written" / "drafts")):
            n, flags = packet[:2]
            if not flags & 8:
                continue
            self.counts["switch"] += 1
            row, cut = self.book.locate(n)
            if cut > 90 or len(self.book.old.row(row)) > 120:
                continue
            self.counts["lengths"] += 1
            if packet[3 + 38] > 1 or packet[3 + 38 * 3] > 1:
                raise ValueError("Unexpected abstention in a displayed control")
            a, b = draft_text(packet, 1), draft_text(packet, 3)
            if min(len(a), len(b)) < 6:
                continue
            if a[:6] == b[:6]:
                raise ValueError("Identical opening at a declared switch")
            page, rev, _, _ = map(int, self.labels[row].split())
            if page in seen:
                raise ValueError("Repeated switch on one page")
            seen.add(page)
            category = self.kind(n)
            self.counts["eligible"] += 1
            self.counts[category] += 1
            yield Prompt(page, rev, n, row, cut, category, a, b)

    def select(self) -> dict[str, list[Prompt]]:
        """Commit the three samples and calibration sources before answer lookup."""
        candidates = list(self.eligible())
        groups: dict[str, list[Prompt]] = {}
        for category in MAIN:
            group = [p for p in candidates if p.category == category]
            groups[category] = sorted(group, key=lambda p: p.rank("study"))[:SIZE]
        used = {p.page for v in groups.values() for p in v}
        check = sorted(
            (p for p in candidates if p.page not in used),
            key=lambda p: p.rank("calibrate"),
        )[:SIZE]
        for k, group in enumerate(CHECKS):
            groups[group] = check[k::2]
        return groups


class Item(NamedTuple):
    """The comparison includes the actual author only in calibration trials."""

    prompt: Prompt
    group: str
    first: str
    old: str
    visible: str
    principal: str
    control: str
    actual: str
    six: str

    def side(self, reader: int) -> str:
        """Readers get precisely opposite choice orders."""
        if reader == 1:
            return self.first
        return "B" if self.first == "A" else "A"

    def show(self, number: int, reader: int) -> str:
        """Keep the response method and source address concealed."""
        a, b = self.principal, self.control
        if self.side(reader) == "B":
            a, b = b, a
        return f"{number}\t{self.old}\t{self.visible}\t{a}\t{b}\n"


def match(p: Prompt, actual: Words, width: int) -> str:
    """Identify whether a writer matched the reference through a given width."""
    if p.base[:width] == actual[:width]:
        return "base"
    if p.marked[:width] == actual[:width]:
        return "marked"
    return "neither"


def render(names: Names, words: Words) -> str:
    """Use the same End and truncation conventions for all sources."""
    return names.show(words[:WIDTH]) + (" " + END if len(words) < WIDTH else "")


def disclose(book: Written, names: Names, p: Prompt, group: str, side: str) -> Item:
    """Recover the original words only after the draw and control assignment."""
    old = names.show(book.old.row(p.row))
    now = book.current.row(p.row)
    visible = names.show(now[: p.cut])
    actual = now[p.cut :]
    a = actual if group in CHECKS else p.marked
    b = p.marked if group == "author_marked" else p.base
    return Item(
        p,
        group,
        side,
        old,
        visible,
        render(names, a).strip(),
        render(names, b).strip(),
        match(p, actual, WIDTH),
        match(p, actual, 6),
    )


def assemble(
    book: Written, names: Names, groups: dict[str, list[Prompt]]
) -> list[Item]:
    """Balance presentation separately within each reader and type."""
    items = []
    for group, rows in groups.items():
        for j, p in enumerate(sorted(rows, key=lambda p: p.rank("direction"))):
            side = "A" if j < len(rows) // 2 else "B"
            items.append(disclose(book, names, p, group, side))
    return items


def save(folder: Path, items: list[Item], counts: Counter[str]) -> None:
    """Write two masked packets and a separate key with provenance."""
    dest = folder / "blind"
    dest.mkdir(exist_ok=True)
    if any((dest / str(i) / "answers.tsv").exists() for i in (1, 2)):
        raise FileExistsError("Existing reader answers are bound to this draw")
    order: dict[int, list[int]] = defaultdict(list)
    for reader in (1, 2):
        work = dest / str(reader)
        work.mkdir(exist_ok=True)
        data = ["item\told\tvisible\tA\tB\n"]
        rows = sorted(items, key=lambda t: t.prompt.rank(f"reader{reader}"))
        for i, t in enumerate(rows, 1):
            order[t.prompt.page].append(i)
            data.append(t.show(i, reader))
        raw = "".join(data).encode("utf-8")
        (work / "input.tsv").write_bytes(raw)
        (dest / f"reader{reader}.sha256").write_text(
            sha256(raw).hexdigest() + "\n", encoding="ascii"
        )
    with (dest / "key.tsv").open("w", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "page",
                "revision",
                "cut",
                "group",
                "category",
                "reader1",
                "reader2",
                "first",
                "actual18",
                "actual6",
                "equal",
            ]
        )
        for t in items:
            p = t.prompt
            writer.writerow(
                [
                    p.page,
                    p.revision,
                    p.cut,
                    t.group,
                    p.category,
                    *order[p.page],
                    t.first,
                    t.actual,
                    t.six,
                    int(t.principal == t.control),
                ]
            )
    (dest / "key.sha256").write_text(
        sha256((dest / "key.tsv").read_bytes()).hexdigest() + "\n", encoding="ascii"
    )
    (dest / "counts.tsv").write_text(
        "scope\tn\n" + "".join(f"{k}\t{v}\n" for k, v in sorted(counts.items())),
        encoding="ascii",
    )


def draw(folder: Path) -> None:
    """Select eligible drafts before opening the calibration observations."""
    book = Written(folder)
    screen = Screen(folder, book)
    groups = screen.select()
    items = assemble(book, Names(folder), groups)
    save(folder, items, screen.counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("dev", "test", "pilot"), default="dev")
    split = parser.parse_args().split
    draw(ROOT / ("pilot/dev" if split == "pilot" else split))

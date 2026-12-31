"""Show one completed experiment with source positions and revision credits."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.history.audit import data
from ai.training.prose.history.columns import EXCHANGES, METHODS
from ai.training.prose.history.extras import ELECTED, LABELS
from ai.training.prose.history.live import FALLBACK, SIX_FALLBACK
from ai.training.prose.history.run import workspace
from ai.training.prose.prepare import DATA, TRAIN

if TYPE_CHECKING:
    from pathlib import Path

PIVOTS = ("T-E", "T-P", "T-J", "T-S", "T-U", "E-T", "P-T", "J-T")
SLOTS = ("E-slot", "P-slot", "J-slot")
LINKS = {
    "E.phrase": 0,
    "J.phrase": 2,
    "E.rare": 8,
    "J.rare": 10,
    "J-phrase": 14,
    "E-top": 15,
    "E-rare": 15,
}
END = "⟨End⟩"


class Text(NamedTuple):
    """Open, attributed paragraph rows and their absolute coordinates."""

    corpus: Paragraphs
    starts: memoryview[int]

    def words(self, pos: int, name: str, width: int, count: int = 6) -> list[str]:
        """Show the original left Collection and its continuation, case folded."""
        if not pos:
            print(name, "abstention")
            return []
        row = bisect_right(self.starts, pos) - 1
        page = self.corpus.by_row(row)
        words = self.corpus.text(row).casefold().split()
        end = pos - self.starts[row] + 1
        if not 1 <= end <= len(words):
            raise ValueError("Witness is outside the row")
        before = words[max(0, end - width) : end]
        after = [*words[end : end + count], END][:count]
        print(name, self.corpus.split, "row", row, "visible", end)
        print(*before, "|", *after)
        print(page.title, page.url, page.revision_url)
        return after

    def origin(self, n: int) -> int:
        """Recover an absolute held-out position from a shared request ID."""
        if not 0 <= n < self.starts[-1] - 2 - len(self.corpus):
            raise ValueError("Unknown request")
        lo, hi = 0, len(self.corpus)
        while lo + 1 < hi:
            r = (lo + hi) // 2
            if self.starts[r] - r - 2 <= n:
                lo = r
            else:
                hi = r
        return n + lo + 2


def record(path: Path, n: int, size: int, arm: int) -> tuple[int, ...]:
    """Read one sparse binary decision and require an actual witness."""
    table = data(path)
    numbers = table[::size]
    for i in range(bisect_left(numbers, n), bisect_right(numbers, n)):
        values = tuple(table[i * size : (i + 1) * size])
        label = values[3] & 255 if size == 4 else values[1]
        if label == arm:
            return values
    raise ValueError("The requested intervention was inactive here")


class Example(NamedTuple):
    """A reply and the selected opening from the independent writer ledgers."""

    current: Text
    train: Text
    split: str
    n: int

    def local(self, which: str) -> Path:
        """Resolve a saved experiment on this partition."""
        return workspace(pilot=False) / f"{self.split}.{which}"

    def literal(self, *, whole: bool) -> list[str]:
        """Read a one-occurrence training proposal for a second pass."""
        table = data(DATA / "literal" / f"{self.split}.one")
        i = 8 * self.n
        return self.train.words(
            table[i + (3 if whole else 5)], "Training", min(8, table[i])
        )

    def direct(self, *, whole: bool) -> list[str]:
        """Show the exchange ballot and any distinct replacement donor."""
        name = SIX_FALLBACK if whole else FALLBACK
        table = data(DATA / "literal" / f"{self.split}.{name}")
        changes = data(self.local("sixchange" if whole else "change"))[::7]
        index = bisect_left(changes, self.n)
        i = 8 * self.n
        old = self.train.words(
            table[i + (3 if whole else 5)], "Training", min(8, table[i])
        )
        if index == len(changes) or changes[index] != self.n:
            return old
        local = data(self.local("local"))
        j = 44 * self.n + 16
        return self.current.words(
            local[j + (3 if whole else 5)], "Article", min(8, local[j])
        )

    def pivot(self, name: str) -> list[str]:
        """Recover both sources of a changed origin."""
        arm = PIVOTS.index(name)
        _, _, p, width, j, *_ = record(self.local("pivots"), self.n, 8, arm)
        if name.startswith("T-"):
            opening = self.literal(whole=False)
            end = self.current.words(p, "Article", width, 6 - j)
        else:
            i = self.n * 44 + (arm - 5) * 8
            table = data(self.local("local"))
            opening = self.current.words(table[i + 5], "Article", min(8, table[i]))
            end = self.train.words(p, "Training", width, 6 - j)
        print("Keep", j, "positions and align the last", width)
        return (opening[:j] + end)[:6]

    def secondary(self, name: str) -> list[str]:
        """Recover a local replacement or a restricted training proposal."""
        if name in LABELS:
            changes = data(self.local(name))[::7]
            index = bisect_left(changes, self.n)
            if index == len(changes) or changes[index] != self.n:
                raise ValueError("No changed answer at this opening")
            if name.endswith("-rest"):
                name = name[0] + "-slot"
        answer = self.literal(whole=False)
        if name == ELECTED:
            return self.placement(answer)
        if name in EXCHANGES:
            return self.ballot(name)
        if name in SLOTS:
            _, _, k, p, left, right, *_ = record(
                self.local("slots"), self.n, 11, SLOTS.index(name)
            )
            donor = self.current.words(p - 1, "Article", min(8, left), 1 + right)
            print(
                "Replace position",
                k + 1,
                "with",
                donor[0],
                "using",
                left,
                "left and",
                right,
                "right",
            )
            answer[k] = donor[0]
            return answer
        _, p, counts, _ = record(self.local("filters"), self.n, 4, LINKS[name])
        print("Retained", counts & 65535, "training witnesses")
        if name in {"E-rare", "E-top"}:
            self.clue(p)
        return self.train.words(p, "Selected training row", 3)

    def placement(self, opening: list[str]) -> list[str]:
        """Recover the elected proposal, then show its new article position."""
        _, _, k, donor, left, right, _ = record(self.local("roles"), self.n, 7, 12)
        numbers = data(self.local("J-full"))[::7]
        j = bisect_left(numbers, self.n)
        if j < len(numbers) and numbers[j] == self.n:
            opening = self.ballot("J-full")
        article = self.current.words(donor - 1, "Article", min(8, left), 1 + right)
        print("Replace marked position", k + 1, "with", article[0])
        opening[k] = article[0]
        return opening

    def ballot(self, name: str) -> list[str]:
        """Show the elected training witness and the first disputed column."""
        entries = data(self.local("ties"))
        numbers = entries[::4]
        method = 1 << METHODS.index(EXCHANGES[name])
        for j in range(bisect_left(numbers, self.n), bisect_right(numbers, self.n)):
            p, low, high = entries[j * 4 + 1 : j * 4 + 4]
            if (low | (high << 32)) & method:
                marked = data(DATA / "literal" / f"{self.split}.one")
                width, sites, _, _, _, original, *_ = marked[
                    8 * self.n : 8 * self.n + 8
                ]
                words = data(TRAIN / "text")
                first = next(
                    k for k in range(1, 7) if words[p + k] != words[original + k]
                )
                print(
                    "First different position",
                    first,
                    "among",
                    sites,
                    "training witnesses",
                )
                return self.train.words(p, "Elected training row", min(width, 8))
        raise ValueError("No recorded tied-column change")

    def history(self) -> range:
        """Locate every earlier paragraph in the current article."""
        pages = data(DATA / self.split / "pages")
        starts = self.current.starts
        r = bisect_right(starts, self.current.origin(self.n)) - 1
        first = starts[bisect_left(pages, pages[r])]
        return range(first, starts[r])

    def clue(self, p: int) -> None:
        """Attribute the first qualifying uncommon alignment in a chosen row."""
        text = data(TRAIN / "text")
        counts = data(TRAIN / "counts")
        held = DATA / self.split
        letters = (held / "letters").read_bytes()
        words = data(held / "text")
        for i in range(1, 7):
            x = text[p + i]
            if not x:
                break
            if letters[x] and counts[x + 1] - counts[x] < 4096:
                for q in self.history():
                    if words[q] == x:
                        print("Earlier article Mass at proposed position", i)
                        self.current.words(q, "Clue", 4, 0)
                        return
        raise ValueError("Missing clue")

    def matched(self) -> list[str]:
        """Show both training rows for a first matched pair with an E clue."""
        records = data(self.local("clues"))
        j = 5 * bisect_left(records[::5], self.n)
        if j >= len(records) or records[j] != self.n:
            raise ValueError("No qualifying matched pair")
        a, b, mask, control = records[j + 1 : j + 5]
        k = (control >> 16) & 255
        if (control >> 24) & 3 != 3:
            raise ValueError("No distinguishing E clue on the first pair")
        if mask & (64 << k):
            a, b = b, a
        text, counts = data(TRAIN / "text"), data(TRAIN / "counts")
        words = data(DATA / self.split / "text")
        p = next(i for i in self.history() if words[i] == text[a + k + 1])
        print("Earlier Mass at proposed position", k + 1)
        self.current.words(p, "Clue", 4, 0)
        for x, label in ((b, "Alternative"), (a, "Selected")):
            one = text[x + 1]
            later = text[x + k + 1]
            print(
                label,
                "first count",
                counts[one + 1] - counts[one],
                "later count",
                counts[later + 1] - counts[later],
            )
        width = data(DATA / "literal" / f"{self.split}.one")[8 * self.n]
        self.train.words(b, "Alternative", min(width, 8))
        return self.train.words(a, "Selected", min(width, 8))

    def show(self, method: str) -> None:
        """Display a scored request separately from generation."""
        print(
            "English Wikipedia contributors under CC BY-SA 4.0, tokenized and case folded"
        )
        print("https://creativecommons.org/licenses/by-sa/4.0/")
        expected = self.current.words(self.current.origin(self.n), "Reference", 10)
        if method in {"column", "whole"}:
            answer = self.direct(whole=method == "whole")
        elif method == "E-clue":
            answer = self.matched()
        elif method in PIVOTS:
            answer = self.pivot(method)
        else:
            answer = self.secondary(method)
        print(method, *answer)
        print("First position", expected[:1] == answer[:1])
        print("Full match", expected == answer)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("number", type=int)
    parser.add_argument(
        "--method",
        choices=[
            "column",
            "whole",
            *PIVOTS[:3],
            *PIVOTS[5:],
            *SLOTS,
            "E-rest",
            "J-rest",
            ELECTED,
            "E-clue",
            *LINKS,
            *EXCHANGES,
        ],
        default="column",
    )
    args = parser.parse_args()
    with Paragraphs(args.split) as opened, Paragraphs("train") as older:
        current = Text(opened, data(DATA / args.split / "starts"))
        training = Text(older, data(TRAIN / "starts"))
        Example(current, training, args.split, args.number).show(args.method)

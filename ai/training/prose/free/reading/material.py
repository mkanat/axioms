"""Recover matched article openings, replies and paired observations after writing."""

from __future__ import annotations

from bisect import bisect_left
from hashlib import file_digest
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.free.sample import CHOICE
from ai.training.prose.returns.fixed.run import RESULT

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.sample import Opening

type Words = tuple[int, ...]
FIRST = 160
LAST = 608
WIDTH = FIRST + LAST
LIMIT = 36
SHORT = 6
OMITTED = -1


class Answer(NamedTuple):
    """Real words before End, abstention or the observation limit."""

    words: Words
    stop: str

    def at(self, window: int) -> Answer:
        """Count End or abstention as a position in its own right."""
        if len(self.words) < window:
            return self
        return Answer(self.words[:window], "limit")

    def parse_check(self) -> None:
        """Detect truncated or malformed output ledgers."""
        n = len(self.words)
        if (
            self.stop not in {"End", "abstain", "limit"}
            or n > LIMIT
            or (n == LIMIT) != (self.stop == "limit")
            or any(i <= 0 for i in self.words)
        ):
            raise ValueError(("Invalid answer", self))


class Placement(NamedTuple):
    """Earlier and later addresses, each relative to its own display."""

    earlier: int
    later: int
    replacement: Words
    unique: bool

    def change(self, words: Words, at: int) -> Words:
        """Replace exactly one occurrence, preserving length."""
        end = at + len(self.replacement)
        if at < 0 or end > len(words):
            raise ValueError("Missing substitution site")
        return words[:at] + self.replacement + words[end:]

    def opening(self, given: Words) -> Words:
        """Replace the earlier occupant."""
        return self.change(given, self.earlier)

    def proposal(self, answer: Answer) -> Answer:
        """Replace the later occupant."""
        return Answer(self.change(answer.words, self.later), answer.stop)


def address(length: int, offset: int, width: int) -> int | None:
    """Map a span of the full text to an intact displayed span or reject it."""
    if min(width, length) < 1 or offset < 0 or offset + width > length:
        raise ValueError("Span outside opening")
    if length <= WIDTH or offset + width <= FIRST:
        return offset
    if offset < length - LAST:
        return None
    return offset + WIDTH + 1 - length


class Vocabulary:
    """Use only the published spelling files and existing byte offsets."""

    def __init__(self, base: Path, split: str) -> None:
        """Open the same training word index the writers accessed."""
        words = base / "links" / "index" / "words"
        with words.open("rb") as stream:
            digest = file_digest(stream, "sha256").hexdigest()
        prose = base / "prose"
        self.known = (prose / "train" / "letters").stat().st_size
        table = mapped(prose / "live" / f"{digest}.names")
        self.starts = memoryview(table).cast("I")[: self.known + 1]
        self.words = mapped(words)
        if self.starts[-1] != len(self.words):
            raise ValueError("Incorrect spelling index")
        self.new = (prose / split / "new").read_text(encoding="utf-8").splitlines()

    def spell(self, w: int) -> str:
        """Display supplied paragraph boundaries and reader omissions explicitly."""
        if w == OMITTED:
            return "[omitted]"
        if not w:
            return "[¶]"
        if w >= self.known:
            return self.new[w - self.known]
        start, end = self.starts[w], self.starts[w + 1]
        return self.words[start : end - 1].decode("utf-8")

    def show(self, words: Words) -> str:
        """Preserve all displayed positions with a single space between them."""
        text = " ".join(map(self.spell, words))
        if "\t" in text or "\n" in text or "\r" in text:
            raise ValueError("Unexpected whitespace")
        return text


class Corpus:
    """Look up the exact displayed article opening and the author's continuation."""

    def __init__(self, base: Path, split: str) -> None:
        """Open the existing question, reply, exposure and origin tables."""
        prose = base / "prose"
        given = prose / split
        self.words = memoryview(mapped(given / "text")).cast("I")
        self.starts = memoryview(mapped(given / "starts")).cast("I")
        self.pages = memoryview(mapped(given / "pages")).cast("I")
        self.alpha = memoryview(mapped(given / "letters"))
        self.overlap = memoryview(mapped(prose / "overlap" / f"{split}.rows")).cast("I")
        self.training = memoryview(mapped(base / "links" / "index" / "text")).cast("I")
        self.returns = mapped(prose / "returns" / f"{split}.one.all")
        self.decisions = mapped(prose / "combined" / f"{split}.six.decisions")
        if len(self.returns) % RESULT.size or len(self.overlap) != len(self.pages) * 2:
            raise ValueError("Misaligned common tables")

    def cut(self, q: Opening) -> int:
        """Check the address against the shared request numbering."""
        at = self.starts[q.row] + q.cut
        if (
            q.page != self.pages[q.row]
            or q.n != at - q.row - 3
            or q.cut < 1
            or at >= self.starts[q.row + 1]
        ):
            raise ValueError(("Invalid cut", q))
        return at

    def author(self, q: Opening) -> Answer:
        """Count the next positions up to the same limit, including a possible End."""
        start = self.cut(q)
        end = self.starts[q.row + 1] - 1
        result = tuple(self.words[start : min(start + LIMIT, end)])
        return Answer(result, "End" if len(result) < LIMIT else "limit")

    def suffix(self, q: Opening) -> Words:
        """Use only the last six positions in the current paragraph for matching."""
        end = self.cut(q)
        return tuple(self.words[end - min(q.cut, SHORT) : end])

    def clean(self, q: Opening) -> bool:
        """Check the absence of an exact or length-32 training match for this row."""
        return not any(self.overlap[2 * q.row : 2 * q.row + 2])

    def start(self, q: Opening) -> int:
        """Find the beginning of this article."""
        return self.starts[bisect_left(self.pages, q.page)]

    def opening(self, q: Opening) -> Words:
        """Show the full prompt where possible and mark any omission."""
        start, end = self.start(q), self.cut(q)
        if end - start <= WIDTH:
            return tuple(self.words[start:end])
        head = tuple(self.words[start : start + FIRST])
        tail = tuple(self.words[end - LAST : end])
        return (*head, OMITTED, *tail)

    def ballot(self, n: int, answer: Answer) -> Words:
        """Find the original paired observation and verify use of its whole answer."""
        if self.decisions[n] != CHOICE:
            raise ValueError(("Missing move decision", n))
        sites = range(len(self.returns) // RESULT.size)

        def number(i: int) -> int:
            return int(RESULT.unpack_from(self.returns, i * RESULT.size)[0])

        i = bisect_left(sites, n, key=number)
        fields = RESULT.unpack_from(self.returns, i * RESULT.size)
        written = answer.words[:SHORT]
        expected = written + (0,) * (SHORT - len(written))
        if fields[0] != n or not fields[12] & 1 or fields[13:19] != expected:
            raise ValueError(("Inconsistent move", n))
        return fields

    def placement(self, q: Opening, answer: Answer) -> Placement | None:
        """Keep fully visible equal-width moves with two distinct letter strings."""
        _, p, x, y, _, _, w, v, h, *_ = self.ballot(q.n, answer)
        if w != v or h + w > SHORT:
            return None
        start = self.start(q)
        position = self.starts[q.row] + x
        offset = address(self.cut(q) - start, position - start, w)
        if offset is None:
            return None
        first = tuple(self.words[position : position + w])
        second = tuple(self.training[y : y + w])
        if first == second or not all(self.alpha[m] for m in (*first, *second)):
            return None
        if (
            first != self.opening(q)[offset : offset + w]
            or first != answer.words[h : h + w]
            or second != tuple(self.training[p + 1 + h : p + 1 + h + w])
        ):
            raise ValueError(("Misplaced return", q))
        unique = all(
            j == position or tuple(self.words[j : j + w]) not in {first, second}
            for j in range(start, self.cut(q) - w + 1)
        )
        return Placement(offset, h, second, unique)

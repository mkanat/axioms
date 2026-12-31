"""Look up arbitrary prompt spellings without loading a Python string per training word."""

from __future__ import annotations

from array import array
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
from zlib import crc32

from ai.training.corpus.articles.lookup import mapped
from ai.training.corpus.encyclopedia import tokenize

if TYPE_CHECKING:
    from collections.abc import Sequence

EXTRA = 131072
type Words = tuple[int, ...]


def capacity(n: int) -> int:
    """Use a power of two with at least one slot per spelling and one third spare."""
    return 1 << ((3 * n + 1) // 2).bit_length()


def lookup(source: Path, folder: Path, *, size: int) -> Path:
    """Construct an exact on-disk lookup keyed by the training spelling file.

    An address depends only on first occurrence in training. The checksum selects
    a bucket. Lookup still compares every byte. Slots contain the original IDs,
    with zero reserved for End.
    """
    h = sha256()
    with source.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    target = folder / (h.hexdigest() + ".names")
    expected = 4 * (size + 1 + capacity(size))
    if target.is_file() and target.stat().st_size == expected:
        return target
    table = array("I", [0]) * capacity(size)
    offsets = array("I", [0])
    with source.open("rb") as f:
        for i, line in enumerate(f):
            offsets.append(offsets[-1] + len(line))
            if not i:
                if line != b"\n":
                    raise ValueError("Missing End")
                continue
            at = crc32(line[:-1]) & (len(table) - 1)
            while table[at]:
                at = (at + 1) & (len(table) - 1)
            table[at] = i
    if len(offsets) != size + 1:
        raise ValueError("Different vocabulary lengths")
    with TemporaryDirectory(dir=folder) as temp:
        # Use a private file in the same directory tree until all bytes are written.
        output = Path(temp) / "lookup"
        with output.open("wb") as stream:
            offsets.tofile(stream)
            table.tofile(stream)
        if output.stat().st_size != expected:
            raise ValueError("Use four-byte unsigned integers")
        output.replace(target)
    return target


class Names:
    """Use the case-folded spelling table, including separate IDs for unseen words."""

    def __init__(self, root: Path) -> None:
        """Keep all unknowns distinct, including punctuation."""
        folder = root / "prose" / "live"
        folder.mkdir(parents=True, exist_ok=True)
        alpha = (root / "prose" / "train" / "letters").read_bytes()
        self.known = len(alpha)
        self.letters = alpha + b"\0\1" * EXTRA
        dest = folder / "letters"
        if not dest.is_file() or dest.read_bytes() != self.letters:
            with TemporaryDirectory(dir=folder) as temp:
                file = Path(temp) / "letters"
                file.write_bytes(self.letters)
                file.replace(dest)
        source = root / "links" / "index" / "words"
        self.bytes = mapped(source)
        records = memoryview(mapped(lookup(source, folder, size=self.known))).cast("I")
        self.offsets = records[: self.known + 1]
        self.slots = records[self.known + 1 :]
        self.new: dict[str, int] = {}
        self.unknown: dict[int, str] = {}

    def spelling(self, w: int) -> str:
        """Decode an ID assigned during training or within this session."""
        if w >= self.known:
            return self.unknown[w]
        return self.bytes[self.offsets[w] : self.offsets[w + 1] - 1].decode("utf-8")

    def number(self, word: str) -> int:
        """Determine the ID by exact lookup with open addressing."""
        value = word.casefold()
        if not value or any(c.isspace() for c in value):
            raise ValueError("Pass one nonempty token")
        key = value.encode()
        mask = len(self.slots) - 1
        at = crc32(key) & mask
        while i := self.slots[at]:
            if self.bytes[self.offsets[i] : self.offsets[i + 1] - 1] == key:
                return i
            at = (at + 1) & mask
        if value not in self.new:
            if len(self.new) >= EXTRA:
                raise ValueError(
                    "Start a fresh session after 131,072 distinct unknowns"
                )
            # The additional alphabetic flags come in pairs, for the two
            # possible values. Both kinds have exactly zero observations.
            result = self.known + 2 * len(self.new) + int(value.isalpha())
            self.new[value] = result
            self.unknown[result] = value
        return self.new[value]

    def encode(self, line: str) -> Words:
        """Tokenize like the training stream, then assign IDs to all spellings."""
        return tuple(self.number(w) for w in tokenize(line).split())

    def show(self, ids: Sequence[int]) -> str:
        """Render one proposed continuation with an explicit paragraph boundary."""
        return " ".join(self.spelling(w) if w else "<End>" for w in ids)

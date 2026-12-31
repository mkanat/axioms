"""Read one side of an article pair without opening the other or its provenance."""

from __future__ import annotations

import mmap
from contextlib import ExitStack
from struct import Struct
from typing import TYPE_CHECKING, ClassVar, Self

from ai.training.corpus.encyclopedia import SPLITS
from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from pathlib import Path
    from types import TracebackType

DEST = ROOT / "descriptions"
OFFSET = Struct("<Q")


class _Rows:
    suffix: ClassVar[str]

    def __init__(self, split: str, directory: Path = DEST) -> None:
        """Map just this side's UTF-8 rows and byte offsets."""
        if split not in SPLITS:
            raise ValueError(f"Unknown split {split}")
        with ExitStack() as stack:

            def read(ext: str) -> mmap.mmap:
                with (directory / f"{split}{self.suffix}.{ext}").open("rb") as source:
                    return stack.enter_context(
                        mmap.mmap(source.fileno(), 0, access=mmap.ACCESS_READ)
                    )

            self._text = read("txt")
            self._offset = read("idx")
            if (
                len(self._offset) % OFFSET.size
                or len(self._offset) < 2 * OFFSET.size
                or self._at(0) != 0
                or self._at(len(self)) != len(self._text)
            ):
                raise ValueError(f"Incomplete offset table for {split}")
            self._stack = stack.pop_all()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        typ: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self._stack.close()

    def __len__(self) -> int:
        """Count all article ordinals, including empty rows."""
        return len(self._offset) // OFFSET.size - 1

    def _at(self, n: int) -> int:
        return int(OFFSET.unpack_from(self._offset, n * OFFSET.size)[0])

    def text(self, ordinal: int) -> str:
        """Read by zero-based page ordinal. An empty string signifies no usable text."""
        if not 0 <= ordinal < len(self):
            raise IndexError(ordinal)
        start, stop = self._at(ordinal), self._at(ordinal + 1)
        if (
            not start < stop <= len(self._text)
            or self._text[stop - 1] != 10
            or (start and self._text[start - 1] != 10)
        ):
            raise ValueError(f"Invalid byte range for ordinal {ordinal}")
        result = self._text[start : stop - 1]
        if b"\n" in result:
            raise ValueError(f"Extra line for ordinal {ordinal}")
        return result.decode()


class RawDescriptions(_Rows):
    """Open the publisher-supplied short descriptions with no paragraph files."""

    suffix = ""


class Descriptions(_Rows):
    """Read cleaned short descriptions. No prose or audit fields are opened."""

    suffix = ".clean"


class Introductions(_Rows):
    """Open first prose paragraphs with no description files."""

    suffix = ".first"

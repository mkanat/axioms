"""Text-only interface to the interactive writer and its unaided continuations."""

from __future__ import annotations

import csv
import hashlib
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

WORK = Path("tmp/symbols/prose/prompts")
REQUESTS = WORK / "prompts.tsv"
TRACKS = {
    "free": 36,
    "control": 36,
    "sweep": 6,
    "roles": 6,
    "labels": 6,
    "pairs": 12,
    "more": 12,
}
type Strings = tuple[str, ...]


class Opening(NamedTuple):
    """The only observed information besides the desired writing horizon."""

    track: str
    prompt: str
    earlier: Strings

    def code(self) -> str:
        """Assign a stable label based on the supplied text and track."""
        return hashlib.sha256(
            "\x1f".join((self.track, self.prompt, *self.earlier)).encode()
        ).hexdigest()[:24]

    def fields(self) -> Strings:
        """Use a printable first column so that scores need not see a writing label."""
        return self.code(), self.track, self.prompt, *self.earlier

    @staticmethod
    def parse(fields: Sequence[str]) -> Opening:
        """Read a visible question, independent of answer annotations."""
        key, kind, current, *past = fields
        item = Opening(kind, current, tuple(past))
        if kind not in TRACKS or item.code() != key or not current or not all(past):
            raise ValueError("Invalid opening")
        return item


def openings(path: Path = REQUESTS) -> Iterator[Opening]:
    """Verify the complete record for each opening as it is read."""
    with path.open(encoding="utf-8") as source:
        for fields in csv.reader(source, delimiter="\t", quoting=csv.QUOTE_NONE):
            yield Opening.parse(fields)


class Response(NamedTuple):
    """Keep End, stopping at a budget and an unsupported position distinct."""

    words: Strings
    stop: str

    def first(self, k: int) -> Response:
        """Censor only after k real positions have actually been written."""
        if k < 1:
            raise ValueError("One position or more")
        if len(self.words) >= k:
            return Response(self.words[:k], "limit")
        if self.stop == "limit":
            raise ValueError("The writing budget is too small")
        return self

    def fields(self) -> Strings:
        """Keep the stop reason separate from punctuation."""
        return " ".join(self.words), self.stop


class Answer(NamedTuple):
    """One sealed trial. Sources are stored by training address where known."""

    code: str
    method: str
    response: Response
    via: Strings
    address: tuple[int, ...]

    def fields(self) -> Strings:
        """Record an opaque prompt ID and a fully auditable output."""
        return (
            self.code,
            self.method,
            *self.response.fields(),
            ",".join(self.via),
            ",".join(map(str, self.address)),
        )

    @staticmethod
    def parse(fields: Sequence[str]) -> Answer:
        """Read the generated words without any account of author choices."""
        code, method, words, stop, sources, addresses = fields
        via = tuple(sources.split(","))
        positions = tuple(map(int, addresses.split(",")))
        if (
            len(via) != len(positions)
            or not all(via)
            or stop not in {"limit", "End", "abstain"}
        ):
            raise ValueError("Incomplete answer")
        return Answer(
            code, method, Response(tuple(words.split()), stop), via, positions
        )


def answers(path: Path) -> Iterator[Answer]:
    """Read a completed anonymous output ledger."""
    with path.open(encoding="utf-8") as source:
        for row in csv.reader(source, delimiter="\t", quoting=csv.QUOTE_NONE):
            yield Answer.parse(row)


def digest(path: Path) -> str:
    """Store only the digest of a large local ledger in version control."""
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()

"""Read the sealed writer ledgers without running the writers or their scoring code."""

from __future__ import annotations

from contextlib import ExitStack
from hashlib import file_digest
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.scale.checks.cohort import TAGS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO


type Words = tuple[int, ...]
DRAW = (*TAGS, "full")
FAMILIES = ("one", "short_one", "history", "confirmed", "text")
RULES = tuple(label + s for label in FAMILIES for s in ("", "_col"))
FREE = ("text6", "text1", "literal6", "literal1", "confirmed6", "history6")


class Slot(NamedTuple):
    """One opening across all draws."""

    n: int
    page: int
    row: int
    cut: int


class Question(NamedTuple):
    """Text accepted as given and the reference positions, after all writing."""

    slot: Slot
    prefix: Words
    target: Words
    clear: bool


class Support(NamedTuple):
    """Evidence at the widest literal match."""

    width: int
    sites: int
    pages: int
    whole: int
    first: int
    flags: int


class Ballot(NamedTuple):
    """Actual outputs from one draw, with the boundary if it was chosen."""

    record: Support
    issued: dict[str, Words]
    missing: int = 0
    origins: tuple[int, int] = (0, 0)


class Source:
    """Only used by the read-only audit and outcome comparisons."""

    def __init__(self, base: Path, split: str) -> None:
        """Verify publication of all eleven sets of answers before reading the reference."""
        self.scale = base / "prose" / "scale"
        self.split = split
        self.output = self.scale / "write" / split
        for label in DRAW:
            confirm(self.output / label)
        target = base / "prose" / split
        self.starts = memoryview(mapped(target / "starts")).cast("I")
        self.data = memoryview(mapped(target / "text")).cast("I")
        self.pages = memoryview(mapped(target / "pages")).cast("I")
        self.overlap = memoryview(
            mapped(target.parent / "overlap" / f"{split}.rows")
        ).cast("I")
        if len(self.overlap) != 2 * len(self.pages):
            raise ValueError("Wrong length for exposure ledger")

    def openings(self, part: str) -> Iterator[Question]:
        """Expose End only when it lies inside the 36-position horizon."""
        suffix = "" if part == "main" else "." + part
        with (self.scale / f"{self.split}{suffix}.tsv").open(encoding="ascii") as f:
            previous = -1
            for line in f:
                q = Slot(*map(int, line.split()))
                r = q.row
                start, end = self.starts[r], self.starts[r + 1]
                cut = start + q.cut
                if (
                    q.n <= previous
                    or q.n != cut - r - 3
                    or self.pages[r] != q.page
                    or not start < cut < end
                ):
                    raise ValueError(q)
                previous = q.n
                yield Question(
                    q,
                    tuple(self.data[start:cut]),
                    tuple(self.data[cut : min(cut + 36, end)]),
                    not any(self.overlap[2 * r : 2 * r + 2]),
                )

    def direct(self, part: str) -> Iterator[tuple[Question, dict[str, Ballot]]]:
        """Pair each main or additional opening with every direct ballot."""
        if part not in {"main", "dense"}:
            raise ValueError(part)
        with ExitStack() as stack:
            panels = {
                label: Panel(
                    stack, self.output / label / ("" if part == "main" else part)
                )
                for label in DRAW
            }
            for q in self.openings(part):
                yield q, {label: p.read(q) for label, p in panels.items()}
            for p in panels.values():
                p.finish()

    def free(self) -> Iterator[tuple[Question, dict[str, dict[str, Words]]]]:
        """Align complete drafts without using an author's length during writing."""
        with ExitStack() as stack:
            files = {
                label: ledgers(stack, self.output / label / "free", FREE)
                for label in DRAW
            }
            for q in self.openings("free"):
                yield (
                    q,
                    {
                        label: {k: answer(f, q.slot.n, 36) for k, f in value.items()}
                        for label, value in files.items()
                    },
                )
            if any(f.read(1) for value in files.values() for f in value.values()):
                raise ValueError("Extra drafts")


def confirm(path: Path) -> None:
    """Check manifest coverage, integrity and duplicates."""
    expected = {f.relative_to(path) for f in path.rglob("*.tsv")}
    if not expected:
        raise ValueError(("No ledgers", path))
    for line in (path / "issued.sha256").read_text(encoding="ascii").splitlines():
        digest, name = line.split("  ", 1)
        ledger = path / name
        key = ledger.relative_to(path)
        if key not in expected:
            raise ValueError(("Unexpected file", name))
        expected.remove(key)
        with ledger.open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(("Changed ledger", name))
    if expected:
        raise ValueError(("Unsealed", expected))


def ledgers(
    stack: ExitStack, folder: Path, rules: tuple[str, ...]
) -> dict[str, TextIO]:
    """Open one ordered ledger per decision rule."""
    files: dict[str, TextIO] = {}
    for rule in rules:
        files[rule] = stack.enter_context(
            (folder / f"{rule}.tsv").open(encoding="ascii")
        )
    return files


def answer(stream: TextIO, n: int, limit: int) -> Words:
    """Represent End by zero. A direct abstention is the empty tuple."""
    key, reason, ids = stream.readline().rstrip("\n").split("\t")
    values = tuple(map(int, ids.split()))
    size = len(values)
    if int(key) != n or size > limit or any(w <= 0 for w in values):
        raise ValueError((n, "Answer alignment"))
    if reason == "limit" and size == limit:
        return values
    if size < limit:
        if reason == "End":
            return (*values, 0)
        if reason == "abstain" and (not values or limit > 6):
            return values
    raise ValueError((n, "Invalid stop"))


class Panel:
    """Confirm that first-step decisions all refer to a single question."""

    def __init__(self, stack: ExitStack, folder: Path) -> None:
        """Open answers, positions and copy of the questions."""
        self.openings = stack.enter_context(
            (folder / "openings.tsv").open(encoding="ascii")
        )
        self.placements = stack.enter_context(
            (folder / "placements.tsv").open(encoding="ascii")
        )
        expected = "n width sites pages whole_votes column_votes flags missing_prefix missing_last"
        if self.placements.readline().split() != expected.split():
            raise ValueError("Unknown placement record")
        self.files = ledgers(stack, folder, RULES)
        self.details = ledgers(stack, folder, ("one.steps", "one_col.steps"))

    def read(self, q: Question) -> Ballot:
        """Check bounds on submitted evidence before comparing across draws."""
        n = q.slot.n
        if tuple(map(int, self.openings.readline().split())) != q.slot:
            raise ValueError((n, "Opening drift"))
        j, w, s, p, u, f, flags, missing, last = map(
            int, self.placements.readline().split()
        )
        if any(
            (
                j != n,
                not 0 <= last <= missing <= len(q.prefix),
                not 0 <= w <= len(q.prefix),
                last != int(w == 0),
                not 0 <= flags <= 7,
            )
        ):
            raise ValueError((n, "Bad support"))
        r = Support(w, s, p, u, f, flags)
        if w:
            if not 1 <= p <= s or not 1 <= u <= f <= s:
                raise ValueError((n, "Bad site counts"))
        elif any(r):
            raise ValueError((n, "Votes without match"))
        replies = {k: answer(stream, n, 6) for k, stream in self.files.items()}
        if any(
            bool(w) != bool(replies[k])
            for k in ("one", "one_col", "short_one", "short_one_col")
        ):
            raise ValueError((n, "Abstention drift"))
        origins = tuple(self.origin(k, n, r, replies[k]) for k in ("one", "one_col"))
        return Ballot(r, replies, missing, (origins[0], origins[1]))

    def origin(self, name: str, n: int, r: Support, answer: Words) -> int:
        """Reconcile each literal response, including End, with its logged origin."""
        key, offset, via, p, w, s, a, take, words = (
            self.details[name + ".steps"].readline().rstrip("\n").split("\t")
        )
        site = int(p)
        if any(
            (
                int(key) != n,
                int(offset) != 0,
                via != (name if answer else "abstain"),
                (int(w), int(s), int(a)) != r[:3],
                int(take) != len(answer),
                tuple(map(int, words.split())) != answer,
                site <= r.width if answer else site != 0,
            )
        ):
            raise ValueError((n, "Bad literal witness", name))
        return site

    def finish(self) -> None:
        """Reject extra rows in a purportedly matched panel."""
        if any(
            f.read(1)
            for f in (
                self.openings,
                self.placements,
                *self.files.values(),
                *self.details.values(),
            )
        ):
            raise ValueError("Trailing rows")

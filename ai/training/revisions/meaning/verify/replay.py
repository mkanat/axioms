"""Rebuild the writer's replies from numeric observations, then independently compare."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from functools import lru_cache
from heapq import nsmallest
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Callable
    from typing import BinaryIO

DATA = Path("tmp/symbols/revisions/meaning")
EDIT = Struct("<9I")
PATHWAY = Struct("<12I")
SAMPLE = Struct("<5I")
RANGES = Struct("<4I")  # The selected spelling and its successor.
METHODS = [
    "forward",
    "both",
    "backward",
    "weaker",
    "popular",
    "aligned",
    "columns",
    "inside",
    "plain",
    "mirror",
    "together",
    "ordinary",
    "eligible",
    "reflected",
    "bridge",
    "chain",
    "strength",
    "prevalent",
    "joint",
    "union_cells",
    "swapped",
    "retry",
    "common",
    "ranked",
    "near",
    "all_plain",
    "wrong",
    "all_columns",
    "forward_first",
    "aligned_first",
    "bridge_first",
    "joint_first",
    "swapped_first",
]
HEADER = "x same adjacent observed via " + " ".join(METHODS)
type Frame = tuple[int, ...]
type Score = tuple[int, ...]
type Ballots = dict[str, dict[int, Score]]
type Columns = tuple[dict[int, list[int]], ...]


class Visit(NamedTuple):
    """One spelling's ordinary page count and sample rows indexed by position."""

    pages: int
    positions: Columns

    def match(self, frame: Frame) -> tuple[int, int]:
        """Count hits on the strongest row and positions matched across rows."""
        hits: Counter[int] = Counter()
        columns = 0
        for token, index in zip(frame, self.positions, strict=True):
            if token and token in index:
                hits.update(index[token])
                columns += 1
        return max(hits.values(), default=0), columns


def ordinary(bounds: BinaryIO, sample: BinaryIO) -> Callable[[int], Visit]:
    """Read only candidates actually needed, retaining a bounded working set."""

    @lru_cache(maxsize=1024)
    def lookup(y: int) -> Visit:
        bounds.seek(8 * y)
        start, pages, end, _ = RANGES.unpack(bounds.read(RANGES.size))
        if not 0 <= end - start <= min(pages, 64):
            raise ValueError(f"Incorrect sample range for {y}")
        sample.seek(start * SAMPLE.size)
        data = sample.read((end - start) * SAMPLE.size)
        if len(data) != (end - start) * SAMPLE.size:
            raise ValueError(f"Short sample for {y}")
        positions: Columns = ({}, {}, {}, {})
        for row, record in enumerate(SAMPLE.iter_unpack(data)):
            for pos, token in zip(positions, record[1:], strict=True):
                pos.setdefault(token, []).append(row)
        return Visit(pages, positions)

    return lookup


def select(path: Path, layout: Struct, wanted: set[int]) -> dict[int, bytearray]:
    """Take one pass over a raw table. Keep requested observations packed by X."""
    start = int(layout == EDIT)
    rows = {x: bytearray() for x in wanted}
    with path.open("rb") as source:
        while block := source.read(16384 * layout.size):
            for row in layout.iter_unpack(block):
                for x in row[start : start + 2]:
                    if x in wanted:
                        rows[x].extend(layout.pack(*row))
    return rows


class Event(NamedTuple):
    """An exchange in its original order, viewed from the requested spelling."""

    page: int
    forward: bool
    sides: Frame
    line: int


class Route(NamedTuple):
    """Observed intermediaries and the chain count out of the requested X."""

    count: int
    strength: int
    chain: int


class Partners(NamedTuple):
    """Disjoint partners for one X."""

    direct: dict[int, list[Event]]
    indirect: dict[int, Route]


def partners(x: int, edits: bytearray, paths: bytearray) -> Partners:
    """Orient individual observations and chains before considering positions."""
    direct: dict[int, list[Event]] = defaultdict(list)
    indirect: dict[int, Route] = {}
    for page, old, new, a, b, c, d, _, line in EDIT.iter_unpack(edits):
        y = new if old == x else old
        direct[y].append(Event(page, old == x, (a, b, c, d), line))
    for left, right, _, count, best, to_right, to_left, *_ in PATHWAY.iter_unpack(
        paths
    ):
        y, chain = (right, to_right) if x == left else (left, to_left)
        if y in direct or y in indirect:
            raise ValueError(f"Duplicate partner {x} {y}")
        indirect[y] = Route(count, best, chain)
    return Partners(direct, indirect)


class Hit(NamedTuple):
    """Matched columns, then joint, inner, unordered and reflected counts."""

    event: Event
    positions: set[int]
    counts: tuple[int, int, int, int]


def match(frame: Frame, event: Event) -> Hit:
    """Exclude unseen tokens (zero) from all matches."""
    cells = {i for i, token in enumerate(frame) if token and token == event.sides[i]}
    words = Counter(frame) & Counter(event.sides)
    words.pop(0, None)
    reflected = sum(
        token != 0 and token == event.sides[3 - i] for i, token in enumerate(frame)
    )
    counts = len(cells), len(cells & {1, 2}), words.total(), reflected
    return Hit(event, cells, counts)


class Support:
    """Recount distinct page sets directly, with no reliance on row order."""

    def __init__(self, hits: list[Hit]) -> None:
        """Use the earliest line, counting each page once per criterion."""
        self.total = len({h.event.page for h in hits})
        self.first = (-min(h.event.line for h in hits),)
        self.columns = len({i for h in hits for i in h.positions}), self.total

        def criterion(index: int) -> Score:
            best = max(h.counts[index] for h in hits)
            pages = {h.event.page for h in hits if h.counts[index] == best}
            return best, len(pages), self.total

        self.full, self.close, self.free, self.mirror = map(criterion, range(4))


def prior(
    frame: Frame, events: list[Event], y: int, lookup: Callable[[int], Visit]
) -> tuple[dict[str, Score], bool, bool]:
    """All direct votes. For equal coverage prefer the earliest exchange line."""
    hits = [match(frame, event) for event in events]
    all_rows = Support(hits)
    forward = [h for h in hits if h.event.forward]
    backward = {e.page for e in events if not e.forward}
    n = all_rows.total
    scores: dict[str, Score] = {
        "both": (n,),
        "backward": (len(backward),),
        "together": all_rows.full,
        "common": (n, *all_rows.first),
        "ranked": all_rows.full + all_rows.first,
        "near": all_rows.close + all_rows.first,
        "all_plain": all_rows.free + all_rows.first,
        "wrong": all_rows.mirror + all_rows.first,
        "all_columns": all_rows.columns + all_rows.first,
    }
    if forward:
        out = Support(forward)
        visit = lookup(y)
        joint, columns = visit.match(frame)
        reflected, _ = visit.match(frame[::-1])
        k = out.total
        scores.update(
            weaker=(min(k, len(backward), n // 2),),
            forward=(k,),
            popular=(visit.pages,),
            aligned=out.full,
            columns=out.columns,
            inside=out.close,
            plain=out.free,
            mirror=out.mirror,
            ordinary=(joint, k),
            eligible=(columns, k),
            reflected=(reflected, k),
            forward_first=(k, *out.first),
            aligned_first=out.full + out.first,
        )
    return scores, all_rows.full[0] == 4, all_rows.close[0] == 2


def other(frame: Frame, route: Route, y: int, visit: Visit) -> dict[str, Score]:
    """Each intermediary contributes once. Break equal-coverage ties by ID."""
    joint, columns = visit.match(frame)
    reflected, _ = visit.match(frame[::-1])
    k = route.count
    return {
        "bridge": (k,),
        "chain": (route.chain,),
        "strength": (route.strength,),
        "prevalent": (visit.pages,),
        "joint": (joint, k),
        "union_cells": (columns, k),
        "swapped": (reflected, k),
        "bridge_first": (k, -y),
        "joint_first": (joint, k, -y),
        "swapped_first": (reflected, k, -y),
    }


def winner(scores: dict[int, Score]) -> int:
    """Return the unique strongest candidate, abstaining on zero support."""
    best = max(scores.values(), default=())
    if not any(best):
        return 0
    leaders = [y for y, score in scores.items() if score == best]
    return leaders[0] if len(leaders) == 1 else 0


def write(
    frame: Frame, pool: Partners, lookup: Callable[[int], Visit]
) -> tuple[int, ...]:
    """Resolve every method for one visible question, retaining abstentions."""
    votes: Ballots = {key: {} for key in METHODS}
    same = adjacent = 0
    for y, events in pool.direct.items():
        scores, full, close = prior(frame, events, y, lookup)
        same += full
        adjacent += close
        for key, score in scores.items():
            votes[key][y] = score
    for y, route in pool.indirect.items():
        for key, score in other(frame, route, y, lookup(y)).items():
            votes[key][y] = score

    result = {name: winner(scores) for name, scores in votes.items()}
    retry = result["aligned"]
    fallback = result["joint"]
    if not retry and fallback and pool.indirect[fallback].count >= 2:
        retry = fallback
    result["retry"] = retry
    return (same, adjacent, len(pool.direct), len(pool.indirect), *result.values())


class Run(NamedTuple):
    """A deterministic sample by zero-based request number."""

    split: str
    size: int

    @property
    def output(self) -> Path:
        """File containing only independently issued replies."""
        return DATA / "verify" / f"{self.split}-{self.size or 'all'}.replies"

    @property
    def source(self) -> Path:
        """Pilot evidence or full training evidence."""
        return DATA / ("pilot/source" if self.split == "pilot" else "train")

    @property
    def held(self) -> Path:
        """Question directory."""
        return DATA / ("pilot/held" if self.split == "pilot" else self.split)

    def select(self, total: int) -> set[int]:
        """Take all requests or a fixed sample using only the query numbers."""
        if not total or not 0 <= self.size <= total:
            raise ValueError(f"Invalid sample size {self.size} for {total} questions")
        if not self.size:
            return set(range(total))

        def order(i: int) -> bytes:
            return hashlib.sha256(
                f"writer-v1/{self.split}/{i}".encode("ascii")
            ).digest()

        return set(nsmallest(self.size, range(total), key=order))

    def selected(self) -> set[int]:
        """Count visible questions and return the selected row numbers."""
        with (self.held / "questions").open("rb") as stream:
            return self.select(sum(1 for _ in stream))


def issue(run: Run) -> None:
    """Construct and save replies before consulting the original predictions."""
    selected = run.selected()
    questions: dict[int, list[tuple[int, Frame]]] = defaultdict(list)
    with (run.held / "questions").open(encoding="ascii") as stream:
        for i, row in enumerate(stream):
            if i in selected:
                x, a, b, c, d = map(int, row.split())
                questions[x].append((i, (a, b, c, d)))
    edits = select(run.source / "edits", EDIT, set(questions))
    paths = select(run.source / "pathways", PATHWAY, set(questions))
    replies: dict[int, tuple[int, ...]] = {}
    with (
        (run.source / "ranges").open("rb") as bounds,
        (run.source / "samples").open("rb") as samples,
    ):
        lookup = ordinary(bounds, samples)
        for x, batch in questions.items():
            pool = partners(x, edits.pop(x), paths.pop(x))
            for i, frame in batch:
                replies[i] = (x, *write(frame, pool, lookup))
    run.output.parent.mkdir(parents=True, exist_ok=True)
    with run.output.open("w", encoding="ascii") as out:
        print(HEADER, file=out)
        for i in sorted(replies):
            print(*replies[i], file=out)
    print(
        len(replies),
        "issued",
        run.output,
        hashlib.sha256(run.output.read_bytes()).hexdigest(),
    )


def coverage(replies: list[dict[str, int]]) -> None:
    """Count decisions and paired changes without access to any true targets."""
    print("rule_a rule_b issued_a issued_b only_a only_b changed_on_common")
    for a, b in (
        ("both", "together"),
        ("common", "ranked"),
        ("forward", "aligned"),
        ("forward_first", "aligned_first"),
        ("bridge", "joint"),
        ("bridge_first", "joint_first"),
    ):
        first = {i for i, row in enumerate(replies) if row[a]}
        second = {i for i, row in enumerate(replies) if row[b]}
        changed = sum(replies[i][a] != replies[i][b] for i in first & second)
        print(
            a,
            b,
            len(first),
            len(second),
            len(first - second),
            len(second - first),
            changed,
        )


def compare(run: Run) -> None:
    """Compare selected lines after issuance, reporting fields by name."""
    fields = HEADER.split()
    selected = run.selected()
    with (
        run.output.open(encoding="ascii") as replay,
        (run.held / "answers").open(encoding="ascii") as original,
        (run.held / "questions").open(encoding="ascii") as questions,
    ):
        if next(replay) != HEADER + "\n" or next(original) != HEADER + "\n":
            raise ValueError("Different columns")
        replies: list[dict[str, int]] = []
        for i, (question, official) in enumerate(zip(questions, original, strict=True)):
            if i not in selected:
                continue
            mine = next(replay)
            if mine.split()[0] != question.split()[0]:
                raise ValueError(f"Different X at question {i}")
            if mine != official:
                delta = [
                    f"{k} {p} vs {q}"
                    for k, p, q in zip(
                        fields, mine.split(), official.split(), strict=True
                    )
                    if p != q
                ]
                raise ValueError(f"Difference at question {i}: {delta}")
            replies.append(dict(zip(fields, map(int, mine.split()), strict=True)))
        if len(replies) != len(selected) or next(replay, None) is not None:
            raise ValueError("Wrong number of replies")
    print(len(replies), "requests agree across", len(fields), "fields each")
    coverage(replies)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("issue", "compare"))
    parser.add_argument("split", choices=("pilot", "dev", "test"))
    parser.add_argument(
        "--sample", type=int, default=0, help="Fixed number of requests, zero for all"
    )
    args = parser.parse_args()
    sample = Run(args.split, args.sample)
    (issue if args.step == "issue" else compare)(sample)

"""Actually write complete rows from Start, including after incorrect words."""

from __future__ import annotations

import argparse
import hashlib
import heapq
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.ledger import Answer, folded, read, read_pages
from ai.training.descriptions.checks.requests import (
    DATA,
    PILOT_DEV,
    blank,
    file_digest,
    location,
    verify,
)
from ai.training.descriptions.checks.resume.path import direct, first, resume
from ai.training.descriptions.checks.resume.routes import bound, replans, routes
from ai.training.descriptions.checks.score import publish
from ai.training.descriptions.write.channel import Reader
from ai.training.descriptions.write.encode import root

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator, Sequence

    from ai.training.descriptions.checks.exposure import Words
    from ai.training.descriptions.checks.ledger import Page
    from ai.training.descriptions.checks.requests import Request
    from ai.training.descriptions.checks.resume.routes import Route
    from ai.training.descriptions.checks.score import Row
    from ai.training.descriptions.write.channel import Reply

CAP = 48
INTERVALS = (1, 3)
N = 256

type Key = tuple[int, str, int]


def prompts(split: str, *, pilot: bool) -> list[Request]:
    """Select a fixed sample without considering any proposed or hidden words."""
    path = DATA / f"{split}.first.txt"
    count = 32 if pilot else N
    return heapq.nsmallest(
        count,
        blank(path, PILOT_DEV if pilot else None),
        key=lambda p: hashlib.sha256(f"resume-v1|{p.article}".encode()).digest(),
    )


def steps(
    route: Route,
    width: int,
    ask: Callable[[str, Words], Answer],
) -> Iterator[tuple[int, Answer]]:
    """Feed each chosen Collection back to the writer until its own stopping decision."""
    if width < 1 or CAP % width:
        raise ValueError("Interval must divide the live cap")
    visible: Words = ()
    while True:
        a = ask(route.later if visible else route.initial, visible)
        yield len(visible), a
        if len(visible) == CAP or len(a.words) < width:
            return
        visible += a.words[:width]


def emit(
    sample: Sequence[Request], reader: Reader, choices: Sequence[Route], dest: Path
) -> None:
    """Store all proposals, including those following any earlier mistakes."""
    with dest.open("w", encoding="utf-8") as out:
        for p in sample:
            cache: dict[Words, dict[str, Reply]] = {}

            def ask(
                rule: str,
                prefix: Words,
                text: str = p.prose,
                memo: dict[Words, dict[str, Reply]] = cache,
            ) -> Answer:
                if prefix not in memo:
                    memo[prefix] = reader.ask(text, " ".join(prefix)).proposals
                reply = memo[prefix][rule]
                return Answer(reply.state, folded(reply.words))

            for choice in choices:
                for width in INTERVALS:
                    for k, a in steps(choice, width, ask):
                        print(
                            p.article,
                            choice.name,
                            width,
                            k,
                            a.state,
                            " ".join(a.words),
                            sep="\t",
                            file=out,
                        )


def issue(split: str, *, pilot: bool) -> None:
    """Give the process only the visible paragraph, written prefix and training index."""
    folder = location(split, pilot=pilot) / "resume"
    folder.mkdir(exist_ok=True)
    index = root(pilot=pilot) / "index"
    dest = folder / f"{split}.live.tsv"
    sample = prompts(split, pilot=pilot)
    with TemporaryDirectory(dir=folder) as tmp:
        work = Path(tmp)
        (work / "index").symlink_to(index.resolve(), target_is_directory=True)
        with Reader(work, "breadth") as reader:
            emit(sample, reader, routes(), work / "trace")
        (work / "trace").replace(dest)
    dest.with_suffix(".sha256").write_text(
        f"{file_digest(dest)}  {dest}\n", encoding="utf-8"
    )
    print(
        len(sample), "prompts,", len(routes()), "assignments,", len(INTERVALS), "widths"
    )


def log(path: Path, keys: set[Key]) -> dict[Key, list[Answer]]:
    """Require every scheduled case and each distinct position in it."""
    verify(path.with_suffix(".sha256"), path)
    replies: dict[Key, list[Answer]] = defaultdict(list)
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            i, role, step, k, state, tokens = line.split("\t")
            key = (int(i), role, int(step))
            entries = replies[key]
            position = len(entries) * int(step)
            entries.append(
                Answer.parse(f"{i}\t{k}\t{state}\t{tokens}", int(i), position)
            )
    if replies.keys() != keys:
        raise ValueError("Incomplete replay")
    return replies


class Trace(NamedTuple):
    """Retain the final stop as well as visits outside the publisher's row."""

    words: Words
    state: str
    on: int
    off: int


def follow(
    page: Page, trace: Sequence[Answer], expected: Sequence[Answer], width: int
) -> Trace:
    """Require every reached known prefix to give exactly its earlier answer."""
    words: Words = ()
    used = 0
    for j, a in enumerate(trace):
        k = len(words)
        if k <= len(page.label) and words == page.label[:k]:
            used += 1
            if a != expected[k]:
                raise ValueError(("Replay changed", page.ordinal, k))
        now = len(a.words) < width or k == CAP
        if now != (j + 1 == len(trace)):
            raise ValueError("Missing or excess decision")
        take = min(width, CAP - k)
        words += a.words[:take]
        if now:
            status = a.state if len(a.words) <= take else "limit"
            return Trace(words, status, used, len(trace) - used)
    raise ValueError("Writer did not finish")


def evidence(
    pages: Sequence[Page], wanted: set[int], files: tuple[Path, Path]
) -> dict[int, list[Answer]]:
    """Retain ledger answers only after live generation is complete."""
    opening = read(files[0], pages)
    later = read(files[1], pages, partial=True)
    out = {}
    for page, a in zip(pages, opening, strict=True):
        replies = [a, *(next(later) for _ in page.label)]
        if page.ordinal in wanted:
            out[page.ordinal] = replies
    if next(later, None) is not None:
        raise ValueError("Too many prefix replies")
    return out


def compare(
    page: Page,
    trace: Sequence[Answer],
    original: Sequence[Answer],
    width: int,
    replan: Answer | None = None,
) -> Counter[str]:
    """Examine all finishes and cross-check the first-disagreement calculation."""
    result = follow(page, trace, original, width)
    x = Answer(result.state, result.words)
    if replan is not None:
        bounded = (
            replan if len(replan.words) <= CAP else Answer("limit", replan.words[:CAP])
        )
        if x != bounded:
            raise ValueError(("Different independent replan", page.ordinal))
    paired = page.paired()
    check = paired and len(page.label) < CAP
    if check:
        expected = resume(direct(page.label, original), width)[0]
        actual = first(page.label, 0, x)
        if actual[:2] != expected[:2] or expected.calls != result.on:
            raise ValueError(("Wrong first disagreement", page.ordinal, width))
    return Counter(
        n=1,
        paired=paired,
        verified=check,
        replan=replan is not None,
        exact=paired and x.matches(page.label),
        direct=paired and original[0].matches(page.label),
        changed=x != original[0],
        changed_off=bool(result.off and x != original[0]),
        end=x.state == "end",
        limit=x.state == "limit",
        passed=x.state == "pass",
        words=len(result.words),
        on=result.on,
        off=result.off,
        left=bool(result.off),
    )


def score(split: str, *, pilot: bool) -> None:
    """Publish live and certified counts for the fixed blind sample."""
    source = root(pilot=pilot)
    folder = location(split, pilot=pilot) / "resume"
    pages = list(read_pages(split, pilot=pilot))
    wanted = {p.article for p in prompts(split, pilot=pilot)}
    roles = bound(source, split)
    controls = replans(source, split)
    keys = {(i, r.name, w) for i in wanted for r in roles for w in INTERVALS}
    responses = log(folder / f"{split}.live.tsv", keys)
    rows: list[Row] = []
    for route in roles:
        old = evidence(pages, wanted, route.paths(source, split))
        other: dict[int, Answer] = {}
        if route.name in controls:
            rows_from_control = read(controls[route.name], pages)
            other = {i: a for i, a in enumerate(rows_from_control) if i in wanted}
        for width in INTERVALS:
            totals = Counter()
            for i in sorted(wanted):
                output = responses[(i, route.name, width)]
                control = other.get(i) if width == 1 else None
                totals.update(compare(pages[i], output, old[i], width, control))
            rows.append({"writer": route.name, "width": width, **totals})
    publish(folder / f"{split}.live.scores.tsv", rows)
    print(len(keys), "complete live replays")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("split", choices=("dev", "test"))
    cli.add_argument("task", choices=("issue", "score"))
    cli.add_argument("--pilot", action="store_true")
    args = cli.parse_args()
    (issue if args.task == "issue" else score)(args.split, pilot=args.pilot)

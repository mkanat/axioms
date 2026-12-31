"""Draw distinct articles and construct the two controls without reader input."""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections import defaultdict
from contextlib import ExitStack
from dataclasses import dataclass
from hashlib import file_digest, sha256
from heapq import nsmallest
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.reading.material import LIMIT, SHORT, Answer, Corpus
from ai.training.prose.free.sample import Opening, read

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.free.reading.material import Placement, Words

SIX = ("combined6", "literal6", "history6")
ONE = ("combined1", "literal1", "history1")
GROUP = {
    "open": "random",
    "early": "dispute",
    "late": "random",
    "move": "move",
    "cross": "move",
}


def key(*parts: object) -> bytes:
    """Use portable, separately salted ordering for draws and presentation."""
    message = "read.free.1|" + "|".join(map(str, parts))
    return sha256(message.encode()).digest()


class Form(NamedTuple):
    """One of the crossed or natural answers at a given opening."""

    given: Words
    answer: Answer


@dataclass(slots=True)
class Trial:
    """Keep both controls identifiable for scoring after reading."""

    q: Opening
    forms: dict[str, Form]
    clean: bool
    unique: bool = False
    donor: int | None = None
    depth: int = 0


class Panel(NamedTuple):
    """The sample and all three nested denominators."""

    name: str
    available: int
    distinct: int
    eligible: int
    cases: list[Trial]


def verified(path: Path, manifest: dict[str, str]) -> None:
    """Require the issued file for every ledger used."""
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    if manifest[path.name] != digest:
        raise ValueError(("Changed ledger", path))


def replies(
    folder: Path, names: tuple[str, ...]
) -> Iterator[tuple[Opening, dict[str, Answer]]]:
    """Stream sibling ledgers in lockstep and check each request and reply."""
    manifest = {}
    for line in (folder / "issued.sha256").read_text(encoding="utf-8").splitlines():
        digest, filename = line.split("  ", 1)
        manifest[filename.rsplit("/", 1)[-1]] = digest
    sample = folder / "openings.tsv"
    verified(sample, manifest)
    pages: set[int] = set()
    with ExitStack() as stack:
        streams = {}
        for name in names:
            file = folder / f"{name}.tsv"
            verified(file, manifest)
            streams[name] = stack.enter_context(file.open(encoding="ascii"))
        for q in read(sample):
            if q.page in pages:
                raise ValueError(("Repeated article in draw", q))
            pages.add(q.page)
            answers = {}
            for name, stream in streams.items():
                n, stop, words = stream.readline().rstrip("\n").split("\t")
                if int(n) != q.n:
                    raise ValueError(("Wrong request", name, q))
                a = Answer(tuple(map(int, words.split())), stop)
                a.parse_check()
                answers[name] = a
            yield q, answers
        if any(f.read(1) for f in streams.values()):
            raise ValueError("Extra replies")


def intervention(written: Answer, given: Words, change: Placement) -> dict[str, Form]:
    """Hold every other position fixed in all four versions."""
    earlier = change.opening(given)
    restored = change.proposal(written)
    return {
        "XX": Form(given, written),
        "XY": Form(given, restored),
        "YX": Form(earlier, written),
        "YY": Form(earlier, restored),
    }


def eligible(panel: str, a: Answer, b: Answer) -> bool:
    """Select disagreements at the declared window only."""
    if panel == "open":
        return True
    same = a.at(SHORT) == b.at(SHORT)
    if panel == "late":
        return same and len(a.words) >= SHORT and a != b
    return not same


def draw(panel: str, root: Path, corpus: Corpus, used: set[int], target: int) -> Panel:
    """Choose among available distinct articles, with no look at author outcomes."""
    names = SIX + ONE if panel == "open" else SIX
    folder = root / GROUP[panel]
    available = distinct = count = 0

    def pool() -> Iterator[Trial]:
        nonlocal available, distinct, count
        for q, drafts in replies(folder, names):
            available += 1
            if q.page in used:
                continue
            distinct += 1
            a, b = drafts["combined6"], drafts["literal6"]
            if not eligible(panel, a, b):
                continue
            given = corpus.opening(q)
            if panel == "cross":
                change = corpus.placement(q, a)
                if change is None:
                    continue
                forms = intervention(a, given, change)
                trial = Trial(q, forms, corpus.clean(q), unique=change.unique)
            else:
                if panel == "move":
                    corpus.ballot(q.n, a)
                forms = {name: Form(given, answer) for name, answer in drafts.items()}
                trial = Trial(q, forms, corpus.clean(q))
            count += 1
            yield trial

    cases = nsmallest(target, pool(), key=lambda t: key("draw", panel, t.q.n))
    if panel != "cross":
        for t in cases:
            t.forms["author"] = Form(t.forms["combined6"].given, corpus.author(t.q))
    return Panel(panel, available, distinct, count, cases)


def common(a: Words, b: Words) -> int:
    """Measure the shared suffix without crossing a paragraph boundary."""
    width = 0
    for x, y in zip(reversed(a), reversed(b), strict=False):
        if x != y:
            break
        width += 1
    return width


type Choice = tuple[int, bytes, Opening]


def opportunities(
    corpus: Corpus, page: int, targets: dict[tuple[int, int], list[Trial]]
) -> Iterator[tuple[Opening, list[Trial]]]:
    """Find all author cuts sharing a last token, length and stopping condition."""
    first = bisect_left(corpus.pages, page)
    last = bisect_right(corpus.pages, page)
    for r in range(first, last):
        start = corpus.starts[r]
        stop = corpus.starts[r + 1] - 1
        for i in range(start, stop):
            match = (corpus.words[i], min(LIMIT, stop - i - 1))
            if match in targets:
                yield Opening(i - r - 2, page, r, i - start + 1), targets[match]


def controls(root: Path, corpus: Corpus, cases: list[Trial], used: set[int]) -> None:
    """Find each target's best different continuation per unused article."""
    targets: dict[tuple[int, int], list[Trial]] = defaultdict(list)
    choices: dict[int, dict[int, Choice]] = defaultdict(dict)
    for t in cases:
        given, a = t.forms["author"]
        if a.words:
            targets[(given[-1], len(a.words))].append(t)
    for article in read(root / "random" / "openings.tsv"):
        if article.page in used:
            continue
        for q, candidates in opportunities(corpus, article.page, targets):
            answer = corpus.author(q)
            suffix = corpus.suffix(q)
            for t in candidates:
                given, a = t.forms["author"]
                if answer == a:
                    continue
                depth = common(suffix, given[-min(t.q.cut, SHORT) :])
                item = (-depth, key("match", t.q.n, q.n), q)
                options = choices[t.q.n]
                if q.page not in options or item < options[q.page]:
                    options[q.page] = item
    for t in cases:
        possible = [v for p, v in choices[t.q.n].items() if p not in used]
        if possible:
            depth, _, donor = min(possible)
            t.donor = donor.n
            t.depth = -depth
            used.add(donor.page)
            t.forms["foreign"] = Form(t.forms["author"].given, corpus.author(donor))


def design(base: Path, split: str, *, pilot: bool) -> list[Panel]:
    """Keep Move and Cross eligible for each other's material and all others apart."""
    root = base / "prose" / "free" / split
    corpus = Corpus(base, split)
    used: set[int] = set()
    panels = []
    for name in GROUP:
        item = draw(name, root, corpus, used, 12 if pilot else 192)
        panels.append(item)
        if name != "move":
            used.update(t.q.page for t in item.cases)
    used.update(t.q.page for p in panels for t in p.cases)
    controls(root, corpus, panels[0].cases, used)
    return panels

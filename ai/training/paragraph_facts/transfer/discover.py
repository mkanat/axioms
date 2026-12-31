"""Remove the new test pages and align capital runs to the requested position."""

from __future__ import annotations

import hashlib
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.encyclopedia import DEST, tokenize
from ai.training.paragraph_facts.learn import (
    OUT,
    STOP,
    Association,
    Positions,
    collect,
    first_two,
    masked,
    read,
    sample,
)
from ai.training.paragraph_facts.placements import observations, path, starts_name
from ai.training.paragraph_facts.run import FORMS
from ai.training.paragraph_facts.write import Rules

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.paragraph_facts.learn import Document
    from ai.training.paragraph_facts.placements import Role

FOLDER = OUT / "transfer"
PANEL = OUT / "baseball"
PEOPLE = "4f2ed782743c2018ffbc47974ffc6b5872b9406b1d6e41992790f48cd171524b"
type Pattern = tuple[str, str]
type Roles = tuple[str, str]
type Count = Counter[tuple[str, int, int, str]]


def subjects() -> dict[str, str]:
    """Read the new names only, in the order defined by the independent register."""
    data = (PANEL / "people.tsv").read_bytes()
    if hashlib.sha256(data).hexdigest() != PEOPLE:
        raise ValueError("Changed subjects")
    return dict(line.split("\t", 1) for line in data.decode().splitlines())


def skip() -> set[str]:
    """Keep old and new names out of all page-count observations."""
    return masked() | {tokenize(s).casefold() for s in subjects().values()}


def subtract(counts: Count, view: str) -> Positions:
    """Remove each new heading contribution from both page counts at each width."""
    records = [
        Association(
            row.cue,
            row.width,
            row.first - counts[(view, row.width, 0, row.cue)],
            row.second - counts[(view, row.width, 1, row.cue)],
        )
        for row in read(1, view)
    ]
    if any(min(r.first, r.second) < 0 for r in records):
        raise ValueError("Contribution missing from page counts")
    return Positions(records, more=True)


def predecessors(reduction: dict[Role, Counter[str]]) -> dict[Role, str]:
    """Recompute the most supported immediate neighbor after withholding titles."""
    counts: dict[Role, dict[str, int]] = defaultdict(dict)
    with path(1).open(encoding="utf-8") as stream:
        for line in stream:
            w, i, name, n = line.split()
            tag = int(w), int(i)
            value = int(n) - reduction[tag][name]
            if value < 0:
                raise ValueError("Contribution missing from name positions")
            if value:
                counts[tag][name] = value
    return {
        tag: min(options, key=lambda word: (-options[word], word))
        for tag, options in counts.items()
    }


def rules() -> Rules:
    """Subtract held-out document counts. The original support cutoff was below 100."""
    pages = Articles("train")
    original = Rules(1)
    counts: Count = Counter()
    reduction: dict[Role, Counter[str]] = defaultdict(Counter)
    titles = subjects()
    if masked() & {tokenize(x).casefold() for x in titles.values()}:
        raise ValueError("A held-out title was already removed")
    expected = {tokenize(v).casefold() for v in titles.values()}
    # Suppress every folded heading, even where lookup takes just the first one.
    with (DEST / "train.titles").open(encoding="utf-8") as stream:
        omitted = [
            pages.at(i)
            for i, s in enumerate(stream)
            if s.rstrip().casefold() in expected
        ]
    for page in omitted:
        rows = pages.paragraphs(page)
        for key, words in collect(rows).items():
            counts.update((*key, word) for word in words)
        for tag, offers in observations(rows, original.prose).items():
            reduction[tag].update(offers)
    prose = subtract(counts, "long")
    if {k: v.cue for k, v in prose.origins.items()} != {
        k: v.cue for k, v in original.prose.origins.items()
    }:
        raise ValueError("Changed anchors would require a new pass over all pages")
    original.prose = prose
    original.labels = [subtract(counts, v) for v in ("left", "right")]
    original.left = predecessors(reduction)
    print("Excluded", len(omitted), "further articles", flush=True)
    return original


class Basis(NamedTuple):
    """Visible comparison origins for the paired continuation."""

    width: int
    words: Roles
    left: str
    ending: Roles

    @classmethod
    def inferred(cls, r: Rules) -> Basis:
        """Check that each question selects the corresponding earlier position."""
        x = tokenize(FORMS[0].format("")).split()
        y = tokenize(FORMS[1].format("")).split()
        a, b = r.link(x), r.link(y)
        if not (
            a
            and b
            and a.cue.width == b.cue.width
            and (a.cue.side, b.cue.side) == (0, 1)
            and a.left == b.left
            and x[-2:] == y[-2:]
        ):
            raise ValueError("No common alignment")
        print(a, b, flush=True)
        return cls(a.cue.width, (a.proposed, b.proposed), a.left, (x[-2], x[-1]))


def capitals(words: list[str], start: int) -> tuple[str, int]:
    """Collect consecutive uppercase initials, returning the first unused position."""
    i = start
    while i < len(words) and starts_name(words[i]):
        i += 1
    return " ".join(words[start:i]).casefold(), i


def after(words: list[str], pair: Roles) -> Iterator[str]:
    """Return the uppercase-initial occupants after the two visible final Masses."""
    for i in range(len(words) - 2):
        if words[i].casefold() == pair[0] and words[i + 1].casefold() == pair[1]:
            name, _ = capitals(words, i + 2)
            if name:
                yield name


def frame(words: list[str], years: list[str], basis: Basis) -> Pattern | None:
    """Replace initial, name and year Collections in a single observed sentence."""
    if not words or not starts_name(words[0]):
        return None
    _, i = capitals(words, 0)
    body = ["{subject}"]
    active = -1
    slots: list[int] = []
    while i < len(words):
        word = words[i]
        if word in basis.words:
            active = basis.words.index(word)
            slots.append(active)
        if word in years:
            body.append("{year" + str(years.index(word)) + "}")
        elif starts_name(word):
            if active < 0 or words[i - 1] != basis.left:
                return None
            _, i = capitals(words, i)
            body.append("{name" + str(active) + "}")
            continue
        elif "{" in word or "}" in word or any(ch.isdigit() for ch in word):
            return None
        else:
            body.append(word)
        i += 1
    if not slots or len(set(slots)) != len(slots):
        return None
    seen = [x for x in body if x.startswith(("{year", "{name"))]
    needed = ["{" + k + str(s) + "}" for s in slots for k in ("name", "year")]
    if sorted(seen) != sorted(needed):
        return None
    return "".join(map(str, slots)), " ".join(body) + " ."


def occurrences(rows: Document, basis: Basis) -> Iterator[tuple[Pattern, list[str]]]:
    """Require the same year spellings earlier in the page before keeping a frame."""
    years = first_two(rows[0]).get(basis.width, [])
    if len(years) != 2:
        return
    for row in rows[1:]:
        if not any(w in row for w in basis.words) or not any(y in row for y in years):
            continue
        words: list[str] = []
        for item in row.split():
            if item not in STOP:
                words.append(item)
                continue
            if (
                item == "."
                and basis.left in words
                and any(w in words for w in basis.words)
            ):
                proposed = frame(words, years, basis)
                if proposed:
                    yield proposed, words
            words = list[str]()


def patterns(rows: Document, basis: Basis) -> set[Pattern]:
    """Use each observed pattern only once in an article."""
    return {shape for shape, _ in occurrences(rows, basis)}


def discover() -> None:
    """Gather direct evidence for the requested position and possible continuations."""
    basis = Basis.inferred(rules())
    queries = {
        "prompt": basis.ending,
        "other": ("field", basis.ending[1]),
        "reverse": (basis.ending[1], basis.ending[0]),
    }
    probes = {m: " ".join(p) + " " for m, p in queries.items()}
    matrices = {m: Counter[str]() for m in queries}
    templates: Counter[Pattern] = Counter()
    n = 0
    for n, rows in enumerate(sample(Articles("train"), skip(), 1), 1):
        found = {m: set[str]() for m in queries}
        for row in rows:
            text = row.casefold()
            if basis.ending[1] not in text:
                continue
            for m, probe in probes.items():
                if probe in text:
                    found[m].update(after(row.split(), queries[m]))
        for m, bucket in found.items():
            matrices[m].update(bucket)
        templates.update(patterns(rows, basis))
        if n % 500_000 == 0:
            print(
                n, [len(tab) for tab in matrices.values()], len(templates), flush=True
            )
    print("Discovery pages", n)
    FOLDER.mkdir(parents=True, exist_ok=True)
    with (FOLDER / "occupants.tsv").open("w", encoding="utf-8") as stream:
        for task, tab in matrices.items():
            for name, c in sorted(tab.items()):
                print(task, name, c, sep="\t", file=stream)
    with (FOLDER / "sentences.tsv").open("w", encoding="utf-8") as stream:
        for (group, shape), amount in sorted(
            templates.items(), key=lambda v: (v[0][0], -v[1], v[0][1])
        ):
            if amount >= 2:
                print(group, shape, amount, sep="\t", file=stream)


if __name__ == "__main__":
    discover()

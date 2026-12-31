"""Match the writers' inferred first positions to independent readings of the opening."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.collect import LIMIT, compress, sign
from ai.training.initials.discover import WORK
from ai.training.initials.inventory import omissions, project
from ai.training.initials.reading import rate
from ai.training.initials.reading.alone import pack
from ai.training.initials.reading.alone.verify import Choice
from ai.training.initials.reading.packet import FOLDER, cases, distinct
from ai.training.initials.write import load

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.collect import Words
    from ai.training.initials.reading.packet import Case
    from ai.training.initials.write import Table

WRITERS = ("prefer", "equal", "skip", "caps", "author")


def run(words: Words, ignore: set[str]) -> Choice:
    """Recover the first position reached during a run of capitals with omissions."""
    selected: list[int] = []
    for i in range(len(words) - 1, max(-1, len(words) - LIMIT - 1), -1):
        w = words[i]
        if selected and w in ignore:
            continue
        if sign(w) != "U":
            break
        selected.append(i)
    if not 2 <= len(selected) <= 7:
        return Choice(0, "-")
    return Choice(selected[-1] + 1, "".join(words[j][0] for j in reversed(selected)))


def proposals(c: Case, skip: set[str], patterns: Table) -> dict[str, Choice]:
    """Give no start credit when falling back to a repeated literal answer."""
    prefer = c.choices["prefer"]
    words = prefer.left
    actual = c.choices["author"]
    mask = patterns.get(project(words, skip).simple)
    text = compress(words, mask.text) if mask else ""
    equal = (
        Choice(len(words) + 1 - len(mask.text), text)
        if mask and text
        else Choice(0, "-")
    )
    guesses = {
        "prefer": Choice(c.begin, prefer.ending.split()[0]),
        "equal": equal,
        "skip": run(words, skip),
        "caps": run(words, set()),
        "author": Choice(0, actual.ending.split()[0] if actual.short() else "-"),
    }
    for m in ("equal", "skip"):
        prediction = guesses[m]
        expected = (
            prediction.spelling + " )"
            if prediction.start
            else c.choices["literal"].ending
        )
        if expected != c.choices[m].ending:
            raise ValueError(f"Failed to reproduce {m} on {c.page}")
    return guesses


class Match(NamedTuple):
    """Keep all four read positions for one article and their program comparisons."""

    case: Case
    shown: rate.Votes
    blind: tuple[Choice, Choice]
    guesses: dict[str, Choice]

    def reference(self) -> Choice:
        """Give each field an agreed value or its missing marker."""
        a, b = self.blind
        return Choice(
            a.start if a.start == b.start else 0,
            a.spelling if a.spelling == b.spelling else "-",
        )

    def line(self) -> str:
        """Expose positioned records locally for independent checks."""
        c = self.case
        prefer = c.choices["prefer"]
        a, b = self.blind
        return "\t".join(
            map(
                str,
                (
                    c.page,
                    c.row,
                    c.column,
                    " ".join(prefer.left),
                    c.choices["author"].ending,
                    prefer.ending,
                    c.begin,
                    self.shown.a.begin,
                    self.shown.b.begin,
                    a.start,
                    b.start,
                    a.spelling,
                    b.spelling,
                ),
            )
        )


def collect() -> list[Match]:
    """Validate both assignments from their separate saved ledgers."""
    rows = cases("test")
    shown = rate.read(
        distinct(rows),
        "test",
        Path(rate.__file__).with_name("test.tsv").read_text(encoding="utf-8"),
    )
    blind = pack.read(rows, pack.SAVED.read_text(encoding="utf-8"))
    skip = omissions()
    patterns = load(WORK / "simple.mask", None)
    matches = []
    for c in rows:
        p = c.choices["prefer"]
        matches.append(Match(c, shown[p], blind[p.left], proposals(c, skip, patterns)))
    return matches


def panels(sample: list[Match]) -> Iterator[tuple[str, list[Match]]]:
    """Keep every page in the main result."""
    yield "all", sample
    first = {}
    for r in sample:
        first.setdefault(r.case.choices["prefer"].left, r)
    yield "distinct", list(first.values())
    for same in (True, False):
        yield (
            "hit" if same else "miss",
            [
                r
                for r in sample
                if (r.case.choices["author"] == r.case.choices["prefer"]) == same
            ],
        )
    yield "ordinary", [r for r in sample if not r.case.choices["author"].short()]
    yield "accepted", [r for r in sample if r.shown.accepted()]
    yield "otherwise", [r for r in sample if not r.shown.accepted()]


def compare(g: Choice, v: Choice) -> tuple[bool, bool, bool]:
    """Require a positive match, counting abstention as no hit."""
    start = g.start > 0 and g.start == v.start
    text = g.spelling != "-" and g.spelling == v.spelling
    return start, text, start and text


def report(name: str, data: list[Match]) -> None:
    """Retain all disagreements, missing references and individual votes."""
    print(name, len(data))
    for field in ("start", "spelling"):
        count = Counter()
        for r in data:
            a, b = r.blind
            positive = (
                (bool(a.start), bool(b.start))
                if field == "start"
                else (a.spelling != "-", b.spelling != "-")
            )
            same = a.start == b.start if field == "start" else a.spelling == b.spelling
            count["both"] += all(positive)
            count["neither"] += not any(positive)
            count["one"] += positive[0] != positive[1]
            count["same_positive"] += all(positive) and same
            count["disagree_positive"] += all(positive) and not same
        print(field, dict(count))
    print(
        "method offered agreed_start agreed_spelling agreed_pair start_a start_b spelling_a spelling_b"
    )
    for m in ("reference", *WRITERS):
        results = []
        for r in data:
            ref = r.reference()
            g = ref if m == "reference" else r.guesses[m]
            a, b = r.blind
            ca, cb = compare(g, a), compare(g, b)
            results.append(
                (g.spelling != "-", *compare(g, ref), ca[0], cb[0], ca[1], cb[1])
            )
        print(m, *(sum(k) for k in zip(*results, strict=True)))
    seen = Counter()
    for r in data:
        seen[
            (r.shown.start() == r.case.begin, r.reference().start == r.case.begin)
        ] += 1
    print("shown alone", sorted(seen.items()))
    for other in ("equal", "skip", "caps"):
        differences = Counter()
        for r in data:
            prefer = r.guesses["prefer"]
            rival = r.guesses[other]
            for position, (a, b) in enumerate(
                zip(
                    compare(prefer, r.reference()),
                    compare(rival, r.reference()),
                    strict=True,
                )
            ):
                if a != b:
                    differences[(position, a)] += 1
        print(
            "prefer vs",
            other,
            "wins/losses",
            *((differences[(j, True)], differences[(j, False)]) for j in range(3)),
        )


def ledger(sample: list[Match]) -> None:
    """Write per-page evidence in ignored storage only."""
    FOLDER.mkdir(exist_ok=True, parents=True)
    with (FOLDER / "boundaries.tsv").open("w", encoding="utf-8") as f:
        f.write(
            "page\trow\tcol\tleft\tauthor\tprefer\tstart\tshown_a\tshown_b\talone_a\talone_b\tspelling_a\tspelling_b\n"
        )
        for r in sample:
            f.write(r.line() + "\n")


if __name__ == "__main__":
    sample = collect()
    ledger(sample)
    for name, data in panels(sample):
        report(name, data)

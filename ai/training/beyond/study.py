"""Freeze prefix-only attempts and verify their training witnesses."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.beyond.run import Attempt, Frame, Window, Writer
from ai.training.completion.evaluate import key, longest
from ai.training.completion.index import ROOT
from ai.training.corpus.overlap import excluded

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.beyond.run import Sentence

OUT = ROOT / "beyond"
METHODS = ("hold", "move", "repeat", "position", "copy")
PANELS = ("one", "two", "test", "lead")
PAIRED = {"one", "two", "lead"}
# Indices in A, B, C, D for which a standalone use was not requested.
UNCONFIRMED: dict[str, tuple[int, ...]] = {
    "position": (0, 1, 2, 3),
    "length": (0, 1, 2, 3),
    "fixed": (2, 3),
    "first-position": (0,),
}


class Record(NamedTuple):
    """Keep failures as well as successes in the key."""

    case: str
    method: str
    prompt: str
    x: str
    y: str
    first: str
    second: str
    sites: str
    reuse: str

    @property
    def display(self) -> str:
        """The blinded view of the writing."""
        return f"{self.prompt}\t{self.first}\t{self.second}" if self.second else ""


def cases(writer: Writer, panel: str) -> Iterator[tuple[str, str]]:
    """Draw from visible openings alone, never selecting on subsequent words."""
    if panel in PAIRED:
        path = Path(__file__).with_name(panel + ".tsv")
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
            a, b = line.split("\t")
            first, second = a.split(), b.split()
            diff = [
                k
                for k, (x, y) in enumerate(zip(first, second, strict=True))
                if x.casefold() != y.casefold()
            ]
            if (
                len(diff) != 1
                or diff[0] > len(first) - 6
                or not 9 <= len(first) <= 16
                or (first[-1], second[-1]) != (".", ".")
                or any(not w.isalpha() for w in first[:-1] + second[:-1])
            ):
                raise ValueError(f"Invalid prompt pair {n}")
            yield f"{n:02}a", a
            yield f"{n:02}b", b
        return

    seen: set[str] = set()
    options: dict[str, list[tuple[str, int, str]]] = defaultdict(list)
    counts: Counter[str] = Counter()
    skip = excluded(panel)
    path = ROOT / "pg19" / (panel + ".txt")
    with (
        path.open(encoding="utf-8") as rows,
        path.with_suffix(".ids").open(encoding="utf-8") as ids,
    ):
        for j, (raw, doc) in enumerate(zip(rows, ids, strict=True)):
            book = doc.strip()
            if book in skip:
                continue
            counts["screened rows"] += 1
            fields = raw.split(maxsplit=16)
            if "." not in fields:
                continue
            cut = fields.index(".")
            if not 8 <= cut <= 15 or not all(v.isalpha() for v in fields[:cut]):
                continue
            counts["shape"] += 1
            prompt = " ".join(fields[: cut + 1])
            if prompt.casefold() in seen:
                continue
            seen.add(prompt.casefold())
            counts["distinct"] += 1
            if writer.table.contains(writer.table.encode(fields[:cut])):
                continue
            counts["absent"] += 1
            options[book].append((key(f"beyond{j}"), j, prompt))
    print(panel, dict(counts), len(options), "books", flush=True)
    for book, choices in sorted(options.items()):
        _, j, prompt = min(choices)
        yield f"{book}/{j}", prompt


def check(writer: Writer, sentence: Sentence, x: int) -> None:
    """Verify the exact alignment, legal row and independently observed use."""
    table = writer.table
    t = table.text
    body, sites, separate = sentence
    if len(sites) == 1:
        at = sites[0]
        if tuple(t[at : at + len(body) + 1]) != (*body, writer.period):
            raise ValueError("Incorrect copied sentence")
        return
    comma = body.index(writer.comma)
    left, right = body[:comma], body[comma + 2 :]
    if body[comma + 1] != writer.link or any(
        not 4 <= len(z) <= 8 for z in (left, right)
    ):
        raise ValueError("Invalid Collection boundary")
    for p, q, z in zip(sites, separate, (left, right), strict=True):
        start = max(table.starts[table.row(p)], p - 39)
        if x not in t[start:p] or tuple(t[p : p + 2]) != (writer.comma, writer.link):
            raise ValueError("Missing origin or comma")
        if q >= 0 and (
            writer.book(q) == writer.book(p)
            or tuple(t[q - 1 : q + len(z) + 1]) != (writer.period, *z, writer.period)
        ):
            raise ValueError("Missing separate occurrence")
    a, b = sites
    if (
        tuple(t[a - len(left) : a]) != left
        or t[a - len(left) - 1] not in {0, writer.period}
        or tuple(t[b + 2 : b + 3 + len(right)]) != (*right, writer.period)
    ):
        raise ValueError("Missing source Collection")
    for seq in (body, (*left, writer.link, *right)):
        if 4 * longest(table, list(seq)) > 3 * len(seq):
            raise ValueError("Overlong reused interval")


def record(
    writer: Writer, case: str, prompt: str, method: str, trial: Attempt
) -> Record:
    """Recheck the chosen words before exposing a single display for reading."""
    table = writer.table
    one, two = trial.first, trial.second
    trail: list[str] = []
    spans: list[int] = []
    if one:
        check(writer, one, trial.x)
        omitted = UNCONFIRMED.get(method, ())
        uses = one.separate + (two.separate if two else ())
        for j, v in enumerate(uses):
            if v < -1 or (v == -1) != (j in omitted):
                raise ValueError("Wrong Mobility control")
    if one and two:
        check(writer, two, trial.y if method in {"move", "repeat"} else trial.x)
        if method == "copy":
            if one.sites[0] + len(one.words) + 1 != two.sites[0]:
                raise ValueError("Discontinuous copy")
        else:
            if len({writer.book(k) for k in one.sites + two.sites}) != 4:
                raise ValueError("A book supplied two pieces")
            blocked = writer.distinctive(
                tuple(table.encode(prompt.split())) + one.words
            )
            if blocked.intersection(two.words) != (
                {trial.y} if method == "repeat" else set()
            ):
                raise ValueError("Unexpected repeated Mass")
        for sentence in (one, two):
            trail.append(",".join(map(str, sentence.sites + sentence.separate)))
            spans.append(longest(table, list(sentence.words)))
        spans.append(longest(table, [*one.words, writer.period, *two.words]))
    return Record(
        case,
        method,
        prompt,
        table.words[trial.x],
        table.words[trial.y],
        writer.display(one.words) if one else "",
        writer.display(two.words) if two else "",
        "/".join(trail),
        ",".join(map(str, spans)),
    )


def study(writer: Writer, panel: str) -> None:
    """Write an attempt ledger, including one row per missing method."""
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / (panel + ".tsv")).open("w", encoding="utf-8") as ledger:
        for name, prompt in cases(writer, panel):
            words = tuple(writer.table.encode(prompt.split()[:-1]))
            attempts = dict(writer.continue_from(words))
            for method in METHODS:
                trial = attempts.get(method, Attempt(0, 0, None))
                row = record(writer, name, prompt, method, trial)
                print(*row, sep="\t", file=ledger)
            ledger.flush()
            print(
                panel, name, sum(bool(z.second) for z in attempts.values()), flush=True
            )


def restrict(window: Window, sample: str) -> Window:
    """Keep only the piece lengths from one already generated sentence."""
    a, b = sample.split(" , ")
    return Window(
        window.x,
        window.support,
        {w: p for w, p in window.left.items() if len(w) == len(a.split())},
        {w: p for w, p in window.right.items() if len(w) == len(b.split()) - 2},
    )


def matched(writer: Writer, original: Record) -> Attempt:
    """Repeat the position control with all four piece lengths held fixed."""
    if not original.second:
        return Attempt(0, 0, None)
    x = writer.table.ids[original.x]
    window = writer.context(x)
    prior = tuple(writer.table.encode(original.prompt.split()[:-1]))
    one = writer.join(
        restrict(window, original.first),
        Frame(prior, set(), set(), mobile=False),
        named=True,
    )
    if not one:
        return Attempt(x, 0, None)
    frame = Frame(
        one.words[one.words.index(writer.comma) + 2 :],
        writer.distinctive(prior + one.words),
        {writer.book(p) for p in one.sites},
        mobile=False,
    )
    two = writer.join(restrict(window, original.second), frame, named=False)
    return Attempt(x, 0, one, two)


def control(writer: Writer, panel: str) -> None:
    """Run a separate length control after observing shorter mobile pieces."""
    path = OUT / f"{panel}.tsv"
    with (OUT / f"length-{panel}.tsv").open("w", encoding="utf-8") as ledger:
        for raw in path.read_text(encoding="utf-8").splitlines():
            original = Record(*raw.split("\t"))
            if original.method == "hold":
                trial = matched(writer, original)
                row = record(writer, original.case, original.prompt, "length", trial)
                print(*row, sep="\t", file=ledger, flush=True)
                print(panel, original.case, bool(row.second), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=("dev", *PANELS, "length"))
    args = parser.parse_args()
    source = Writer.open()
    if args.panel == "length":
        for name in PANELS:
            control(source, name)
    else:
        study(source, args.panel)

"""Challenge sealed replies with shortened prompts and recompute headline scores."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from csv import DictReader
from io import StringIO
from typing import TYPE_CHECKING

from ai.training.revisions.spell import audit, panels
from ai.training.revisions.spell.answer import Reader
from ai.training.revisions.spell.initials import Alphabet
from ai.training.revisions.spell.produce import (
    ACTIVE,
    ECHO,
    SETS,
    SPLITS,
    Books,
    Writer,
    files,
)
from ai.training.revisions.spell.seams import SPLIT

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.revisions.spell.panels import Cut, Row
    from ai.training.revisions.spell.produce import Files
    from ai.training.revisions.spell.spelling import Words

type Sample = dict[int, list[tuple[str, int, str]]]


def selection(folder: Path, limit: int) -> Sample:
    """Take evenly spaced ledger positions independently of the contents."""
    selected: Sample = defaultdict(list)
    for key in Books._fields:
        path = folder / f"{key}.tsv"
        with path.open(encoding="utf-8") as f:
            n = sum(1 for _ in f)
            f.seek(0)
            slots = min(n, limit)
            which = {(2 * t + 1) * n // (2 * slots) for t in range(slots)}
            for index, row in enumerate(f):
                if index in which:
                    r, j, _ = row.split("\t", 2)
                    selected[int(r)].append((key, int(j), row))
    return selected


def prompt(row: Row, reader: Reader, key: str, j: int, target: str) -> None:
    """Remove all future text, then substitute a different future with the same prefix."""
    head = row.new[:j]
    typed = key in {"partial", "join"}
    p = target.split("\t")[3] if typed else ""
    for extra in ("", "UNSEENTAIL"):
        streams = [StringIO() for _ in Books._fields]
        writer = Writer(reader, Books(*streams))
        rest = (p + extra,) if p or extra else ()
        evidence = writer.paragraph(row.r, row.old, head + rest)
        if list(evidence[: j + 1]) != list(row.origins[: j + 1]):
            raise ValueError((row.r, j, key, "Future changed a position"))
        start = f"{row.r}\t{j}\t"
        replies = streams[Books._fields.index(key)].getvalue().splitlines(keepends=True)
        if [line for line in replies if line.startswith(start)] != [target]:
            raise ValueError((row.r, j, key, "Future changed a reply"))


def challenge(paths: Files, limit: int) -> Counter[str]:
    """Return how many cuts in each ledger passed both tests."""
    selected = selection(paths.dest, limit)
    totals: Counter[str] = Counter()
    reader = Reader(paths.catalog)
    for row in panels.rows(paths):
        for key, j, line in selected.pop(row.r, ()):
            prompt(row, reader, key, j, line)
            totals[key] += 1
    if selected:
        raise ValueError("Unknown paragraph number in ledger")
    return totals


def intact(x: Words, start: int, *front: str) -> Words:
    """Output up to six tokens, including a possibly earlier End."""
    return (*front, *x[start : start + 6], "")[:6]


def score(answers: Words, reference: Words) -> tuple[int, int, int, int]:
    """Rank a sequence by the first index of disagreement."""
    matching = 0
    for guess, actual in zip(answers, reference, strict=False):
        if guess != actual:
            break
        matching += 1
    return (
        int(matching > 0),
        int(matching > 1 and reference[1] != ""),
        int(matching == 6 and reference[5] != ""),
        int(matching == len(reference)),
    )


def decoded(q: Cut, link: Alphabet) -> Words:
    """Read the planned count of successive changed initials independently."""
    count = int(q.body[-1])
    words = q.row.old[q.i : q.i + count]
    done = [link.link[w[0]] + w[1:] for w in words]
    return intact(q.row.old, q.i + count, *done)


def decode(
    row: Row, ledgers: dict[str, panels.Ledger], link: Alphabet
) -> tuple[dict[int, Words], dict[int, Words]]:
    """Rebuild both main answers directly from cut fields and old text."""
    control: dict[int, Words] = {}
    for q in ledgers["carry"].for_row(row):
        x, y = row.old[q.i - 1], row.new[q.j - 1]
        if not row.origins[q.j] or (len(x) >= 3 and x[1:] == y[1:]):
            control[q.j] = intact(row.old, q.i)
    revised = dict(control)
    for q in ledgers["boundary"].for_row(row):
        if q.body[-1][ECHO.index("strict")] == "1":
            y = q.body[7].split()
            replaced = len(q.body[6].split())
            revised[q.j] = intact(row.old, q.i + replaced, *y)
    for q in ledgers["initial"].for_row(row):
        revised[q.j] = decoded(q, link)
    for q in ledgers["split"].for_row(row):
        revised[q.j] = tuple(q.body[4 + SPLIT.index("once")].split(" "))
        remaining = row.old[q.i][len(q.body[0]) :]
        strip = (
            ()
            if remaining[0].isalpha()
            else tuple(w for w in (remaining[:1], remaining[1:]) if w)
        )
        control[q.j] = intact(row.old, q.i + 1, *strip)
    return control, revised


def check_totals(paths: Files) -> tuple[int, ...]:
    """Check every copy origin and revised continuation using independent scores."""
    ledgers = {
        key: panels.Ledger(paths.dest / (key + ".tsv"))
        for key in ("carry", "initial", "split", "boundary")
    }
    link = Alphabet(paths.catalog)
    tally = {"control": [0] * 4, "revised": [0] * 4, "copy": [0] * 4}
    n = n2 = n6 = 0
    for row in panels.rows(paths):
        control, revised = decode(row, ledgers, link)
        for j, site in enumerate(audit.positions(row.old, row.new)):
            available = site.width or site.beginning
            expect = site.pos + 1 if available else 0
            if site.anchored:
                expect += ACTIVE
            if row.origins[j] != expect:
                raise ValueError((row.r, j, "Wrong position"))
            literal = intact(row.old, site.pos) if available else ()
            target = intact(row.new, j)
            for name, reply in (
                ("copy", literal),
                ("control", control.get(j, literal)),
                ("revised", revised.get(j, literal)),
            ):
                for i, inc in enumerate(score(reply, target)):
                    tally[name][i] += inc
            n += 1
            n2 += j + 2 <= len(row.new)
            n6 += j + 6 <= len(row.new)
    with (paths.dest / "unconditional.tsv").open(encoding="utf-8") as f:
        scores = {
            line[0]: tuple(map(int, line[1:]))
            for line in (row.strip().split("\t") for row in list(f)[1:])
        }
    for k, values in tally.items():
        if (n, n2, n6, *values) != scores[k]:
            raise ValueError((k, scores[k], values))
    return (n, n2, n6, *tally["copy"], *tally["control"], *tally["revised"])


def report(path: Path) -> int:
    """Check denominators, paired changes and all marginal sums without the source."""
    data: dict[tuple[str, str, str], dict[str, int]] = {}
    with path.open(encoding="utf-8") as f:
        for row in DictReader(f, delimiter="\t"):
            group = row.pop("group") + row.pop("divide", "")
            key = group, row.pop("trial"), row.pop("base")
            if key in data:
                raise ValueError((path, key, "Duplicate contrast"))
            data[key] = {k: int(v) for k, v in row.items()}
    lookup: dict[tuple[str, str], dict[str, int]] = {}
    for (group, trial, _), d in data.items():
        if not (
            0 <= d["six"] <= d["two"] <= d["one"] <= d["n"]
            and d["six"] <= d["full"] <= d["one"]
            and d["up"] + d["down"] <= d["pages"] <= d["n"]
            and d["up6"] + d["down6"] <= d["pages"]
            and d["win"] + d["lose"] <= d["changed"] <= d["n"]
            and d["win6"] + d["lose6"] <= d["n6"] <= d["n2"] <= d["n"]
        ):
            raise ValueError((path, group, trial, "Inconsistent totals"))
        lookup.setdefault((group, trial), d)
    for (group, trial, base), d in data.items():
        a, b = lookup[(group, trial)], lookup[(group, base)]
        if any(a[key] != b[key] for key in ("n", "n2", "n6", "pages")):
            raise ValueError((path, group, "Different denominators"))
        for k, suffix in (("one", ""), ("six", "6")):
            if a[k] - b[k] != d["win" + suffix] - d["lose" + suffix]:
                raise ValueError((path, group, trial, base, "Unbalanced paired scores"))
    return len(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument("kind", choices=SETS)
    parser.add_argument("--limit", type=int, default=128)
    parser.add_argument("--every-cut", action="store_true")
    args = parser.parse_args()
    where = files(args.split, args.kind)
    for trial, amount in sorted(challenge(where, args.limit).items()):
        print(trial, amount, sep="\t")
    for filename in sorted(where.dest.glob("*.counts.tsv")):
        print(filename.name, report(filename), sep="\t")
    if args.every_cut:
        print("checked", *check_totals(where), sep="\t")

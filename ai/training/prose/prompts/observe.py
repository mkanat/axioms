"""Take unsigned counts and position counts without knowing the preferred assignments."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.live.engine import Reader
from ai.training.prose.prompts import locations
from ai.training.prose.prompts.audit import DIRECT, bundle
from ai.training.prose.prompts.masked import BLIND, KEY, TASKS, problems
from ai.training.prose.prompts.stream import digest
from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.prompts.masked import Problem

COLUMNS = (
    "exact",
    "occurrences",
    "reverse",
    "absolute",
    "shorter",
    "longer",
    "beside",
    "adjacent",
    "paragraph",
    "article",
    "ordered",
    "conditioned",
    "two",
    "bridge",
    "matched",
    "equal",
)
MARGINS = ("pages", "tokens")
OBSERVED = (
    "ids.tsv",
    "literal.tsv",
    "counts.tsv",
    locations.LEXICAL_IDS.name,
    locations.LEXICAL.name,
)
type Cells = tuple[int, int, int, int]
type Matrix = dict[str, Cells]


class Query(NamedTuple):
    """Read d as the distance to a proposed answer on the right."""

    d: int
    x: int
    y: int
    u: int
    v: int
    previous: int
    before: int
    after_x: int
    after_y: int
    start_at_anchors: int


def count_word(reader: Reader, word: int) -> int:
    """Recover frequencies from the offsets into the posting lists."""
    return (
        reader.counts[word + 1] - reader.counts[word]
        if word < reader.names.known
        else 0
    )


def encode(reader: Reader, task: Problem) -> tuple[list[Query], Matrix]:
    """Obtain exact contiguous extensions independently of the column scan."""
    a, b = [tuple(reader.names.number(w) for w in p) for p in (task.left, task.right)]
    u, v = reader.names.number(task.a), reader.names.number(task.b)
    witnesses = [reader.inspect((*p, z)).one for p in (a, b) for z in (u, v)]
    f, g, h, j = witnesses
    literal = {
        "width": (f.width, g.width, h.width, j.width),
        "sites": (f.sites, g.sites, h.sites, j.sites),
        "pages": (f.pages, g.pages, h.pages, j.pages),
    }

    def cost(x: int, y: int) -> int:
        return sum(count_word(reader, w) for w in {x, y})

    places = []
    for d in range(1, len(a) + 1):
        x, y = a[-d], b[-d]
        n = -d + 1 if d > 1 else -1
        trigger = int(cost(x, y) < cost(u, v))
        places.append(Query(d, x, y, u, v, a[-1], a[-2], a[n], b[n], trigger))
    return places, literal


def prepare(reader: Reader, folder: Path) -> int:
    """Release one query per visible column, including unchanged positions."""
    i = 0
    with (
        (folder / "ids.tsv").open("w", encoding="utf-8") as ids,
        (folder / "literal.tsv").open("w", encoding="utf-8") as literal,
    ):
        for problem in problems():
            places, stats = encode(reader, problem)
            for k, cells in stats.items():
                print(problem.code(), k, *cells, sep="\t", file=literal)
            for q in places:
                print(i, *q, file=ids, sep="\t")
                i += 1
    return i


def matrices(file: Path, labels: tuple[str, ...]) -> Iterator[tuple[str, Matrix]]:
    """Require all four cells in every contrast and guard against truncation."""
    with file.open(encoding="utf-8") as lines:
        while True:
            key = ""
            values: Matrix = {}
            for j, label in enumerate(labels):
                row = next(lines, "")
                if not row and not j:
                    return
                code, found, *raw = row.strip().split("\t")
                x, y, u, v = map(int, raw)
                if label != found or min(x, y, u, v) < 0 or (j and code != key):
                    raise ValueError((code, label))
                values[label] = (x, y, u, v)
                key = code
            yield key, values


def check(q: Query, rows: Matrix) -> None:
    """Check structural identities of the matrices before opening the key."""
    for j in range(4):
        values = {k: row[j] for k, row in rows.items()}
        a, b = rows["pages"][j // 2], rows["pages"][2 + j % 2]
        if not (
            values["equal"]
            <= values["matched"]
            <= values["exact"]
            <= values["occurrences"]
            and values["two"] <= values["conditioned"] <= values["exact"]
            and values["bridge"] <= values["conditioned"]
            and values["exact"]
            <= values["ordered"]
            <= values["paragraph"]
            <= values["article"]
            <= min(a, b)
            and max(values["exact"], values["reverse"])
            <= values["absolute"]
            <= values["paragraph"]
            and values["absolute"] <= values["exact"] + values["reverse"]
            and max(values["shorter"], values["longer"])
            <= values["beside"]
            <= values["paragraph"]
            and values["beside"] <= values["shorter"] + values["longer"]
            and values["adjacent"] <= values["ordered"]
            and values["occurrences"]
            <= min(rows["tokens"][j // 2], rows["tokens"][2 + j % 2])
        ):
            raise ValueError((q.d, j, rows))
        if q.d == 1 and not (
            values["exact"] == values["adjacent"] == values["conditioned"]
        ):
            raise ValueError(("last Mass", j, rows))
        if q.x == q.y and any(
            row[j] != row[j % 2]
            for name, row in rows.items()
            if name not in {*MARGINS, "bridge"}
        ):
            raise ValueError(("one spelling", j, rows))


def verify(reader: Reader, folder: Path, expected: int) -> None:
    """Compare independent token totals for each requested spelling."""
    data = matrices(folder / "counts.tsv", COLUMNS + MARGINS)
    n = 0
    with (folder / "ids.tsv").open(encoding="utf-8") as inp:
        for (k, matrix), line in zip(data, inp, strict=True):
            code, *fields = line.split()
            if int(k) != n or code != k:
                raise ValueError("Out of order")
            q = Query(*map(int, fields))
            check(q, matrix)
            for t, seen in zip((q.x, q.y, q.u, q.v), matrix["tokens"], strict=True):
                actual = count_word(reader, t)
                if actual != seen:
                    raise ValueError(("frequency", t, actual, seen))
            n += 1
    if n != expected:
        raise ValueError("Incomplete observation")


def record(folder: Path) -> dict[str, str]:
    """Include the earlier open-answer seal before inspecting any labels."""
    hashes = {
        "open": digest(DIRECT / "seal.json"),
        "masked": digest(BLIND),
        "assignments": digest(KEY),
        "locations": digest(locations.UNNAMED),
        "location_labels": digest(locations.PREFERENCES),
    }
    for name in OBSERVED:
        hashes[name] = digest(folder / name)
    return hashes


def run() -> None:
    """Write the observation ledger to a fresh directory and seal it after the scan."""
    bundle()
    with TemporaryDirectory(dir=TASKS) as temp:
        folder = Path(temp)
        with Reader() as reader:
            count = prepare(reader, folder)
            links = folder / locations.LEXICAL_IDS.name
            locations.counts(reader, links)
            print(count, "positions", flush=True)
            binary = compile_program("prompts/observe", reader.base)
            subprocess.run(
                [
                    binary,
                    reader.base,
                    folder / "ids.tsv",
                    folder / "counts.tsv",
                    links,
                    folder / locations.LEXICAL.name,
                ],
                check=True,
            )
            verify(reader, folder, count)
        hashes = record(folder)
        for name in OBSERVED:
            (folder / name).replace(TASKS / name)
        (folder / "seal.json").write_text(
            json.dumps(hashes, sort_keys=True, indent=2) + "\n", encoding="utf-8"
        )
        (folder / "seal.json").replace(TASKS / "seal.json")
    print(digest(TASKS / "seal.json"), "observations")


if __name__ == "__main__":
    run()

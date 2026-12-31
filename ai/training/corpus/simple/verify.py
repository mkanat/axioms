"""Cross-check the paired corpus against source columns and literal texts."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from contextlib import ExitStack
from importlib import import_module
from itertools import pairwise
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus import encyclopedia
from ai.training.corpus.articles.prepare import RAW
from ai.training.corpus.prepare import ROOT
from ai.training.corpus.simple.pair import COHORTS, EVALUATION, TRAINING, Pair, folder
from ai.training.corpus.simple.source import DEST, PROPS, SIMPLE

if TYPE_CHECKING:
    from collections.abc import Iterator


class Identity(NamedTuple):
    """The independent join of the original titles to both item assignments."""

    sid: int
    item: str
    en_title: str
    simple_title: str
    marked: bool


def extract(path: Path) -> None:
    """Read both property names by delimiting fields, independently of the regular expressions."""
    items: dict[int, str] = {}
    marked: set[int] = set()
    with gzip.open(PROPS.path, "rb") as rows:
        for row in rows:
            chunks = row.split(b",'wikibase_item','")
            for left, right in pairwise(chunks):
                page = int(left.rsplit(b"(", 1)[1])
                if page in items:
                    raise ValueError("Repeated Wikidata assignment")
                items[page] = right.partition(b"'")[0].decode("ascii")
            marked.update(
                int(left.rsplit(b"(", 1)[1])
                for left in row.split(b",'disambiguation',")[:-1]
            )
    with path.open("w", encoding="ascii") as output:
        for page in items.keys() | marked:
            output.write(f"{page}\t{items.get(page, '')}\t{int(page in marked)}\n")


def identities() -> dict[int, Identity]:
    """Use a relational join on the two raw sources without consulting the emitted title files."""
    db = import_module("duckdb")
    files = [
        str(RAW / s.split()[1]) for s in encyclopedia.MANIFEST.read_text().splitlines()
    ]
    labels = [
        str(ROOT / "descriptions" / f"{part}.entities") for part in encyclopedia.SPLITS
    ]
    with (
        TemporaryDirectory(dir=DEST) as tmp,
        db.connect(
            config={"threads": 1, "memory_limit": "420MB", "temp_directory": tmp}
        ) as reader,
    ):
        tab = Path(tmp) / "metadata.tsv"
        extract(tab)
        reader.execute(
            """CREATE TEMP TABLE simple AS
               WITH props AS (
                 SELECT *, count(*) OVER (PARTITION BY item) AS copies
                 FROM read_csv(?, header=false, delim='\t',
                       columns={'sid':'INTEGER','item':'VARCHAR','marked':'BOOLEAN'}))
               SELECT id::INTEGER sid, title, item, copies, coalesce(marked,false) AS marked
               FROM read_parquet(?) LEFT JOIN props ON id::INTEGER=props.sid""",
            [str(tab), str(SIMPLE.path)],
        )
        reader.execute(
            """CREATE TEMP TABLE exact AS
               SELECT id::INTEGER page, title FROM read_parquet(?)
               WHERE title IN (SELECT title FROM simple)""",
            [files],
        )
        reader.execute(
            """CREATE TEMP TABLE english AS
               SELECT page, NULLIF(item,'-') AS item
               FROM read_csv(?,header=false, delim='\t',
                     columns={'page':'INTEGER','revision':'VARCHAR','item':'VARCHAR'})
               WHERE page IN (SELECT page FROM exact) OR item IN (SELECT item FROM simple)""",
            [labels],
        )
        print("same title by Simple disambiguation, total, agree, disagree, missing")
        for row in reader.execute(
            """SELECT marked, count(*),
                      count(*) FILTER (WHERE s.item=e.item),
                      count(*) FILTER (WHERE s.item<>e.item),
                      count(*) FILTER (WHERE s.item IS NULL OR e.item IS NULL)
               FROM simple s JOIN exact USING(title) LEFT JOIN english e USING(page)
               GROUP BY marked ORDER BY marked"""
        ).fetchall():
            print(*row, flush=True)
        reader.execute(
            """WITH eligible AS (
                 SELECT min(page) page, item FROM english
                 GROUP BY item HAVING count(*)=1)
               SELECT page, sid, item, p.title, s.title, marked
               FROM read_parquet(?) p JOIN eligible ON p.id::INTEGER=eligible.page
               JOIN simple s USING(item) WHERE copies=1""",
            [files],
        )
        found: dict[int, Identity] = {}
        while block := reader.fetchmany(1000):
            for page, *values in block:
                if page in found:
                    raise ValueError("Repeated ordinary English page")
                found[page] = Identity(*values)
    n = len(found)
    if n != len({a.sid for a in found.values()}) or n != len(
        {a.item for a in found.values()}
    ):
        raise ValueError("Reused Simple or topic identity")
    print(n, "unique candidates before original introduction exclusions", flush=True)
    return found


def route(page: int) -> tuple[str, str]:
    """Compute both assignments directly from the printed convention."""
    a = int(hashlib.sha256(str(page).encode()).hexdigest(), 16) % 100
    b = int(hashlib.sha256(f"simple:{page}".encode()).hexdigest(), 16) % 100
    original = ("dev", "test")[a] if a < 2 else "train"
    if original != "train":
        return original, original
    return original, ("reserve" if b < 10 else "calibrate" if b < 15 else "train")


def roster(parts: tuple[str, ...]) -> set[int]:
    """Compare every assigned metadata record, including first and last rows."""
    joined = identities()
    kept: dict[int, tuple[str, int]] = {}
    for old in encyclopedia.SPLITS:
        with (encyclopedia.DEST / f"{old}.ids").open("rb") as ids:
            for i, line in enumerate(ids):
                page = int(line)
                if page in joined:
                    origin, part = route(page)
                    if origin != old or page in kept:
                        raise ValueError("Bad page split")
                    kept[page] = (part, i)
    print(len(kept), "retained unique pairs across all partitions", flush=True)
    wanted = {p for p, (part, _) in kept.items() if part in parts}
    expect: set[int] = set()
    for base, part, cohort in sets(parts):
        last = 0
        with (
            (base / f"{part}.meta").open(encoding="utf-8") as meta,
            (base / f"{part}.marks").open(encoding="ascii") as flags,
        ):
            for line, flag in zip(meta, flags, strict=True):
                row = Pair.read(line)
                wanted.remove(row.en)
                found = joined[row.en]
                saved = Identity(
                    row.simple,
                    f"Q{row.item}",
                    row.en_title,
                    row.simple_title,
                    bool(int(flag)),
                )
                if (
                    row.simple <= last
                    or saved != found
                    or (cohort == "same") != (found.en_title == found.simple_title)
                    or row.original != route(row.en)[0]
                    or kept[row.en] != (part, row.ordinal)
                ):
                    raise ValueError("Misplaced pair")
                last = row.simple
                expect.add(row.simple)
    if wanted:
        raise ValueError("Missing articles")
    return expect


def sets(parts: tuple[str, ...]) -> Iterator[tuple[Path, str, str]]:
    """List the directories in screen order."""
    for part in parts:
        for name in COHORTS:
            yield folder(DEST, name), part, name


def body_digests(members: set[int]) -> dict[int, str]:
    """Compute the source digest of each selected article directly in DuckDB."""
    db = import_module("duckdb")
    with (
        TemporaryDirectory(dir=DEST) as tmp,
        db.connect(
            config={"threads": 1, "memory_limit": "420MB", "temp_directory": tmp}
        ) as reader,
    ):
        reader.execute(
            """SELECT id::INTEGER, sha256(text) FROM read_parquet(?)
             WHERE id::INTEGER IN (SELECT unnest(?::INTEGER[]))""",
            [str(SIMPLE.path), list(members)],
        )
        data = dict(reader.fetchall())
    if data.keys() != members:
        raise ValueError("Inexact source membership")
    return data


def stream(base: Path, part: str, *fields: str) -> Iterator[tuple[bytes, ...]]:
    """Enforce aligned records and a single terminal LF per field."""
    with ExitStack() as stack:
        files = [stack.enter_context((base / f"{part}.{f}").open("rb")) for f in fields]
        for row in zip(*files, strict=True):
            if any(not cell.endswith(b"\n") for cell in row):
                raise ValueError("Missing LF")
            yield tuple(cell[:-1] for cell in row)


def contains(a: tuple[bytes, ...], b: tuple[bytes, ...], n: int) -> bool:
    """Check one proposed common width by enumerating its literal windows."""
    if n < 0 or n > min(len(a), len(b)):
        return False
    widths = {a[i : i + n] for i in range(len(a) - n + 1)}
    return any(b[i : i + n] in widths for i in range(len(b) - n + 1))


def fold(text: bytes) -> bytes:
    """Use complete case-folded byte strings as keys here, including punctuation."""
    return text.decode().casefold().encode()


class Records:
    """Validate all five first-witness columns against uncompressed prior passages."""

    def __init__(self) -> None:
        """Initialize separate maps for openings, paragraphs and whole pages."""
        self.opens: dict[bytes, bytes] = {}
        self.rows: dict[bytes, bytes] = {}
        self.books: dict[tuple[bytes, ...], bytes] = {}

    def check(
        self, a: bytes, b: bytes, body: tuple[bytes, ...], stored: bytes, witness: bytes
    ) -> tuple[bool, bool]:
        """Compare the maximum reported run and next width directly."""
        x, y = tuple(a.split()), tuple(b.split())
        run = int(stored.split(b"\t")[7])
        if not contains(x, y, run) or contains(x, y, run + 1):
            raise ValueError("Wrong continuous agreement")
        clean = bool(a and b and a not in self.rows and b not in self.rows)
        support = [
            table.get(k, b"-") for table in (self.opens, self.rows) for k in (a, b)
        ]
        support.append(self.books.get(body, b"-"))
        counts = (sum(s in self.rows for s in body), int(a == b), run, int(clean))
        if stored != b"\t".join([*support, *(str(n).encode() for n in counts)]):
            raise ValueError("Wrong overlap record")
        for k in (a, b):
            if k:
                self.opens.setdefault(k, witness)
                self.rows.setdefault(k, witness)
        if any(body):
            self.books.setdefault(body, witness)
            for s in body:
                if s:
                    self.rows.setdefault(s, witness)
        return clean, bool(run and run == len(y))


def check_simple(parts: tuple[str, ...], digests: dict[int, str]) -> None:
    """Retokenize the original text and reconstruct the chronological duplicate ledger."""
    prior = Records()
    fields = ("meta", "en.txt", "simple.txt", "simple.jsonl", "spans", "overlap")
    for base, part, cohort in sets(parts):
        kept = []
        contained = 0
        start = 0
        with (base / f"{part}.simple.all").open("rb") as lines:
            rows = stream(base, part, *fields)
            for i, (meta, a, b, raw, span, record) in enumerate(rows):
                page = int(meta.split(b"\t", 2)[1])
                text: str = json.loads(raw)
                if digests.pop(page) != hashlib.sha256(text.encode()).hexdigest():
                    raise ValueError("Simple source mismatch")
                body = tuple(
                    encyclopedia.tokenize(s).encode()
                    for s in text.split("\n")
                    if s.strip()
                )
                stop = start + len(body)
                if span != f"{start}\t{stop}".encode() or b != (
                    body[0] if body else b""
                ):
                    raise ValueError("Simple boundary mismatch")
                if any(lines.readline() != s + b"\n" for s in body):
                    raise ValueError("Simple paragraph mismatch")
                start = stop
                clean, source = prior.check(
                    fold(a),
                    fold(b),
                    tuple(map(fold, body)),
                    record,
                    f"{cohort}/{part}/{i}".encode(),
                )
                contained += source
                if clean:
                    kept.append(i)
            if lines.read(1):
                raise ValueError("Unclaimed paragraphs")
        with (base / f"{part}.clean").open("rb") as subset:
            if kept != list(map(int, subset)):
                raise ValueError("Incorrect exposure screen")
        print(
            cohort,
            part,
            len(kept),
            "clean,",
            contained,
            "Simple openings inside ordinary opening",
            flush=True,
        )
    if digests:
        raise ValueError("Unverified pages")


def check_english(parts: tuple[str, ...]) -> None:
    """Verify every ordinary lead, its title and every legacy witness in one sequential pass."""
    expected: dict[tuple[str, int], tuple[int, bytes, bytes]] = {}
    legacy: dict[bytes, int] = {}
    for base, part, _ in sets(parts):
        for meta, lead, simple, old in stream(
            base, part, "meta", "en.txt", "simple.txt", "legacy"
        ):
            p = Pair.read(meta.decode() + "\n")
            expected[(p.original, p.ordinal)] = (
                p.en,
                encyclopedia.tokenize(p.en_title).encode(),
                lead,
            )
            if legacy.setdefault(fold(simple), int(old)) != int(old):
                raise ValueError("Inconsistent duplicate witnesses")
    n = len(expected)
    for original in sorted({s for s, _ in expected}):
        for i, (page, title, lead) in enumerate(
            stream(encyclopedia.DEST, original, "ids", "titles", "txt")
        ):
            key = original, i
            if key in expected and expected.pop(key) != (int(page), title, lead):
                raise ValueError("Misassigned ordinary lead")
            if (
                original == "train"
                and (value := legacy.pop(fold(lead), None)) is not None
                and value != int(page)
            ):
                raise ValueError("Missing or wrong legacy witness")
    if expected or any(legacy.values()):
        raise ValueError("Invented page or witness")
    print(n, "ordinary introductions and legacy checks passed", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("development", "evaluation"))
    args = parser.parse_args()
    splits = TRAINING if args.phase == "development" else (*TRAINING, *EVALUATION)
    check_simple(splits, body_digests(roster(splits)))
    check_english(splits)

"""Repeat the same development prompts with more witnesses or more alternative terms."""

from __future__ import annotations

import subprocess
from array import array
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.meaning.evidence import SIZES
from ai.training.revisions.meaning.positions import DATA, ROW, build

if TYPE_CHECKING:
    from collections.abc import Iterator

DIR = DATA / "size"
TRAIN = DATA / "train"
DEV = DATA / "dev"
METHODS = ("common", "ranked", "near", "wrong", "all_plain", "all_columns")
HEADER = ("x", "same", "adjacent", "observed", *METHODS)
CLOSURES = ("sample", "more")
GROUPS = range(3)
SIZES_DRAW = (3, 30, 100)


def bucket(page: int) -> int:
    """Keep every eligible exchange on the same article together."""
    digest = sha256(f"growth/{page}".encode()).digest()
    return int.from_bytes(digest[:8]) % 300


def key(x: int, y: int) -> int:
    """Associate both directions with one alternative."""
    return (min(x, y) << 32) + max(x, y)


class Sample(NamedTuple):
    """A nested subset of one of three disjoint groups."""

    group: int
    width: int

    @property
    def name(self) -> str:
        """A stable file stem independent of the data."""
        return f"g{self.group}-{self.width}"

    @property
    def buckets(self) -> range:
        """Take 3, 30 or 100 of the 300 page buckets."""
        start = self.group * 100
        return range(start, start + self.width)


def samples() -> Iterator[Sample]:
    """Increase the number of pages within each disjoint third."""
    for g, n in product(GROUPS, SIZES_DRAW):
        yield Sample(g, n)


class Record(NamedTuple):
    """The actual sizes of one inventory."""

    pages: int
    rows: int
    pairs: int


class Inventory:
    """Build paired restricted and enhanced evidence from only observed edits."""

    def __init__(self, folder: Path) -> None:
        """Label each row with an article draw and unordered exchange."""
        self.rows = mapped(folder / "edits")
        self.keys: array[int] = array("Q")
        self.labels: array[int] = array("H")
        self.totals: Counter[int] = Counter()
        prior = 0
        k = 0
        for page, x, y, *_ in ROW.iter_unpack(self.rows):
            if page != prior:
                prior = page
                k = bucket(int(page))
                self.totals[k] += 1
            self.labels.append(k)
            self.keys.append(key(int(x), int(y)))

    def write(self, sample: Sample, small: Path, large: Path) -> tuple[Record, Record]:
        """Restrict the larger evidence to the exact pairs admitted by the small sample."""
        allowed = sample.buckets
        selected = {
            x for x, k in zip(self.keys, self.labels, strict=True) if k in allowed
        }
        extra = 0
        prior = 0
        with small.open("wb") as first, large.open("wb") as second:
            for i, (x, k) in enumerate(zip(self.keys, self.labels, strict=True)):
                if x not in selected:
                    continue
                data = self.rows[ROW.size * i : ROW.size * (i + 1)]
                page = int.from_bytes(data[:4], "little")
                if page != prior:
                    extra += 1
                    prior = page
                second.write(data)
                if k in allowed:
                    first.write(data)
        n = sum(self.totals[i] for i in allowed)
        return (
            Record(n, small.stat().st_size // ROW.size, len(selected)),
            Record(extra, large.stat().st_size // ROW.size, len(selected)),
        )


def projection(path: Path) -> Iterator[str]:
    """Retain only direct methods with equal coverage, and check every declared answer."""
    with path.open(encoding="ascii") as f:
        labels = next(f).split()
        select = [labels.index(k) for k in HEADER]
        yield " ".join(HEADER)
        for line in f:
            words = line.split()
            values = [words[i] for i in select]
            if any((y == "0") != (values[3] == "0") for y in values[4:]):
                raise ValueError("Unequal direct coverage")
            yield " ".join(values)


def candidates(folder: Path) -> array[int]:
    """Return the sorted exact alternative pairs after recounting."""
    with mapped(folder / "arcs") as data:
        return array(
            "Q", (key(int(r[0]), int(r[1])) for r in SIZES["arcs"].iter_unpack(data))
        )


class Replay:
    """Compile the frozen counter and writer without modifying either."""

    def __init__(self, work: Path, training: Path, queries: Path) -> None:
        """Supply full names only as stable term addresses."""
        self.counter = build("count", work)
        self.writer = build("write", work)
        self.training = training
        self.queries = queries
        self.direct = work / "direct"
        self.direct.mkdir()
        for name in ("samples", "pathways"):
            (self.direct / name).touch()
        with (training / "centers").open("rb") as f:
            size = sum(1 for _ in f)
        with (self.direct / "ranges").open("wb") as f:
            f.truncate(8 * (size + 1))

    def run(self, folder: Path, output: Path) -> array[int]:
        """Issue the original direct requests with no stored indirect or ordinary uses."""
        if folder != self.training:
            (folder / "centers").symlink_to((self.training / "centers").resolve())
            subprocess.run(
                [self.counter, folder], stdout=subprocess.DEVNULL, check=True
            )
        for label in ("arcs", "edits"):
            link = self.direct / label
            link.unlink(missing_ok=True)
            link.symlink_to((folder / label).resolve())
        path = self.direct / "answers"
        with self.queries.open("rb") as raw, path.open("wb") as out:
            subprocess.run(
                [self.writer, self.direct], stdin=raw, stdout=out, check=True
            )
        output.write_text("\n".join(projection(path)) + "\n", encoding="ascii")
        return candidates(folder)


def run(sample: Sample, data: Inventory, reader: Replay) -> None:
    """Ensure identical alternative inventories even as additional evidence arrives."""
    with TemporaryDirectory(dir=DIR) as tmp:
        first = Path(tmp) / "small"
        second = Path(tmp) / "larger"
        first.mkdir()
        second.mkdir()
        small, extra = data.write(sample, first / "edits", second / "edits")
        prefix = DIR / sample.name
        a = reader.run(first, prefix.with_suffix(".sample"))
        b = reader.run(second, prefix.with_suffix(".more"))
        if a != b or len(a) != small.pairs:
            raise ValueError("Candidate inventory changed")
        with prefix.with_suffix(".pairs").open("wb") as f:
            a.tofile(f)
        print(sample.name, *small, *extra, flush=True)


def main() -> None:
    """Compare each fraction with an exactly replayed full direct study."""
    DIR.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=DIR) as tmp:
        replay = Replay(Path(tmp), TRAIN, DEV / "questions")
        pairs = replay.run(TRAIN, DIR / "full")
        if (DIR / "full").read_text(encoding="ascii").splitlines() != list(
            projection(DEV / "answers")
        ):
            raise ValueError("Failed to reproduce original direct answers")
        with (DIR / "full.pairs").open("wb") as f:
            pairs.tofile(f)
        data = Inventory(TRAIN)
        print("full", data.totals.total(), len(data.keys), len(pairs), flush=True)
        for sample in samples():
            run(sample, data, replay)


if __name__ == "__main__":
    main()

"""Measure independent uses and place rival assignments before consulting a lexicon."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.positions import entries
from ai.training.simple.mobility.train import HOME, OUT, SOURCE, freeze, token_rows

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.simple.mobility.positions import Entry

type Key = tuple[str, str]
type Table = dict[Key, dict[str, int]]
type Site = tuple[int, str]
type Anchors = dict[Key, set[Site]]

HERE = OUT / "elsewhere-data"
KINDS = ("plain", "position", "frequency", "both")
TABLES = (
    "paired",
    "weak",
    "skip1",
    "skip3",
    "swapped",
    "mutual",
    "matched",
    "hidden",
    "matched-hidden",
    "strict",
    "matched-strict",
    "wrong",
)


def spelling(e: Entry) -> Key:
    """Index the same placement across the different procedures."""
    return (" ".join(e.x), " ".join(e.y))


def lexicons() -> dict[str, list[Entry]]:
    """Find all training tables whose choices are to be checked."""
    result = {}
    for name in TABLES:
        directory = OUT if name in {"paired", "weak"} else OUT / name
        result[name] = entries(
            directory / ("weak.tsv" if name == "weak" else "exchanges.tsv")
        )
    return result


def reader(folder: Path) -> Path:
    """Build the independent-position census."""
    target = folder / "elsewhere"
    with TemporaryDirectory(dir=folder) as tmp:
        executable = Path(tmp) / "outside"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                SOURCE / "elsewhere.cpp",
                "-o",
                executable,
            ],
            check=True,
        )
        executable.replace(target)
    return target


def corpus_counts(program: Path, base: Path, requested: set[Key], dest: Path) -> None:
    """Keep only page and context counts, never a lexical label."""
    with TemporaryDirectory(dir=dest.parent) as tmp:
        work = Path(tmp)
        with (work / "questions").open("w", encoding="utf-8") as f:
            for x, y in sorted(requested):
                print(x, y, sep="\t", file=f)
        subprocess.run([program, base, work / "questions", work / "counts"], check=True)
        (work / "counts").replace(dest)


def measures(path: Path) -> Table:
    """Index the named columns, checking duplicate and malformed keys."""
    rows = {}
    with path.open(encoding="utf-8") as f:
        columns = next(f).strip().split("\t")[2:]
        for raw in f:
            x, y, *values = raw.strip().split("\t")
            if (x, y) in rows:
                raise ValueError("Repeated proposal")
            rows[(x, y)] = dict(zip(columns, map(int, values), strict=True))
    return rows


def anchors(lexicon: list[Entry], witnesses: Path, source: Path) -> Anchors:
    """Read signed immediate neighbors only from the original publication witnesses."""
    links = {spelling(e): e for e in lexicon}
    pages: defaultdict[int, list[tuple[Key, int]]] = defaultdict(list)
    with witnesses.open(encoding="utf-8") as f:
        for raw in f:
            x, y, page, i, _, stage = raw.strip().split("\t")
            if int(stage) <= links[(x, y)].round:
                pages[int(page)].append(((x, y), int(i)))
    sites: defaultdict[Key, set[Site]] = defaultdict(set)
    check: Counter[Key] = Counter()
    for page, row in enumerate(token_rows(source)):
        for key, i in pages.get(page, ()):
            phrase = links[key].x
            end = i + len(phrase)
            if row[i:end] != phrase:
                raise ValueError("Missing ordinary placement")
            check[key] += 1
            sites[key].add((-1, row[i - 1] if i else "<start>"))
            sites[key].add((1, row[end] if end < len(row) else "<end>"))
    if any(check[k] != e.support for k, e in links.items()):
        raise ValueError("Article count disagrees with the original proposal")
    return dict(sites)


class Rival(NamedTuple):
    """A second pairing with unchanged phrase inventories."""

    kind: str
    a: Key
    b: Key

    def switches(self) -> tuple[Key, Key]:
        """Put each Y with its competitor's X."""
        return ((self.a[0], self.b[1]), (self.b[0], self.a[1]))


def similar(exposure: Table, a: Key, b: Key) -> bool:
    """Check the article exposure of each phrase in its own edition."""
    return all(
        max(exposure[a][role], exposure[b][role])
        <= 2 * min(exposure[a][role], exposure[b][role])
        for role in ("x_en", "y_simple")
    )


def order(key: Key) -> bytes:
    """Use a fixed order that is independent of every result."""
    return hashlib.sha256("\t".join(key).encode()).digest()


def matches(
    kind: str, lexicon: list[Entry], counts: Table, sites: Anchors
) -> Iterator[Rival]:
    """Make disjoint rival pairings within discovery and support bands."""
    if kind not in KINDS:
        raise ValueError("Unknown allocation")
    groups: defaultdict[tuple[int, ...], list[Key]] = defaultdict(list)
    words = {}
    for e in lexicon:
        key = spelling(e)
        groups[(e.round, len(e.x), len(e.y), e.support.bit_length())].append(key)
        words[key] = set(e.x + e.y)
    for band in sorted(groups):
        pool = sorted(groups[band], key=order)
        used: set[Key] = set()
        for i, a in enumerate(pool):
            if a in used:
                continue
            for b in pool[i + 1 :]:
                if b in used or not words[a].isdisjoint(words[b]):
                    continue
                if kind in {"position", "both"} and sites[a].isdisjoint(sites[b]):
                    continue
                if kind in {"frequency", "both"} and not similar(counts, a, b):
                    continue
                used.update((a, b))
                yield Rival(kind, a, b)
                break


def assign(lexicon: list[Entry], counts: Table, sites: Anchors, dest: Path) -> None:
    """Save the complete assignments, including accidental published alternatives."""
    with dest.open("w", encoding="utf-8") as f:
        for kind in KINDS:
            trials = list(matches(kind, lexicon, counts, sites))
            for trial in trials:
                print(kind, *trial.a, *trial.b, sep="\t", file=f)
            print(
                kind,
                len(trials),
                "assignments",
                len(lexicon) - 2 * len(trials),
                "excluded",
                flush=True,
            )


def assignments(path: Path) -> Iterator[Rival]:
    """Iterate two-by-two questions without new matching."""
    with path.open(encoding="utf-8") as f:
        for raw in f:
            kind, a, b, c, d = raw.rstrip("\n").split("\t")
            yield Rival(kind, (a, b), (c, d))


def census(*, extras: bool, reuse: bool) -> None:
    """Measure primary pairs, then switched pairs, then optional comparison tables."""
    HERE.mkdir(exist_ok=True)
    program = reader(OUT)
    primary = HERE / "paired.tsv"
    dictionary = entries(OUT / "exchanges.tsv")
    actual = {spelling(e) for e in dictionary}
    if not reuse:
        corpus_counts(program, OUT, actual, primary)
    data = measures(primary)
    if actual != data.keys():
        raise ValueError("Unexpected proposals")
    if any(data[spelling(e)]["proper"] < e.support for e in dictionary):
        raise ValueError("Some discovery rows are missing")
    sites = anchors(dictionary, OUT / "witnesses.tsv", HOME / "train.en.txt")
    rivals = HERE / "rivals.tsv"
    assign(dictionary, data, sites, rivals)
    switched = {key for a in assignments(rivals) for key in a.switches()} - actual
    other = HERE / "switched.tsv"
    if not reuse or not other.exists():
        corpus_counts(program, OUT, switched, other)
    if switched != measures(other).keys():
        raise ValueError("Changed alternatives")
    files = [rivals, primary, other]
    if extras:
        more = HERE / "extra.tsv"
        all_keys = {spelling(e) for es in lexicons().values() for e in es}
        corpus_counts(program, OUT, all_keys - actual - switched, more)
        files.append(more)
    freeze(HERE, files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extras", action="store_true")
    parser.add_argument("--reuse", action="store_true")
    args = parser.parse_args()
    census(extras=args.extras, reuse=args.reuse)

"""Recover passage pairs with the inputs relabeled and permuted independently."""

from __future__ import annotations

import argparse
import filecmp
from collections import Counter
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import DEST, EDITIONS
from ai.training.editions.unpaired.align.run import discover
from ai.training.editions.unpaired.checks.opaque import Names, ordered
from ai.training.editions.unpaired.checks.overlap import FRESH, OUT, ROOT, texts

if TYPE_CHECKING:
    from ai.training.editions.unpaired.checks.overlap import Words

STAGES = ("first", "second", "third")


def original(edition: str, *, restricted: bool) -> list[Words]:
    """Apply the original row mask for membership and preserve canonical order."""
    if edition not in EDITIONS + FRESH:
        raise ValueError("Unknown edition")
    fresh = ROOT / "fresh"
    folder = fresh if edition in FRESH else DEST
    lines = list(texts(folder / f"train.{edition}.txt"))
    if restricted and edition in EDITIONS:
        mask = (fresh / "train.original.tsv").read_text(encoding="ascii")
        indices = list(map(int, mask.splitlines()))
        if indices != sorted(set(indices)) or min(indices) < 0:
            raise ValueError("Invalid membership mask")
        return [lines[i] for i in indices]
    return lines


def permute(pair: str, work: Path) -> tuple[Path, Path]:
    """Verify the two training inventories separately and remove the order."""
    a, b = pair.split("-")
    restricted = a in FRESH or b in FRESH
    for tag, edition in (("left", a), ("right", b)):
        raw = original(edition, restricted=restricted)
        cohort = ROOT / "cohort" / pair / f"{tag}.txt"
        with cohort.open(encoding="utf-8") as f:
            for words, line in zip(sorted(raw), f, strict=True):
                if " ".join(words) + "\n" != line:
                    raise ValueError(f"Changed input tokens in {cohort}")
        rows = ordered((" ".join(w) + "\n" for w in raw), "unpaired-" + tag)
        with (work / tag).open("w", encoding="utf-8") as f:
            f.writelines(rows)
    return work / "left", work / "right"


def byte_check(reference: Path, actual: Path) -> int:
    """Include the controls, intermediate counts and all projected positions."""
    expected = {p.name for p in reference.iterdir() if p.is_file()}
    received = {p.name for p in actual.iterdir() if p.is_file()}
    if expected != received:
        raise ValueError(f"Different files {expected ^ received}")
    for name in expected:
        if not filecmp.cmp(reference / name, actual / name, shallow=False):
            raise ValueError(f"Different bytes after shuffling {name}")
    return len(expected)


def witnesses(root: Path, name: str, names: Names | None = None) -> Counter[str]:
    """Join whole recovered texts and their anchor coordinates, retaining duplicates."""
    result: Counter[str] = Counter()
    with (
        (root / f"{name}.tsv").open(encoding="utf-8") as pairs,
        (root / f"{name}.rows").open(encoding="ascii") as rows,
        (root / f"{name}.ids").open(encoding="ascii") as ids,
    ):
        for text, line, indices in zip(pairs, rows, ids, strict=True):
            i, j, anchors = line.split("\t", 2)
            if indices != f"{i}\t{j}\n":
                raise ValueError("Reported indices do not match the selected path")
            restored = text if names is None else names.transform(text, restore=True)
            result[restored + anchors] += 1
    return result


def links(path: Path, names: Names | None = None) -> Counter[str]:
    """Restore the two token columns without changing any support counts."""
    result: Counter[str] = Counter()
    with path.open(encoding="utf-8") as f:
        for line in f:
            if names is None:
                result[line] += 1
            else:
                x, y, *rest = line.split()
                result["\t".join([names.decode[x], names.decode[y], *rest]) + "\n"] += 1
    return result


def decoded_check(reference: Path, actual: Path, names: Names) -> tuple[int, ...]:
    """Ignore new file order and require identical words, anchors and support."""
    totals = []
    for stage in STAGES:
        expected = witnesses(reference, stage)
        if not expected or witnesses(actual, stage, names) != expected:
            raise ValueError(f"Different pairs or anchors at {stage}")
        totals.append(expected.total())
    for filename in (
        "first.counts",
        "second.counts",
        "edge.words",
        "again.words",
        "third.words",
    ):
        expected = links(reference / filename)
        if links(actual / filename, names) != expected:
            raise ValueError(f"Different lexical evidence in {filename}")
        if filename.endswith(".words"):
            totals.append(expected.total())
    return tuple(totals)


def audit(pair: str) -> None:
    """Run discovery in a new working directory with no answer key."""
    reference = ROOT / "cohort" / pair / "align"
    with TemporaryDirectory(dir=OUT) as location:
        work = Path(location).resolve()
        a, b = permute(pair, work)
        with chdir(work):
            discover(Path("left"), Path("right"), Path("replay"))
        count = byte_check(reference, work / "replay")
    with TemporaryDirectory(dir=OUT) as location:
        work = Path(location).resolve()
        a, b = permute(pair, work)
        names = Names.read(a, b)
        blind = work / "blind"
        blind.mkdir()
        for source, key in ((a, "x"), (b, "y")):
            with (
                source.open(encoding="utf-8") as f,
                (blind / key).open("w", encoding="utf-8") as g,
            ):
                g.writelines(names.transform(line) for line in f)
        with chdir(blind):
            discover(Path("x"), Path("y"), Path("opaque"), core=True)
        totals = decoded_check(reference, blind / "opaque", names)
        print(pair, count, *totals, sep="\t", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pairs", nargs="+")
    flags = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    print(
        "pair\tfiles\tfirst\tsecond\tthird\tedge_links\tagain_links\tthird_links",
        flush=True,
    )
    for item in flags.pairs:
        audit(item)

"""Give a previously unknown counterpart a derived alignment and try the search again."""

from __future__ import annotations

import argparse
import hashlib
import operator
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.align.prepare import DATA, PARTS, WORK, compile_program

TRAINED = ("direct", "twice", "reflected", "anywhere")
COMPARE = ("original", "rotate", "supplied", "paired_first", "strict_external")
TRIALS = (*TRAINED, *COMPARE)
type Link = tuple[str, str, int]


def learn(work: Path = WORK) -> None:
    """Use earlier public forecasts. The order keys are unavailable to this command."""
    here = work / "train"
    destination = work / "lexicon"
    destination.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=work) as d:
        tmp = Path(d)
        subprocess.run([compile_program("exchange", work), here, tmp], check=True)
        for p in tmp.iterdir():
            p.replace(destination / p.name)


def direct(words: list[str], path: Path) -> list[Link]:
    """Recover literal spellings from the index used in one split."""
    result = []
    with path.open(encoding="ascii") as f:
        for row in f:
            x, y, n, _ = map(int, row.split())
            result.append((words[x], words[y], n))
    return result


def unique(partners: Counter[str], y: str) -> bool:
    """Require a unique best among all supported candidates."""
    order = partners.most_common(2)
    return order[0][0] == y and (len(order) == 1 or order[0][1] > order[1][1])


def donated(path: Path, rounds: int) -> list[Link]:
    """Apply the same reciprocity criterion to singleton exchanges from the parallel study."""
    forward: defaultdict[str, Counter[str]] = defaultdict(Counter)
    reverse: defaultdict[str, Counter[str]] = defaultdict(Counter)
    with path.open(encoding="utf-8") as f:
        for line in f:
            x, y, step, n = line.split("\t")
            if int(step) > rounds or " " in x or " " in y:
                continue
            forward[x][y] += int(n)
            reverse[y][x] += int(n)
    return [
        (x, y, n)
        for x, choices in forward.items()
        for y, n in choices.items()
        if unique(choices, y) and unique(reverse[y], x)
    ]


def rotate(items: list[Link]) -> list[Link]:
    """Keep each destination and source once and change every partner."""
    ordered = sorted(items, key=operator.itemgetter(2, 0, 1))
    out = []
    i = 0
    while i < len(ordered):
        w = 3 if len(ordered) - i == 3 else 2
        group = ordered[i : i + w]
        if len(group) < 2:
            raise ValueError("Too few exchanges to rotate")
        for j, (x, _, n) in enumerate(group):
            out.append((x, group[(j + 1) % len(group)][1], n))
        i += w
    return out


def words(folder: Path) -> list[str]:
    """No titles, page keys or assignments enter this lookup."""
    return ["", *(folder / "key" / "words").read_text(encoding="utf-8").splitlines()]


def mappings(work: Path = WORK, data: Path = DATA) -> dict[str, list[Link]]:
    """Freeze both comparisons and primary proposals as spellings."""
    known = words(work / "train")
    result: dict[str, list[Link]] = {
        s: direct(known, work / "lexicon" / s) for s in TRAINED
    }
    empty: list[Link] = []
    result["original"] = empty
    result["rotate"] = rotate(result["direct"])
    external = data / "mobility"
    result["supplied"] = donated(external / "exchanges.tsv", 3)
    result["paired_first"] = donated(external / "exchanges.tsv", 1)
    result["strict_external"] = donated(external / "strict" / "exchanges.tsv", 3)
    return result


def maps(folder: Path, table: dict[str, list[Link]]) -> list[Path]:
    """Use the two edition pile's numbering. Count omitted items explicitly."""
    ids = {w: i for i, w in enumerate(words(folder))}
    root = folder / "maps"
    root.mkdir(exist_ok=True)
    results = []
    for rule, items in table.items():
        dest = root / rule
        accepted = [(ids[x], ids[y]) for x, y, _ in items if x in ids and y in ids]
        if len({a for a, _ in accepted}) != len(accepted) or len(
            {b for _, b in accepted}
        ) != len(accepted):
            raise ValueError("Expected one-to-one exchanges")
        if len(accepted) != len(items):
            print(rule, len(items) - len(accepted), "outside vocabulary")
        with dest.open("w", encoding="ascii") as out:
            for pair in accepted:
                print(*pair, file=out)
        results.append(dest)
    return results


def issue(
    folder: Path, files: list[Path], program: Path, stage: str = "transfer"
) -> None:
    """Save all public answers and counts before opening any ground truth."""
    destination = folder / stage
    destination.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=folder) as d:
        tmp = Path(d)
        with (tmp / "counts.tsv").open("w", encoding="utf-8") as f:
            subprocess.run(
                [program, folder / "public", tmp, *files], stdout=f, check=True
            )
        with (tmp / "results.sha256").open("w", encoding="utf-8") as ledger:
            for p in sorted(tmp.iterdir()):
                if p.name == "results.sha256":
                    continue
                with p.open("rb") as data:
                    digest = hashlib.file_digest(data, "sha256").hexdigest()
                print(digest, destination / p.name, sep="  ", file=ledger)
        for p in tmp.iterdir():
            p.replace(destination / p.name)


def run(part: str, work: Path = WORK, data: Path = DATA) -> None:
    """Compare one unseen pile with the hypotheses from training."""
    folder = work / part
    issue(folder, maps(folder, mappings(work, data)), compile_program("transfer", work))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("learn", *PARTS[1:]))
    args = parser.parse_args()
    if args.part == "learn":
        learn()
    else:
        run(args.part)

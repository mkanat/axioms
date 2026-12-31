"""Evaluate original wordspaces at every specified initial width threshold."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.wordspaces import run as spaces

from .data import PANELS, SOURCE, WORK, Text, divide, lines, read
from .existing_order import Projection
from .reorder import orientations
from .score import RESULTS, save
from .units import continue_units, cuts, decode, load, write_rows

if TYPE_CHECKING:
    from .data import Records
    from .score import Values
    from .units import Table


def measure(
    gold: list[spaces.Row], guesses: list[spaces.Row], alt: list[spaces.Row]
) -> Values:
    """Separate the places all readings cut, disputed gaps and the others."""
    if len(gold) != len(guesses):
        raise ValueError("Wrong number of predictions")
    report, docs = spaces.evaluate(gold, guesses, [b"x"] * len(gold), (set(), set()))
    gaps = tuple(int(s) for s in report.split()[0].split("/"))
    words = docs[b"x"]
    c: Counter[str] = Counter()
    for a, b, p in zip(gold, alt, guesses, strict=True):
        g, h, q = cuts(a), cuts(b), cuts(p)
        c["agree"] += len(q & g & h)
        c["uncertain"] += len(q & (g ^ h))
        c["inside"] += len(q - g - h)
        c["exact"] += int(a == p)
    return (
        len(gold),
        c["exact"],
        *gaps,
        words.correct,
        words.proposed,
        words.original,
        c["agree"],
        c["uncertain"],
        c["inside"],
    )


def reuse(
    directory: Path, training: Text, held: Records, cutoff: int, out: Table
) -> None:
    """Change the training Masses, retaining the exact same continuation and order tests."""
    for label, *result in continue_units(directory):
        if label == "inferred":
            out["prefix"].append((cutoff, *result))
    positions = Projection(decode(load(directory / "units")))
    for _, group, rule, *stats in orientations(training, held, positions):
        if rule in {"parts2", "vote"}:
            out["orient"].append((cutoff, group, rule, *stats))


def evaluate(job: tuple[Path, Path, str]) -> Table:
    """Use the original executable for every alignment, including shuffled controls."""
    source, work, panel = job
    a, b = divide(source, panel)
    alternate = {r.name: r for r in read(source, split=panel.startswith("j"))}
    training_data = Text(lines(a))
    results: Table = {"words": [], "prefix": [], "orient": []}
    with TemporaryDirectory(dir=work) as tmp:
        directory = Path(tmp)
        training = directory / "train.txt"
        write_rows(training, a)
        write_rows(directory / "test.txt", b)
        write_rows(directory / "alt", [alternate[r.name] for r in b])
        gold = list(spaces.projected(directory / "test.txt"))
        alt = list(spaces.projected(directory / "alt"))
        spaces.prepare(training, gold, directory)
        for cutoff in range(13):
            for mode in ("normal", "shuffled"):
                subprocess.run(
                    [str(work / "align"), tmp, "10", str(cutoff), mode],
                    check=True,
                    stdout=subprocess.DEVNULL,
                )
            for method in (
                "both",
                "repeat1",
                "repeat2",
                "repeat3",
                "repeat4",
                "revised",
                "shuffled-start",
                "shuffled",
            ):
                inferred = load(directory / method)[: len(gold)]
                results["words"].append((cutoff, method, *measure(gold, inferred, alt)))
            reuse(directory, training_data, b, cutoff, results)
    return results


def main() -> None:
    """Use the same exact training and scoring panels as in the untouched run."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--work", type=Path, default=WORK / "sweep")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    spaces.build(args.work / "align")
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        blocks = list(pool.map(evaluate, [(args.source, args.work, p) for p in PANELS]))
    for name, table, header in (
        (
            "sweep",
            "words",
            "method lines exact gaps_correct gaps_proposed gaps_original words_correct words_proposed words_original agreed disputed within",
        ),
        ("sweep-prefix", "prefix", "cases common preceding four one two"),
        (
            "sweep-orient",
            "orient",
            "group method win loss tie folio_win folio_loss folio_tie",
        ),
    ):
        save(
            args.out / f"{name}.tsv",
            "panel cutoff " + header,
            (
                (p, *r)
                for p, block in zip(PANELS, blocks, strict=True)
                for r in block[table]
            ),
        )


if __name__ == "__main__":
    main()

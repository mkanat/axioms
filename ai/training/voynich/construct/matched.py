"""Apply the Voynich spelling, placement and ordering questions to matched English."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.voynich.grammar import pieces
from ai.training.wordspaces import run as spaces

from .benefit import Prefixes, spans
from .data import MAIN, SOURCE, WORK, Text, divide, lines
from .divisions import inventories
from .english import samples
from .existing_order import Projection, letters, order
from .joins import Grid, propose, triples
from .reorder import orientations
from .score import HEADERS, RESULTS, Task, save
from .sweep import measure
from .units import load

if TYPE_CHECKING:
    from .data import Rows
    from .score import Values
    from .write import Predictions

type Output = dict[str, list[Values]]


def divide_words(training: Text, test: Rows, lists: Predictions) -> list[Values]:
    """Use the same unrestricted comparison of all possible divisions."""
    engine = Prefixes(Projection(training.rows))
    rows: list[Values] = []
    for name, lex in inventories(training, lists):
        totals: Counter[str] = Counter()
        for row in test:
            result = engine.construct(pieces("".join(row)), lex)
            guess = result.example if result and result.ties == 1 else ()
            totals["exact"] += int(guess == row)
            totals["answers"] += int(bool(guess))
            totals["correct"] += len(spans(row) & spans(guess))
            totals["proposed"] += len(guess)
            totals["gold"] += len(row)
        rows.append(
            (
                name,
                len(test),
                *(
                    totals[k]
                    for k in ("answers", "exact", "correct", "proposed", "gold")
                ),
            )
        )
    return rows


def construction(text: Text, test: Rows, panel: str) -> Output:
    """Give the constructor no hints. Read test counts only after making the lists."""
    lists: Predictions = {
        "word": propose(text, Grid(text.forms), spelling=True),
        "pair": propose(text, Grid(text.pairs), spelling=False),
    }
    lists["triple"] = triples(text, lists["pair"]["both"])
    _, reference = divide(SOURCE, panel)
    if list(map(len, test)) != list(map(len, lines(reference))):
        raise ValueError("Mismatched samples")
    # Preserve the row indexing only. English has no corresponding uncertainty flags.
    records = [
        type(r)(r.name, r.folio, r.quire, clear=True, line=t)
        for r, t in zip(reference, test, strict=True)
    ]
    result: list[Values] = []
    for level, rules in lists.items():
        task = Task(
            text, records, level, {w for pairs in rules.values() for _, w in pairs}
        )
        for name, offers in rules.items():
            result.extend(task.result(name, [w for _, w in offers]))
    return {
        "open": result,
        "division": divide_words(text, test, lists),
        "orient": orientations(text, records, Projection(text.rows)),
    }


def unspaced(training: Rows, held: Rows, work: Path) -> list[Values]:
    """Vary the same one command-line parameter as in the Voynich sweep."""
    result: list[Values] = []
    with TemporaryDirectory(dir=work) as tmp:
        directory = Path(tmp)
        train = directory / "train.txt"
        train.write_text(
            "".join(" ".join(row) + "\n" for row in training), encoding="ascii"
        )
        gold = [tuple(w.encode("ascii") for w in row) for row in held]
        spaces.prepare(train, gold, directory)
        for k in range(13):
            subprocess.run(
                [str(work / "align"), tmp, "10", str(k), "normal"],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            for rule in ("both", "revised", "contact"):
                score = measure(gold, load(directory / rule)[: len(gold)], gold)
                result.append((k, rule, *score[:-3]))
    return result


def evaluate(job: tuple[int, str, str, Path]) -> Output:
    """Reproduce each method on the same Brown group of line lengths."""
    sample, panel, part, work = job
    a, b = samples.divide(sample, panel)
    if part == "writing":
        out = construction(Text(a), b, panel)
    else:
        out = {
            "order": order(a, b),
            "letters": letters(a, b),
            "sweep": unspaced(a, b, work),
        }
    return {
        key: [(f"brown{sample}", panel, *r) for r in rows] for key, rows in out.items()
    }


LABELS = {
    "orient": "test group method win loss tie folio_win folio_loss folio_tie",
    "order": "method distinct cases nonempty admitted tied unique credit slots placed",
    "letters": "group types unique reached chance first last joint reverse",
    "sweep": "cutoff method lines exact gaps_correct gaps_proposed gaps_original words_correct words_proposed words_original",
    "open": HEADERS["open"].removeprefix("panel "),
    "division": "inventory lines answered exact correct proposed original",
}


def main() -> None:
    """Save aggregate counts only."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("writing", "ordering"))
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--work", type=Path, default=WORK / "matched")
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    if args.part == "ordering":
        spaces.build(args.work / "align")
    jobs = [(s, p, args.part, args.work) for s in samples.SAMPLES for p in MAIN]
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        blocks = list(pool.map(evaluate, jobs))
    for name in blocks[0]:
        save(
            args.out / f"matched-{name}.tsv",
            "sample panel " + LABELS[name],
            (r for block in blocks for r in block[name]),
        )


if __name__ == "__main__":
    main()

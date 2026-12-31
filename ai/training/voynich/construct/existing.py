"""Use the English Mobility, recursive alignment and continuation code unchanged."""

from __future__ import annotations

import argparse
import io
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
from multiprocessing import get_context
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.continuation import matrix as continuation
from ai.training.continuation.run import WIDTH, Next
from ai.training.example.run import observe
from ai.training.mobility import run as mobility
from ai.training.reciprocity import align
from ai.training.recursion import run as recursive

from .data import END, PANELS, SOURCE, START, divide, lines, windows
from .matrix import Matrix
from .score import RESULTS, save

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Line, Rows
    from .score import Values


def verify(training: Rows) -> None:
    """Compare every projected column with the paper example's original M."""
    reference = observe(" ".join((START, *row, END)) for row in training)
    actual = Matrix(training).at
    if sum(len(v - {0}) for v in reference.values()) != sum(
        map(len, actual.values())
    ) or any(
        target not in actual[(origin, d)]
        for (target, origin), ds in reference.items()
        for d in ds
        if d
    ):
        raise ValueError("Signed matrix disagrees with the original implementation")


def places(train: Rows, held: Rows) -> Iterator[Values]:
    """Pass every interior alphabetic target through the original blank solver."""
    matrix = mobility.Matrix(list(row) for row in train)
    totals: dict[str, mobility.Results] = defaultdict(mobility.Results)
    for row in held:
        for i in range(1, len(row) - 1):
            if row[i].isalpha():
                bit = matrix.bits.get(row[i])
                mask = 0 if bit is None else 1 << bit
                for name, inputs in mobility.conditions(matrix, list(row), i):
                    if name in {
                        "adjacent",
                        "reversed",
                        "edges",
                        "adjacent+edges",
                        "all",
                        "all+edges",
                    }:
                        totals[name].add(inputs, *mobility.complete(inputs), mask)
    for key, s in sorted(totals.items()):
        yield (
            key,
            s.total,
            len(s.sizes),
            str(median(s.sizes) if s.sizes else 0),
            s.retained,
            s.unique_hits,
            f"{sum(s.credits):.6f}",
            s.best_retained,
            f"{s.best_credit:.6f}",
        )


def grouped(training: Rows, held: Rows) -> Iterator[Values]:
    """Use the original training loader, regrouping, shuffle controls and evaluator."""
    with TemporaryDirectory() as tmp:
        source = Path(tmp) / "train.txt"
        source.write_text(
            "".join(" ".join(row) + "\n" for row in training), encoding="utf-8"
        )
        data = recursive.observe(source)
    cases = [
        recursive.Case(str(i), (a, b), x)
        for i, row in enumerate(held)
        for a, x, b in windows(row, 3)
        if x.isalpha()
    ]
    groups: recursive.Groups = {}
    for depth in range(4):
        if depth:
            groups = recursive.regroup(data, groups)
        choices = {str(depth): groups}
        if depth == 2:
            choices.update(
                {
                    f"shuffle{i}": recursive.shuffle(groups, data.frequency, i)
                    for i in range(5)
                }
            )
        for label, mapping in choices.items():
            report = io.StringIO()
            with redirect_stdout(report):
                # Nonempty unmatched trace suppresses the unrelated selection appendix.
                recursive.evaluate(data, cases, mapping, label, "no-example")
            for line in report.getvalue().splitlines():
                fields = line.split()
                if fields[1] in {"row", "combined"}:
                    yield (len(groups), len(set(groups.values())), *fields)


def transfers(training: Rows, held: Rows) -> Iterator[Values]:
    """Enumerate every unseen triple induced by the existing recursive partner links."""
    matrix = align.Matrix(" ".join(row) for row in training)
    actual = {t for row in held for t in windows(row, 3)}
    observed = {t for row in training for t in windows(row, 3)}
    for guard in (False, True):
        layers = align.derive(*align.narrow(matrix, guarded=guard))
        seen = observed.copy()
        for layer, proofs in enumerate(layers, 1):
            links = align.neighbors(proofs)
            # Reverse the existing origin/center lookup to enumerate without a prompt.
            fresh = {
                (*r[:i], v, *r[i + 1 :])
                for r in observed
                for i, w in enumerate(r)
                for v in links.get(w, ())
            } - seen
            seen.update(fresh)
            if any(not check_transfer(matrix, links, t) for t in fresh & actual):
                raise ValueError("Failed to replay a confirmed proposal")
            yield (
                int(guard),
                layer,
                len(proofs),
                len(fresh),
                len(fresh & actual),
                len((seen - observed) & actual),
                len(actual - observed),
            )
        if seen == observed:
            yield (int(guard), 0, 0, 0, 0, 0, len(actual - observed))


def check_transfer(matrix: align.Matrix, links: align.Links, triple: Line) -> bool:
    """Verify the forward transfer using the two original inverse operations."""
    left, answer, right = triple
    frame = left, right
    return any(answer in row for row in align.origins(matrix, frame, links)) or any(
        answer in row for row in align.centers(matrix, frame, links)
    )


def continuations(training: Rows, held: Rows) -> Iterator[Values]:
    """Use the same five-position prefix, End choices and recursive walks."""
    matrix = continuation.Matrix(training)
    counts: dict[tuple[str, str], Next] = defaultdict(Next)
    cases: Counter[str] = Counter()
    answered: Counter[str] = Counter()
    tails: dict[str, Counter[str]] = defaultdict(Counter)
    for i, row in enumerate(held):
        if len(row) < WIDTH:
            continue
        prefix, actual = row[:WIDTH], row[WIDTH:]
        target = actual[0] if actual else continuation.END
        groups = ("all", "nonempty" if actual else "end")
        cases.update(groups)
        choices = matrix.choices(prefix)
        if not choices:
            continue
        answered.update(groups)
        choices["displaced"] = matrix.choices((*reversed(prefix[:-2]), *prefix[-2:]))[
            "repeated"
        ]
        for key, options in choices.items():
            for group in groups:
                counts[(group, key)].record(str(i), options, target)
        if actual:
            first = choices["repeated"][0]
            d = matrix.distances(prefix, first)["origins"]
            for name, output in matrix.bounded(prefix, first, d).items():
                tails[name]["hit"] += int(actual == output)
                tails[name]["multi"] += int(len(actual) > 1 and actual == output)
    for (group, key), s in sorted(counts.items()):
        yield (
            group,
            key,
            cases[group],
            answered[group],
            s.ties,
            f"{float(s.hits):.6f}",
            0,
        )
    for name, t in sorted(tails.items()):
        yield (
            "tail",
            name,
            cases["nonempty"],
            answered["nonempty"],
            0,
            t["hit"],
            t["multi"],
        )


def evaluate(job: tuple[Path, str]) -> dict[str, list[Values]]:
    """Apply identical algorithms to letter rows and to word rows."""
    source, panel = job
    train, held = divide(source, panel)
    raw = lines(train)
    test = lines(held)
    if any(w != w.casefold() for r in raw + test for w in r):
        raise ValueError("Case conversion would change the corpus")
    known = sorted({w for row in raw for w in row if w.isalpha()})
    new = sorted({w for row in test for w in row if w.isalpha()} - set(known))
    outputs: dict[str, list[Values]] = defaultdict(list)
    for level, a, b in (
        ("word", raw, test),
        ("letter", list(map(tuple, known)), list(map(tuple, new))),
    ):
        verify(a)
        for name, func in (
            ("mobility", places),
            ("recursive", grouped),
            ("links", transfers),
            ("continuation", continuations),
        ):
            outputs[name].extend((panel, level, *r) for r in func(a, b))
    return outputs


HEADERS = {
    "mobility": "method cases covered median retained unique_hits credit best_retained best_credit",
    "recursive": "members groups pass method cases tried ties offered reached first five unseen added added_first",
    "links": "guard pass links offers hits cumulative targets",
    "continuation": "question method cases answered ties credit multiple",
}


def main() -> None:
    """Run all original systems on each training partition."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        results = list(pool.map(evaluate, [(args.source, p) for p in PANELS]))
    for name, fields in HEADERS.items():
        save(
            args.out / f"existing-{name}.tsv",
            f"panel level {fields}",
            (r for block in results for r in block[name]),
        )


if __name__ == "__main__":
    main()

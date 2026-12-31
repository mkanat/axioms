"""Reissue sealed predictions with new spellings, order and isolated openings."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.editions.unpaired.checks.opaque import Names, ordered
from ai.training.editions.unpaired.checks.overlap import OUT, ROOT
from ai.training.editions.write.checks.audit import compile_check

if TYPE_CHECKING:
    from collections.abc import Iterator

FIELDS = ("k", "origin_a", "origin_b", "strong_first", "strong_steps", "strong_changes")
METHODS = ("strong", "seed", "limited", "copy", "align", "loose", "pivot")
HEADER = FIELDS + METHODS


def forecasts(path: Path) -> Iterator[str]:
    """Require the expected header before consuming any answers."""
    with path.open(encoding="utf-8") as f:
        if next(f) != "\t".join(HEADER) + "\n":
            raise ValueError(f"Header changed in {path}")
        yield from f


def issue(program: Path, work: Path, *, independent: bool = False) -> Path:
    """Supply a training file and a stream. Withhold truth files and addresses."""
    output = work / "answers"
    command = [str(program.resolve()), "training"]
    if independent:
        command.append("--controls")
    with (work / "requests").open("rb") as f, output.open("wb") as g:
        subprocess.run(
            command, cwd=work, stdin=f, stdout=g, stderr=subprocess.PIPE, check=True
        )
    return output


def isolated(program: Path, work: Path, requests: Path, issued: Path, cut: int) -> int:
    """Run one opening length in its own process. Include repeated requests."""
    samples = []
    with requests.open(encoding="utf-8") as f:
        for q, reply in zip(f, forecasts(issued), strict=True):
            if len(q.split("\t")[1].split()) == cut:
                samples.append((q, reply))
    expected = []
    with (work / "requests").open("w", encoding="utf-8") as stream:
        for i, (q, reply) in enumerate(reversed(samples)):
            for _ in range(1 + int(i % 83 == 0)):
                stream.write(q)
                expected.append(reply)
    actual = forecasts(issue(program, work))
    if not samples or any(a != b for a, b in zip(actual, expected, strict=True)):
        raise ValueError(f"Different answer at isolated length {cut}")
    return len(samples)


def opaque(
    program: Path, work: Path, requests: Path, issued: Path, names: Names
) -> int:
    """Run every request, longest openings first, with every token renamed."""
    with (work / "requests").open("w", encoding="utf-8") as stream:
        for q in reversed(requests.read_text(encoding="utf-8").splitlines()):
            stream.write(names.transform(q))
    actual = forecasts(issue(program, work))
    expected = list(forecasts(issued))
    for i, (a, b) in enumerate(zip(actual, reversed(expected), strict=True)):
        if names.transform(a, restore=True, skip=len(FIELDS)) != b:
            raise ValueError(
                f"Different decoded answer at request {len(expected) - i - 1}"
            )
    return len(expected)


def successes(cohort: Path, issued: Path) -> set[int]:
    """After issuing, select exact long endings needing two new lexical forms."""
    with (cohort / "evaluation.tsv").open(encoding="utf-8") as f:
        pairs = [line.split("\t")[4:] for line in f]
    result = set()
    with (cohort / "positions.tsv").open(encoding="ascii") as positions:
        for i, (line, reply) in enumerate(
            zip(positions, forecasts(issued), strict=True)
        ):
            row, k, _, _ = map(int, line.split())
            if k not in {0, 6}:
                continue
            a, b = pairs[row]
            y = b.split()
            answer = reply.split("\t")[len(FIELDS)].split()
            if answer != [*y[k:], "[End]"] or (k == 6 and len(y) < 12):
                continue
            visible = set(a.split()).union(y[:k])
            if len({w for w in y[k:] if w[0].isalnum() and w not in visible}) >= 2:
                result.add(i)
    return result


def recount(
    program: Path, work: Path, requests: Path, issued: Path
) -> tuple[int, int, int]:
    """Reconstruct a fixed sample plus all exact two-new-word endings."""
    expected = []
    complete = 0
    ranks = {0: 0, 6: 0}
    selected = successes(requests.parent, issued)
    with (
        requests.open(encoding="utf-8") as f,
        (work / "requests").open("w", encoding="utf-8") as sample,
    ):
        for i, (q, reply) in enumerate(zip(f, forecasts(issued), strict=True)):
            k = len(q.split("\t")[1].split())
            if k in ranks:
                ranks[k] += 1
                if (ranks[k] - 1) % 83 and i not in selected:
                    continue
                complete += 1
            elif i % 509:
                continue
            sample.write(q)
            expected.append(reply)
    output = issue(program, work, independent=True)
    with output.open(encoding="utf-8") as f:
        labels = next(f).split()
        keys = [labels.index("cut" if key == "k" else key) for key in HEADER]
        for i, (line, target) in enumerate(zip(f, expected, strict=True)):
            cells = line.removesuffix("\n").split("\t")
            if "\t".join(cells[j] for j in keys) + "\n" != target:
                raise ValueError(f"Independent vote mismatch at sample {i}")
    return len(expected), complete, len(selected)


def audit(direction: str, condition: str, check: Path) -> None:
    """Compare all fields with the previously issued file, including explicit End."""
    cohort = ROOT / "cohort" / direction
    training = cohort / "pairs" / f"{condition}.tsv"
    requests = cohort / "requests.tsv"
    issued = ROOT / "write" / direction / f"{condition}.tsv"
    program = ROOT / "write" / "program"
    with TemporaryDirectory(dir=OUT) as location:
        work = Path(location)
        rows = ordered(
            training.read_text(encoding="utf-8").splitlines(keepends=True),
            "unpaired-pairs",
        )
        (work / "training").write_text("".join(rows), encoding="utf-8")
        counts = [isolated(program, work, requests, issued, k) for k in (0, 6)]
        votes = recount(check, work, requests, issued)
        names = Names.read(training, requests)
        with (work / "training").open("w", encoding="utf-8") as f:
            f.writelines(names.transform(line) for line in rows)
        all_rows = opaque(program, work, requests, issued, names)
        print(
            direction,
            condition,
            len(rows),
            all_rows,
            *counts,
            *votes,
            sep="\t",
            flush=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directions", nargs="+")
    parser.add_argument("--condition", default="second")
    flags = parser.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=OUT) as temp:
        exe = compile_check(Path(temp))
        print(
            "direction\tcondition\ttraining\trenamed\tstart\tat6\trecount\tlong\texact_two_new",
            flush=True,
        )
        for name in flags.directions:
            audit(name, flags.condition, exe)

"""Apply the original wordspaces continuation test to changed boundaries."""

from __future__ import annotations

import argparse
from bisect import bisect_left
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.unspaced_rewrite import edge_books, edge_right, edges
from ai.training.unspaced_rewrite.learn import DATA, WORK, Source
from ai.training.wordspaces import run, stream

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.unspaced_rewrite.cuts import Divisions

PANELS = ("dev", "test")
MODES = ("initial", "all", "same", "right", "given")
PAIRS = (("initial", "right"), ("right", "initial"))
POSITIONS = ("common", "reverse", "four", "one", "two")


def prepare(part: str) -> None:
    """Cut the row before dividing the prefix so the ending cannot help."""
    directory = WORK / part / "next"
    directory.mkdir(exist_ok=True)
    for panel in PANELS:
        prompts = run.questions(list(run.projected(Source("given", part).path(panel))))
        with (
            (directory / f"{panel}.given").open("wb") as supplied,
            (directory / f"{panel}.letters").open("wb") as letters,
            (directory / f"{panel}.answers").open("wb") as answers,
        ):
            for prefix, answer in prompts:
                supplied.write(b" ".join(prefix) + b"\n")
                letters.write(b"".join(prefix) + b"\n")
                answers.write(answer + b"\n")
        path = directory / f"{panel}.initial"
        stream.divide(WORK / part / "cache", directory / f"{panel}.letters", path)
        for row, (prompt, _) in zip(run.projected(path), prompts, strict=True):
            if b"".join(row) != b"".join(prompt):
                raise ValueError("The inferred divisions changed the prompt")
        print(part, panel, len(prompts))


def cuts(part: str, mode: str) -> Divisions:
    """Load one of the training decisions, independent of evaluation prompts."""
    if mode in {"initial", "given"}:
        return {}
    if mode == "right":
        return edge_right.read(part)[0]
    table = edge_books.read() if part == edge_books.PART else edges.read()
    return table[f"mass.{mode}"]


def divide(rows: Iterable[run.Row], policy: Divisions) -> Iterator[run.Row]:
    """Perform the same one-pass division in training and on a new prefix."""
    if not policy:
        yield from rows
        return
    offsets = {word.encode("ascii"): at for word, at in policy.items()}
    for row in rows:
        new: list[bytes] = []
        for word in row:
            if at := offsets.get(word):
                new.extend((word[:at], word[at:]))
            else:
                new.append(word)
        yield tuple(new)


def predict(
    rows: Iterable[run.Row], prompts: list[run.Row]
) -> Iterator[tuple[set[bytes], ...]]:
    """Return all ties for each of the five wordspaces rules without answers."""
    inventory, counts = run.contacts(rows, prompts)
    common = run.winners(inventory)
    if not common:
        raise ValueError("No training units")
    best = {key: run.winners(options) for key, options in counts.items()}
    for prefix in prompts:
        single, reverse, fixed, pair = run.origins(prefix)
        one = best[single] or common
        yield (
            common,
            best[reverse] or common,
            best[fixed] or common,
            one,
            best[pair] or one,
        )


def write(part: str, mode: str) -> None:
    """Align once with the training corpus for all requested origins."""
    directory = WORK / part / "next"
    modes = [mode, *(b for a, b in PAIRS if a == mode)]
    prompts: list[run.Row] = []
    sizes: dict[tuple[str, str], int] = {}
    for rule in modes:
        policy = cuts(part, rule)
        source = "given" if rule == "given" else "initial"
        for panel in PANELS:
            start = len(prompts)
            raw = run.projected(directory / f"{panel}.{source}")
            prompts.extend(divide(raw, policy))
            sizes[(rule, panel)] = len(prompts) - start
    path = Source("given" if mode == "given" else "inferred", part).path("train")
    choices = predict(divide(run.projected(path), cuts(part, mode)), prompts)
    for (rule, panel), n in sizes.items():
        target = directory / f"{panel}.{mode}-{rule}.tsv"
        with target.open("wb") as out:
            for _ in range(n):
                row = next(choices)
                out.write(b"\t".join(b" ".join(sorted(t)) for t in row) + b"\n")
        print(target, n)
    if next(choices, None) is not None:
        raise ValueError("Unused predictions")


def credit(line: bytes, answer: bytes) -> list[float]:
    """Give uniform shares at ties for one held-out following word."""
    sets = [field.split() for field in line.split(b"\t")]
    if len(sets) != len(POSITIONS) or not all(sets):
        raise ValueError("Missing predictions")
    return [1 / len(group) if answer in group else 0.0 for group in sets]


def new_opening(training: list[bytes], prompt: bytes) -> bool:
    """Exclude even a prompt that ends inside a training word after projection."""
    index = bisect_left(training, prompt)
    return index == len(training) or not training[index].startswith(prompt)


def labels(part: str, panel: str) -> list[str]:
    """Recover book or component membership for just the selected rows."""
    books = part == edge_books.PART
    source = edge_books.INPUTS / f"{panel}.ids" if books else DATA / "train.groups"
    rows = run.projected(Source("given", part).path(panel))
    with source.open(encoding="ascii") as raw:
        keys = (line.strip() for line in raw)
        selected = (k for k in keys if books or edges.split(k) == panel)
        return [k for k, row in zip(selected, rows, strict=True) if len(row) >= 3]


def score(part: str) -> None:
    """Count gains and losses of the two-origin rule on individual prompts."""
    directory = WORK / part / "next"
    with (WORK / part / "cache/train.letters").open("rb") as rows:
        training = sorted(line.strip().lower() for line in rows)
    for panel in PANELS:
        answers = (directory / f"{panel}.answers").read_bytes().splitlines()
        groups = labels(part, panel)
        with (directory / f"{panel}.letters").open("rb") as raw:
            novel = [new_opening(training, line.strip()) for line in raw]
        print(part, panel, len(answers), "new openings", sum(novel))
        print(*POSITIONS, "two hits gains losses new-% group gains ties losses")
        initial: list[float] = []
        for learning, prompt in [*((m, m) for m in MODES), *PAIRS]:
            totals = [0.0] * len(POSITIONS)
            two: list[float] = []
            with (directory / f"{panel}.{learning}-{prompt}.tsv").open("rb") as f:
                for line, answer in zip(f, answers, strict=True):
                    points = credit(line, answer)
                    for i, value in enumerate(points):
                        totals[i] += value
                    two.append(points[-1])
            if learning == prompt == "initial":
                initial = two
            wins = sum(a > b for a, b in zip(two, initial, strict=True))
            losses = sum(a < b for a, b in zip(two, initial, strict=True))
            changes: defaultdict[str, float] = defaultdict(float)
            fresh = 0.0
            for key, new, a, b in zip(groups, novel, two, initial, strict=True):
                changes[key] += a - b
                if new:
                    fresh += a
            up = sum(n > 1e-10 for n in changes.values())
            down = sum(n < -1e-10 for n in changes.values())
            print(
                learning,
                prompt,
                *(f"{100 * hits / len(answers):.4f}" for hits in totals),
                f"{totals[-1]:.3f}",
                wins,
                losses,
                f"{100 * fresh / max(1, sum(novel)):.4f}",
                up,
                len(changes) - up - down,
                down,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--books", action="store_true")
    parser.add_argument("step", choices=["prepare", *MODES, "score"])
    args = parser.parse_args()
    dataset = edge_books.PART if args.books else edges.PART
    if args.step == "prepare":
        prepare(dataset)
    elif args.step == "score":
        score(dataset)
    else:
        write(dataset, args.step)

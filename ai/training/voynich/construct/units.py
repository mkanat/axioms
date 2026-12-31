"""Use the published Mass and word-boundary training systems without retuning."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import accumulate, pairwise
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.mass import generate
from ai.training.mass import run as mass
from ai.training.wordspaces import run as spaces

from .data import JOIN, PANELS, SOURCE, WORK, Text, divide, lines, read
from .existing_order import Projection
from .reorder import orientations
from .score import RESULTS, save

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Records, Rows
    from .score import Values

type Table = dict[str, list[Values]]


def write_rows(path: Path, records: Records) -> None:
    """Set one P locus per row in the existing reader format."""
    path.write_text("".join(" ".join(r.line) + "\n" for r in records), encoding="ascii")


def endings(directory: Path) -> Iterator[Values]:
    """Use the same word pairs, signed slots and withheld forms as mass.run."""
    m, counts, changes = mass.train(directory, "endings")
    slots = mass.first_slots(directory / "test.txt", "endings")
    totals: dict[tuple[str, str], Counter[int]] = defaultdict(Counter)
    for words, sources, _, examples in mass.probes(slots, counts, changes, "endings"):
        across = words != sources
        queries = slots[words[0]][1], slots[words[1]][1]
        scores, _ = mass.compare(m, examples, sources, queries, across=across)
        groups = (
            ["unseen"]
            if across
            else ["forms", f"known{sum(w in counts for w in words)}"]
        )
        for group in groups:
            for name, margin in scores.items():
                totals[(group, name)][mass.decide(margin)] += 1
    for key, c in sorted(totals.items()):
        yield (*key, c[1], c[-1], c[0])


def complete(directory: Path) -> Iterator[Values]:
    """Complete one partial spelling per eligible type using mass.generate."""
    predictor = generate.Endings(*mass.train(directory, "endings"))
    slots = mass.first_slots(directory / "test.txt", "endings")
    scores: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for word, (_, slot) in slots.items():
        start = generate.prefix(word, predictor.matrix)
        if not start or any(w == word for _, w in slot):
            continue
        group = "known" if word in predictor.matrix else "unseen"
        for name, out in predictor.predict(start, slot).items():
            c = scores[(group, name)]
            c["cases"] += 1
            c["answers"] += int(bool(out))
            c["new"] += int(bool(out) and out not in predictor.matrix)
            c["hit"] += int(word == out)
    for key, c in sorted(scores.items()):
        yield (*key, len(slots), c["cases"], c["answers"], c["new"], c["hit"])


def load(path: Path) -> list[spaces.Row]:
    """Read predicted divisions unchanged."""
    return [tuple(r.split()) for r in path.read_bytes().splitlines()]


def cuts(row: spaces.Row) -> set[int]:
    """Locate internal gaps, distinct from the row endpoints."""
    return set(accumulate(map(len, row[:-1])))


def shifted(row: spaces.Row) -> spaces.Row:
    """Move every cut one position right, dropping a cut reaching End."""
    plain = b"".join(row)
    at = sorted({0, len(plain)} | {k + 1 for k in cuts(row)})
    return tuple(plain[a:b] for a, b in pairwise(at))


def gap_groups(
    directory: Path, source: Path, held: Records, *, split: bool
) -> Iterator[Values]:
    """Compare inferred boundaries at agreed and ambiguous spaces."""
    alt = {
        r.name: tuple(w for x in r.line if (w := spaces.letters(x.encode())))
        for r in read(source, split=not split)
    }
    counters: dict[str, spaces.Counts] = defaultdict(spaces.Counts)
    for r, a, b in zip(
        held,
        spaces.projected(directory / "test.txt"),
        load(directory / "revised"),
        strict=False,
    ):
        other = alt[r.name]
        if b"".join(a) != b"".join(other):
            raise ValueError("Inconsistent projections")
        x, y = cuts(a), cuts(other)
        if not (y <= x if split else x <= y):
            raise ValueError("Inconsistent readings")
        total = set(range(1, len(b"".join(a))))
        for name, positions in (
            ("agreed", x & y),
            ("disputed", x ^ y),
            ("internal", total - x - y),
        ):
            counters[name].add(len(cuts(b) & positions), 0, len(positions))
    for name, c in sorted(counters.items()):
        yield name, c.correct, c.original


def boundaries(directory: Path, held: Records, binary: Path) -> Iterator[Values]:
    """Use the exact counts and novelty diagnostic from wordspaces.run."""
    gold = list(spaces.projected(directory / "test.txt"))
    novel = spaces.unseen(directory / "train.txt", gold, directory, binary)
    for rule in spaces.RULES:
        predicted = load(directory / rule)[: len(gold)]
        for group in ("all", "clear"):
            subset = [i for i, r in enumerate(held) if group == "all" or r.clear]
            a = [gold[i] for i in subset]
            b = [predicted[i] for i in subset]
            report, _ = spaces.evaluate(
                a, b, [held[i].folio.encode() for i in subset], novel
            )
            values = [
                int(x)
                for part in report.split(" | ")
                for x in part.split()[0].split("/")
            ]
            yield (
                group,
                rule,
                len(a),
                sum(x == y for x, y in zip(a, b, strict=True)),
                *values,
            )


def continue_units(directory: Path) -> Iterator[Values]:
    """Keep each truncated prefix apart from the complete line."""
    test = list(spaces.projected(directory / "test.txt"))
    queries = spaces.questions(test)
    answers = [a for _, a in queries]
    reference = [p for p, _ in queries]
    predicted = load(directory / "revised")[len(test) :]
    if any(
        b"".join(x) != b"".join(y) for x, y in zip(predicted, reference, strict=True)
    ):
        raise ValueError("Prompt changed")
    for label, train, prefixes in (
        ("supplied", list(spaces.projected(directory / "train.txt")), reference),
        ("inferred", load(directory / "units"), predicted),
    ):
        hits = spaces.continue_rows(train, prefixes, answers)
        yield (label, len(answers), *(f"{n:.9f}" for n in hits))


def decode(rows: list[spaces.Row]) -> Rows:
    """Return projected bytes to the comparable string alphabet."""
    return [tuple(w.decode() for w in row) for row in rows]


def orientation(directory: Path, train: Records, held: Records) -> Iterator[Values]:
    """All controls face exactly the same test pairs and training eligibility."""
    source = Text(lines(train))
    raw = list(spaces.projected(directory / "train.txt"))
    for label, rows in (
        ("projected", raw),
        ("shifted", [shifted(r) for r in raw]),
        ("inferred", load(directory / "units")),
    ):
        for _, group, rule, *stats in orientations(
            source, held, Projection(decode(rows))
        ):
            if rule in {"vote", "parts2", "present2"}:
                yield (label, group, rule, *stats)


def evaluate(job: tuple[Path, Path, str]) -> Table:
    """Run the English Books settings and all of the existing controls."""
    source, work, panel = job
    train, held = divide(source, panel)
    directory = work / panel
    directory.mkdir(parents=True, exist_ok=True)
    binary = work / "align"
    write_rows(directory / "train.txt", train)
    write_rows(directory / "test.txt", held)
    spaces.prepare(
        directory / "train.txt",
        list(spaces.projected(directory / "test.txt")),
        directory,
    )
    for mode in ("normal", "shuffled", "joined"):
        subprocess.run(
            [str(binary), str(directory), "10", "11", mode],
            check=True,
            stdout=subprocess.DEVNULL,
        )
    return {
        "assign": list(endings(directory)),
        "tails": list(complete(directory)),
        "cuts": list(gap_groups(directory, source, held, split=panel not in JOIN)),
        "words": list(boundaries(directory, held, binary)),
        "prefix": list(continue_units(directory)),
        "orient": list(orientation(directory, train, held)),
    }


HEADERS = {
    "assign": "group method win loss tie",
    "tails": "group method types cases answered new hits",
    "cuts": "group cuts gaps",
    "words": "group method lines exact gaps_correct gaps_proposed gaps_original words_correct words_proposed words_original novel_correct novel unseen_correct unseen",
    "prefix": "group cases common preceding four one two",
    "orient": "division group method win loss tie folio_win folio_loss folio_tie",
}


def main() -> None:
    """Train on letters alone, auditing identity of the two projections."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--work", type=Path, default=WORK / "units")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    spaces.build(args.work / "align")
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        blocks = list(pool.map(evaluate, [(args.source, args.work, p) for p in PANELS]))
    for i in range(5):
        a, b = args.work / f"s{i}", args.work / f"j{i}"
        for name in ("train.letters", "units"):
            if (a / name).read_bytes() != (b / name).read_bytes():
                raise ValueError("Training projection changed")
        n = sum(1 for _ in spaces.projected(a / "test.txt"))
        for name in spaces.RULES:
            if load(a / name)[:n] != load(b / name)[:n]:
                raise ValueError("Same input acquired different cuts")
    for name, header in HEADERS.items():
        save(
            args.out / f"units-{name}.tsv",
            f"panel {header}",
            (
                (p, *r)
                for p, block in zip(PANELS, blocks, strict=True)
                for r in block[name]
            ),
        )


if __name__ == "__main__":
    main()

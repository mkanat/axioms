"""Set aside the next spelling before comparing any augmentations of x."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.lexicon.observations.senses.engines import compile_program
from ai.training.lexicon.observations.senses.fresh import AUGMENT, flags, sites
from ai.training.lexicon.observations.senses.propose import frames
from ai.training.lexicon.observations.senses.screen import INDEX, ids
from ai.training.lexicon.observations.senses.training import TRAIN

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.lexicon.observations.senses.fresh import Site

UNKNOWN = 2**32 - 1


def universe() -> dict[str, int]:
    """Recover all existing Frame target, nominee and replacement spellings."""
    options = frames()
    vocab = set(options)
    for groups in options.values():
        for group in groups:
            vocab.update(group)
    if len(vocab) != 4344:
        raise ValueError("Different candidate inventory")
    return ids(vocab)


def book_data() -> None:
    """Keep the immediate columns in order, without reading any questions."""
    AUGMENT.mkdir(parents=True, exist_ok=True)
    origins = universe()
    with (AUGMENT / "origins.txt").open("w", encoding="ascii") as f:
        for code in sorted(origins.values()):
            print(code, file=f)
    subprocess.run(
        [compile_program("profiles", AUGMENT), INDEX / "text", TRAIN, AUGMENT],
        check=True,
    )


def choose(available: dict[int, Site]) -> Iterator[tuple[int, Site]]:
    """Require a single prefix per ordered pair and bound repetition of the target."""
    order = sorted(
        available.items(),
        key=lambda z: (z[1].panel != "head", z[1].priority),
    )
    counts: Counter[tuple[str, str]] = Counter()
    seen: set[tuple[str, str]] = set()
    for i, site in order:
        key = site.previous, site.head
        quota = site.panel, site.head
        if key not in seen:
            seen.add(key)
            if counts[quota] < 16:
                counts[quota] += 1
                yield i, site


def prompts() -> dict[int, Site]:
    """Reconstruct the original assignment in the evaluation layer."""
    ok = flags()
    kept: dict[int, Site] = {}
    totals: defaultdict[str, Counter[str]] = defaultdict(Counter)
    for i, site in sites():
        if site.panel == "mixed":
            continue
        check = ok[i]
        totals[site.panel].update(
            {
                "proposed": 1,
                "book": check.pg,
                "prior": check.prior,
                "both": check.pg and check.prior,
                "kept": int(check.kept),
            }
        )
        if check.kept:
            kept[i] = site
    result = dict(choose(kept))
    for panel, c in sorted(totals.items()):
        c["selected"] = sum(s.panel == panel for s in result.values())
        c["spellings"] = len({s.head for s in result.values() if s.panel == panel})
        print(panel, dict(c))
    return result


def write() -> None:
    """Send only l, x and the earlier partner lists to the comparison."""
    AUGMENT.mkdir(parents=True, exist_ok=True)
    kept = prompts()
    options = frames()
    origins = universe()
    prev = ids({item.previous for item in kept.values()})
    n = (TRAIN / "alpha.bin").stat().st_size
    questions: list[tuple[int, ...]] = []
    for i, site in kept.items():
        x = site.head
        previous = prev[site.previous]
        groups = options[x]
        questions.append(
            (
                origins[x],
                previous if previous < n else UNKNOWN,
                i,
                len(groups[0]),
                *(origins[y] for group in groups for y in group),
            )
        )
    with (AUGMENT / "prompts.tsv").open("w", encoding="ascii") as f:
        for row in sorted(questions):
            print(*row, sep="\t", file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("book", "questions"))
    if parser.parse_args().stage == "book":
        book_data()
    else:
        write()

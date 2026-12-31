"""Run the existing factual completion procedures with one heading file."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.completion.evaluate import PANEL as EARLIER
from ai.training.definitions.run import Corpus
from ai.training.definitions.study import FRESH
from ai.training.inferred.collisions import RUNS, folder_for, resolve
from ai.training.inferred.prepare import OUT
from ai.training.subjects.run import Text
from ai.training.subjects.study import PANEL, predict, response

if TYPE_CHECKING:
    from pathlib import Path

PANELS = {
    "dev": (EARLIER, EARLIER.with_name("replication.tsv"), FRESH),
    "atlas": (PANEL / "atlas.tsv",),
    "plain": (PANEL / "plain.tsv",),
}


def visible(path: Path) -> list[str]:
    """Extract prompts only. Follow the original exclusion of prose prompts."""
    result = []
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            kind, _, rest = line.partition("\t")
            if kind not in {"prose", "explanation"}:
                result.append(rest.partition("\t")[0])
    return result


def run(cut: str, prompt: str | None = None) -> None:
    """Record every original method unchanged, including free completion."""
    folder = folder_for(cut)
    book = Corpus(folder)
    text = Text(folder / "train.txt", book)
    resolve(cut, book, folder, text)
    print(
        cut,
        sum(map(bool, book.names)),
        "eligible rows",
        len(book.pages),
        "distinct",
        flush=True,
    )
    if prompt is not None:
        result = response(book, text, prompt)
        for key in ("combined", "subject", "primary", "free"):
            print(key, result[key])
        return
    for panel, paths in PANELS.items():
        prompts = [p for path in paths for p in visible(path)]
        predict(book, text, prompts, OUT / cut / f"{panel}.tsv")


def main() -> None:
    """Keep the supplied title comparison separate and explicitly requested."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cuts", nargs="+", choices=RUNS)
    parser.add_argument("--prompt", help="Answer a single prefix without scoring")
    args = parser.parse_args()
    for cut in args.cuts:
        run(cut, args.prompt)


if __name__ == "__main__":
    main()

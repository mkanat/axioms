"""Produce continuations, retaining the inferred descriptors and alternatives."""

from __future__ import annotations

import argparse
import csv
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.definitions.run import Corpus
from ai.training.names.run import SOURCES
from ai.training.phrasing.data import OUT as PREVIOUS
from ai.training.phrasing.data import prompts
from ai.training.phrasing.descriptions.decide import (
    METHODS,
    additions,
    methods,
    winners,
)
from ai.training.phrasing.descriptions.gather import Study
from ai.training.subjects.run import Text

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.phrasing.descriptions.gather import Survey

OUT = PREVIOUS / "descriptions"
HERE = Path(__file__).parent
PANELS = ("names", "previous", "test")


def starts(panel: str) -> list[str]:
    """Keep the earlier test and the new test distinct throughout."""
    if panel == "test":
        return (HERE / "prompts.tsv").read_text(encoding="utf-8").splitlines()
    return prompts({"names": "dev", "previous": "test"}[panel])


def record(q: Survey, words: list[str]) -> dict[str, str]:
    """Report what other names taught us, whether or not it changed the result."""
    learned = additions(words, q)
    forward = q.forward
    selected = forward.ranked[0] if forward.ranked else None
    scores = {e.title: methods(e, q.cues, learned) for e in q.choices}
    return {
        "prompt": q.prompt,
        "row": str(q.row),
        "subject": q.title,
        "origins": " ".join(words[x] for x in q.cues),
        "ending": " ".join(words[x] for x in forward.ending),
        "context": words[forward.context],
        "titles": str(forward.used),
        "word": words[selected.code] if selected else "",
        "repeated": str(selected.titles if selected else 0),
        "added": words[learned.after],
        "before_word": words[learned.before],
        "count_word": words[learned.count],
        "prior": q.prior,
        **winners(scores),
    }


def evidence(q: Survey, words: list[str]) -> Iterator[dict[str, str]]:
    """Recover eligible alternatives and the positions of every active origin."""
    learned = additions(words, q)
    for e in q.choices:
        choices = methods(e, q.cues, learned)
        places = " ".join(
            f"{words[x]}/{p.opening}/{p.before}/{p.after}"
            for x, p in e.positions.items()
        )
        yield {
            "title": e.title,
            "row": str(e.row),
            "original": str(int(e.original)),
            "local": str(int(e.local)),
            "at": str(e.at),
            "back": str(e.back),
            "end": str(e.ending),
            "aligned": str(e.outside.aligned),
            "both": str(e.outside.both),
            "positions": places,
            **{k: str(choices[k].points) if k in choices else "" for k in METHODS},
        }


def save(study: Study, source: str, panel: str) -> None:
    """Freeze the record and alternatives without any answer key."""
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{source}-{panel}.tsv"
    archive = path.with_suffix(".rows")
    words = study.book.table.words
    with (
        path.open("w", encoding="utf-8", newline="") as rows,
        archive.open("w", encoding="utf-8", newline="") as history,
    ):
        predictions = csv.writer(rows, delimiter="\t", lineterminator="\n")
        observations = csv.writer(history, delimiter="\t", lineterminator="\n")
        have_header = False
        for i, prompt in enumerate(starts(panel)):
            q = study.question(prompt)
            line = record(q, words)
            if not i:
                predictions.writerow(["i", *line])
            predictions.writerow([i, *line.values()])
            for item in evidence(q, words):
                if not have_header:
                    observations.writerow(["i", *item])
                    have_header = True
                observations.writerow([i, *item.values()])
            if (i + 1) % 50 == 0:
                print(path.name, i + 1, flush=True)
    for dest in (path, archive):
        print(dest, sha256(dest.read_bytes()).hexdigest(), flush=True)


def main() -> None:
    """Reproduce a panel or trace the evidence for one or more prompts."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    parser.add_argument("--panel", choices=PANELS, default="test")
    parser.add_argument("--ask", nargs="+")
    args = parser.parse_args()
    folder = ROOT / args.source
    book = Corpus(folder)
    study = Study(book, Text(folder / "train.txt", book))
    if not args.ask:
        save(study, args.source, args.panel)
        return
    for prompt in args.ask:
        survey = study.question(prompt)
        result = record(survey, book.table.words)
        print(result)
        selected = {result[k].partition("|")[0] for k in METHODS}
        for entry in evidence(survey, book.table.words):
            if entry["title"] in selected:
                print(entry)


if __name__ == "__main__":
    main()

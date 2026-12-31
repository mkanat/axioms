"""Prepare unlabelled request streams in a reproducible order."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.inquiries.changes import invented, natural
from ai.training.inquiries.data import ROOT, SPLITS, Prompt, requests
from ai.training.inquiries.issue import check_input, digest, paths, usable

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

WORK = ROOT / "changes"
EXPERIMENTS = ("written", *SPLITS)


def materials(split: str) -> tuple[Path, ...]:
    """Name the visible source files used to construct each comparison."""
    if split == "written":
        return (
            ROOT / "train" / "examples.jsonl",
            *(invented.MATERIAL / f"{t}.tsv" for t in invented.TOPICS),
        )
    return paths(split)


def seal(files: tuple[Path, ...], output: Path) -> None:
    """Commit the digests only after all input and output streams are closed."""
    with TemporaryDirectory(dir=output.parent) as tmp:
        target = Path(tmp) / "manifest"
        with target.open("w", encoding="utf-8") as f:
            for p in files:
                print(digest(p), p, sep="  ", file=f)
        target.replace(output)


def check(files: tuple[Path, ...], manifest: Path) -> None:
    """Verify recorded sources, order, size and contents before opening a ledger."""
    lines = manifest.read_text(encoding="utf-8").splitlines()
    for p, line in zip(files, lines, strict=True):
        expected, old = line.split("  ", 1)
        if p != Path(old) or digest(p) != expected:
            raise ValueError(f"File changed {p}")


def all_prompts(split: str) -> Iterator[Prompt]:
    """Produce prompts from the natural text or from the independent authors."""
    known = natural.vocabulary()
    if split == "written":
        for _, tasks in invented.prepare(known):
            for t in tasks.values():
                yield t.prompt
    else:
        for _, task in natural.prepare(split, known):
            yield from task.prompts.values()


def ordered(groups: Iterable[Prompt]) -> dict[str, str]:
    """Include each prompt only once, checking for collisions."""
    pool: dict[str, str] = {}
    for q in groups:
        if not (q.passage and q.question and usable(q.passage) and usable(q.question)):
            raise ValueError("Invalid prompt")
        key = natural.address(q)
        pair = json.dumps(q, ensure_ascii=False, separators=(",", ":"))
        if pool.setdefault(key, pair) != pair:
            raise ValueError("Address collision")
    return {k: pool[k] for k in sorted(pool)}


def inputs(split: str) -> tuple[Path, ...]:
    """Record changed prompts and counts separately from the original archive."""
    folder = WORK / split
    return (*materials(split), folder / "sample.tsv", folder / "questions.jsonl")


def make(split: str) -> None:
    """Save the complete unlabeled sequence and count the sampled questions."""
    for p in materials(split):
        if p.suffix == ".jsonl":
            check_input(p)
    dest = WORK / split
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest) as tmp:
        stage = Path(tmp)
        with (stage / "sample.tsv").open("w", encoding="utf-8") as f:
            print("family\tassigned\teligible\tchosen\tdistinct\tprompts", file=f)
            if split == "written":
                n = sum(1 for _ in invented.frames())
                print(
                    "frames",
                    n,
                    n,
                    n,
                    n,
                    n * sum(1 for _ in invented.cells()),
                    sep="\t",
                    file=f,
                )
            else:
                _, counts = natural.choose(requests(split))
                for family, c in counts.items():
                    print(
                        family,
                        c["assigned"],
                        c["eligible"],
                        c["chosen"],
                        c["distinct"],
                        4 * c["chosen"],
                        sep="\t",
                        file=f,
                    )
        data = ordered(all_prompts(split))
        with (stage / "questions.jsonl").open("w", encoding="utf-8") as f:
            for row in data.values():
                print(row, file=f)
        for p in stage.iterdir():
            p.replace(dest / p.name)
        seal(inputs(split), dest / "prepared.sha256")
    print(split, len(data), "distinct queries", digest(dest / "questions.jsonl"))


def stream(split: str) -> Iterator[Prompt]:
    """Validate the input, withholding all group membership from writers."""
    check(inputs(split), WORK / split / "prepared.sha256")
    key = ""
    with (WORK / split / "questions.jsonl").open(encoding="utf-8") as f:
        for line in f:
            p, q = json.loads(line)
            value = Prompt(tuple(p), tuple(q))
            old, key = key, natural.address(value)
            if old >= key:
                raise ValueError("Duplicated or reordered request")
            yield value


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=EXPERIMENTS)
    make(parser.parse_args().split)

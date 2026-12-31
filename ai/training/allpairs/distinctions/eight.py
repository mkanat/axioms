"""Verify examples requiring all eight surroundings, reading only raw text."""

from __future__ import annotations

import subprocess
import sys

from ai.training.corpus.links.lookup import Paragraphs

from .prepare import HOME, LINKS, OUTSIDE, WORK, raw
from .report import save


def table() -> list[str]:
    """Derive the ASCII projection of each code point from this Python installation."""
    info = []
    for i in range(sys.maxunicode + 1):
        c = chr(i)
        w = "-" if c.isspace() else OUTSIDE.sub("", c.casefold())
        if w:
            info.append(f"{i} {w}")
    return [str(len(info)), *info]


def window(line: str, i: int) -> tuple[str, int]:
    """Use the originally tokenized text for one test or comparison."""
    letters, cuts = raw(line)
    return ("...." + letters.decode("ascii") + "....")[i : i + 10], 1 + int(
        i + 1 in cuts
    )


def select() -> dict[int, tuple[str, int, int]]:
    """Use every case needing eight positions at full scale."""
    result = {}
    with (
        (WORK / "mass2.subsets").open(encoding="utf-8") as src,
        (WORK / "mass.query").open(encoding="utf-8") as labels,
        Paragraphs("test") as docs,
    ):
        for line, query in zip(src, labels, strict=True):
            numbers = list(map(int, line.split()))
            if numbers[-2] != 8:
                continue
            page, row, slot, *_, target = map(int, query.split())
            x, y = window(docs.text(row), slot)
            if page != numbers[0] or target != y or "." in x:
                raise ValueError("Invalid test position")
            result[page] = (x, y, docs.page(page).revision)
    return result


def run() -> None:
    """Check all requested omissions have the opposite placement in training."""
    requests = select()
    lines = table() + [f"{p} {y} {w}" for p, (w, y, _) in requests.items()]
    exe = WORK / "witnesses"
    masks = WORK / "masks.tsv"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-pedantic",
            "-O3",
            HOME / "eight.cpp",
            "-o",
            exe,
        ],
        check=True,
    )
    run = subprocess.run(
        [exe, LINKS / "train.txt", masks],
        input="\n".join(lines) + "\n",
        capture_output=True,
        check=True,
        text=True,
    )
    print(run.stderr, flush=True)
    if (
        run.stderr.split()
        != (WORK / "mass2.counts")
        .read_text(encoding="ascii")
        .splitlines()[-1]
        .split()[2::2]
    ):
        raise ValueError("Raw gap or paragraph total mismatch")
    verify(run.stdout, requests)
    save("masks.tsv", masks.read_text(encoding="ascii"))


def verify(output: str, requests: dict[int, tuple[str, int, int]]) -> None:
    """Verify one example of every reported difference including the center."""
    saved = ["page\trevision\tomit\tsame\tother\trow\tslot\tsource_revision"]
    with Paragraphs("train") as docs:
        for line in output.splitlines():
            p, k, a, b, row, i = map(int, line.split())
            x, y, rev = requests[p]
            w, z = window(docs.text(row), i)
            miss = [j for j in range(10) if w[j] != x[j]]
            if miss != ([] if not k else [k - 1 if k <= 4 else k + 1]) or (y == z) != (
                k == 0
            ):
                raise ValueError("Incorrect omission")
            saved.append(
                "\t".join(
                    map(str, (p, rev, k, a, b, row, i, docs.by_row(row).revision))
                )
            )
    if len(saved) != 1 + 9 * len(requests):
        raise ValueError("Incomplete audit")
    save("eight.tsv", "\n".join(saved) + "\n")


if __name__ == "__main__":
    run()

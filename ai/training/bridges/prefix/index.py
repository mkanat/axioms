"""Give the open completion writer a separate position index limited to B."""

from __future__ import annotations

import subprocess
from pathlib import Path

from ai.training.bridges.prefix.requests import WORK
from ai.training.bridges.tables import PG, Books
from ai.training.completion import build_large
from ai.training.completion.index import Index

HERE = WORK / "index"


def prepare() -> None:
    """Stop on a book boundary and verify every indexed row against that limit."""
    p = Index(PG / "index")
    books = Books.find(p)
    stop = books.starts[books.cut]
    limit = stop - 2 - p.row(stop)
    HERE.mkdir(exist_ok=True, parents=True)
    build_large.prepare(PG / "train.txt", HERE, limit)
    exe = WORK / "order"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            Path(build_large.__file__).with_name("order.cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    subprocess.run([exe, HERE], check=True)
    local = Index(HERE)
    if (
        local.text != p.text[:stop]
        or local.words != p.words[: len(local.words)]
        or len(local.positions) != limit
    ):
        raise ValueError("Incorrect source boundary")
    build_large.audit(local)


if __name__ == "__main__":
    prepare()

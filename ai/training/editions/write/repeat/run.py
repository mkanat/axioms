"""Read an earlier origin from the same passage, then resume natural writing."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.repeat.cases import DATA, FRESH, HERE, TRANSFER, cases
from ai.training.editions.write.run import END, directions

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.repeat.cases import Case
    from ai.training.editions.write.run import Direction, Seq

ARMS = (
    "base",
    "carry",
    "word",
    "patch",
    "borrow",
    "frequent",
    "memory",
    "repeated",
    "narrow",
    "distance",
)


def compile_program(out: Path = DATA) -> Path:
    """Compile with the original alignment and writing headers."""
    out.mkdir(parents=True, exist_ok=True)
    target = out / "carry"
    with TemporaryDirectory(dir=out) as tmp:
        p = Path(tmp) / target.name
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-O3",
                HERE / "carry.cpp",
                "-o",
                p,
            ],
            check=True,
        )
        p.replace(target)
    return target


def select(split: str) -> list[Direction]:
    """Keep natural and controlled prompts separate."""
    return (
        [TRANSFER]
        if split == FRESH
        else list(directions(None, None, 1, words_only=False))
    )


def write(d: Direction, split: str, exe: Path) -> None:
    """Give the writer only source positions, an opening and optional observed origins."""
    root = DATA / f"{split}.{d.name}"
    root.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=DATA) as tmp:
        folder = Path(tmp)
        target = folder / "lexical"
        terms = {w for _, y in d.examples("train") for w in y if w[0].isalnum()}
        target.write_text(" ".join(sorted(terms)) + "\n", encoding="utf-8")
        with (folder / "requests").open("w", encoding="utf-8") as f:
            for t in cases(d, split):
                f.write(t.q.message())
        with (
            (folder / "requests").open("rb") as prompts,
            (folder / "answers").open("wb") as answers,
        ):
            subprocess.run(
                [exe, d.folder / "train", target],
                stdin=prompts,
                stdout=answers,
                check=True,
            )
        for file in folder.iterdir():
            file.replace(root / file.name)


class Response(NamedTuple):
    """Keep the origins, counts, control words and all submitted outputs."""

    earlier: int
    current: int
    n: int
    sites: int
    depth: int
    witness: int
    borrowed: str
    common: str
    n_link: int
    sites_link: int
    depth_link: int
    witness_link: int
    answer: tuple[Seq, ...]

    @classmethod
    def parse(cls, line: str, t: Case) -> Response:
        """Require that all options issue the same words up to the repeat."""
        data = line.rstrip("\n").split("\t")
        if len(data) != len(ARMS) + 12:
            raise ValueError("Incomplete result")
        texts = tuple(tuple(y.split()) for y in data[12:])
        e, c, n, m, d, w = map(int, data[:6])
        u, v, h, g = map(int, data[8:12])
        r = cls(e, c, n, m, d, w, data[6], data[7], u, v, h, g, texts)
        q = t.q
        for y in texts:
            if y[-1] != END or END in y[:-1] or y[: len(q.prefix)] != q.prefix:
                raise ValueError("Opening or End changed")
            if r.current < 0 or r.earlier < 0:
                if y != texts[0]:
                    raise ValueError("Action without an earlier origin")
            elif y[: r.current] != texts[0][: r.current]:
                raise ValueError("Premature change")
        if r.n and (
            r.n < 2 or r.sites < r.n or texts[1][r.current] != texts[0][r.earlier]
        ):
            raise ValueError("Unsupported use of an earlier association")
        if r.n_link and (r.n_link < 2 or r.sites_link < r.n_link or r.witness_link < 0):
            raise ValueError("Unsupported use of a trained recurring association")
        return r


def replies(d: Direction, split: str) -> Iterator[tuple[Case, Response]]:
    """Match every saved answer against the inputs used for grading."""
    root = DATA / f"{split}.{d.name}"
    with (
        (root / "requests").open(encoding="utf-8") as requests,
        (root / "answers").open(encoding="utf-8") as answers,
    ):
        for t, p, r in zip(cases(d, split), requests, answers, strict=True):
            if t.q.message() != p:
                raise ValueError("Question mismatch")
            yield t, Response.parse(r, t)


def generate(split: str) -> None:
    """Study each edition pair independently."""
    exe = compile_program()
    for d in select(split):
        write(d, split, exe)
        print(split, d.name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test", FRESH])
    generate(parser.parse_args().split)

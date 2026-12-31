"""Give each follow-up one visible question and receive all proposals before advancing."""

from __future__ import annotations

import subprocess
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple, Self

from ai.training.descriptions.write.encode import HERE
from ai.training.descriptions.write.run import publish

if TYPE_CHECKING:
    from types import TracebackType
    from typing import TextIO


def binary(base: Path, area: str) -> Path:
    """Compile inside the experiment's own area using the common position tables."""
    folder = base / area
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "make"
    unit = HERE / area / "make.cpp"
    dependencies = [
        unit,
        HERE.parent.parent / "prose" / "position.hpp",
        *HERE.glob("*.hpp"),
        *unit.parent.glob("*.hpp"),
    ]
    if path.is_file() and all(
        file.stat().st_mtime_ns <= path.stat().st_mtime_ns for file in dependencies
    ):
        return path
    with TemporaryDirectory(dir=folder) as name:
        out = Path(name) / "reader"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                unit,
                "-o",
                out,
            ],
            check=True,
        )
        out.replace(path)
    return path


class Reply(NamedTuple):
    """Keep the training source and the full remaining answer."""

    donor: int
    state: str
    words: str


class Response(NamedTuple):
    """Retain evidence fields separately from the proposed words."""

    details: tuple[int, ...]
    proposals: dict[str, Reply]


class Reader:
    """Load a single training vocabulary and expose the same interface for live use."""

    def __init__(self, base: Path, area: str) -> None:
        """No labelled data or hidden length is needed after training."""
        root = base / "index"
        program = binary(base, area)
        self.words = (root / "words").read_text(encoding="utf-8").splitlines()
        self.ids = {w: i for i, w in enumerate(self.words)}
        self.process = subprocess.Popen(
            [program, root],
            text=True,
            encoding="ascii",
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
        )

    def __enter__(self) -> Self:
        """Start the single persistent reader."""
        self.process.__enter__()
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        err: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        """Finish the final reply before returning control."""
        self.process.__exit__(kind, err, trace)
        if kind is None and self.process.returncode != 0:
            raise RuntimeError(f"Reader failed with code {self.process.returncode}")

    def encode(self, line: str) -> list[int]:
        """Give distinct new spellings distinct positive numbers."""
        result = []
        for s in line.casefold().split():
            n = self.ids.setdefault(s, len(self.words))
            if n == len(self.words):
                self.words.append(s)
            result.append(n)
        return result

    def ask(self, paragraph: str, prefix: str = "") -> Response:
        """Take tokenized text. The underlying reader decides on a single prompt."""
        p = self.encode(paragraph)
        known = self.encode(prefix)
        out, source = self.process.stdin, self.process.stdout
        if out is None or source is None:
            raise RuntimeError("Writer unavailable")
        out.write(" ".join(map(str, (len(p), len(known), *p, *known))) + "\n")
        out.flush()
        line = source.readline()
        if not line:
            raise RuntimeError("Writer stopped early")
        info, *rows = line.rstrip("\n").split("\t")
        result = {}
        for row in rows:
            rule, page, state, *words = row.split()
            if (
                rule in result
                or state not in {"end", "limit", "pass"}
                or (state == "pass" and words)
            ):
                raise ValueError(row)
            text = " ".join(self.words[int(i)] for i in words)
            result[rule] = Reply(int(page), state, text)
        return Response(tuple(map(int, info.split())), result)


class Trial(NamedTuple):
    """One complete ledger from a source split."""

    split: str
    mode: str = "blank"


def issue(base: Path, requests: Path, folder: Path, trial: Trial, *, area: str) -> None:
    """Read and answer one line at a time and seal all published outputs."""
    split, mode = trial
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as name:
        temp = Path(name)
        with (
            ExitStack() as stack,
            Reader(base, area) as reader,
            requests.open(encoding="utf-8") as f,
            (temp / f"{split}.{mode}.events.tsv").open(
                "w", encoding="utf-8"
            ) as evidence,
        ):
            files: dict[str, TextIO] = {}
            for i, line in enumerate(f):
                r, k, prompt, known = line.rstrip("\n").split("\t")
                if (
                    not r.isdecimal()
                    or int(k) != len(known.split())
                    or bool(known) != (mode == "prefix")
                ):
                    raise ValueError(line)
                response = reader.ask(prompt, known)
                if not i:
                    for label in response.proposals:
                        path = temp / f"{split}.{label}.{mode}.tsv"
                        files[label] = stack.enter_context(
                            path.open("w", encoding="utf-8")
                        )
                if response.proposals.keys() != files.keys():
                    raise ValueError("Missing a proposal")
                print(r, k, *response.details, sep="\t", file=evidence)
                for label, reply in response.proposals.items():
                    print(r, k, reply.state, reply.words, sep="\t", file=files[label])
                if i and not i % 10_000:
                    print(i, "answered", flush=True)
        publish(folder, temp, f"{split}.{mode}")

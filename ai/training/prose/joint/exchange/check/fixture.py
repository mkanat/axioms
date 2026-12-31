"""Exercise the exchange binaries on positive, negative and long-distance witnesses."""

from __future__ import annotations

import subprocess
from array import array
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.completion.index import build
from ai.training.prose.joint.gap.check.replay import (
    DECISION,
    HEADER,
    affordable,
    ballots,
    compile_cpp,
)

from .proof import Survey
from .replay import EXCHANGE, Files, Raw
from .votes import MODES, propose

if TYPE_CHECKING:
    from .votes import Record

HERE = Path(__file__).resolve().parent
LITERAL = Struct("<I28x")
SCRATCH = EXCHANGE / "check"
type Row = tuple[str, ...]
type Choices = tuple[Record | None, Record | None]


def examples() -> tuple[list[Row], list[int], list[Row]]:
    """Construct cases absent or infrequent in a small natural sample."""
    tail = tuple("12345")
    suffix = tuple(f"s{j}" for j in range(30))
    long = tuple(f"v{j}" for j in range(40))
    rows: list[Row] = [
        ("has", "red", "fruit", "red", "is", "red"),
        ("has", "blue", "fruit", "blue", "is", "blue"),
        ("see", "red", "now", "red", *tail),
        ("see", "blue", "now", "blue", *tail),
        ("green", "other", "green", *tail),
        tuple("xuapwa"),
        tuple("xupbwb"),
        ("left", "first", *suffix, *tail, "first"),
        ("left", "second", *suffix, *tail, "second"),
        ("old", *(("between",) * 35), "old"),
        (*long, "first", "again", "first"),
        (*long, "second", "again", "second"),
        ("who", "uno", "where", "uno"),
        ("who", "dos", "where", "dos"),
        ("who", "uno", "where", "uno"),
    ]
    pages = [*range(1, 13), 20, 20, 21]
    prompts: list[Row] = [
        ("has", "unknown", "fruit"),
        ("see", "green", "now"),
        tuple("xuppw"),
        ("left", "old", *suffix),
        (*long, "novel", "again"),
        ("who", "tres", "where"),
    ]
    return rows, pages, prompts


def write(root: Path, source: Raw, prompts: list[Row]) -> list[Choices]:
    """Supply only raw opening widths and complete Python gap ballots."""
    targets = root / "prose" / "dev"
    saved = root / "prose" / "literal"
    targets.mkdir()
    saved.mkdir()
    starts = array("I", [2])
    words = array("I", [0, 0])
    expected: list[Choices] = []
    with (root / "forecasts").open("wb") as out, (saved / "dev.one").open("wb") as one:
        for row in prompts:
            q = source.encode(row)
            words.extend((*q, 0))
            starts.append(len(words))
            for cut in range(1, len(row) + 1):
                i = len(expected)
                prefix = q[:cut]
                width = source.width(prefix)
                one.write(LITERAL.pack(width))
                lower, _ = affordable(source, prefix, width)
                sites = source.sites(prefix, lower)
                if sites:
                    out.write(HEADER.pack(i, lower))
                    for ballot in ballots(source, sites, width):
                        out.write(DECISION.pack(*ballot))
                expected.append(propose(source, i, prefix, sites))
    (targets / "text").write_bytes(words.tobytes())
    (targets / "starts").write_bytes(starts.tobytes())
    return expected


def challenge(root: Path) -> None:
    """Compare the actual C++ programs to every expected address and ballot."""
    rows, pages, prompts = examples()
    source = Raw(rows, pages)
    text = root / "train.txt"
    text.write_text("".join(" ".join(row) + "\n" for row in rows), encoding="utf-8")
    build(text, root / "links" / "index")
    train = root / "prose" / "train"
    train.mkdir(parents=True)
    (train / "pages").write_bytes(array("I", pages).tobytes())
    expected = write(root, source, prompts)
    for name in ("write", "prove"):
        compile_cpp(HERE.parent / (name + ".cpp"), root / name)
    subprocess.run([root / "write", root, "dev", root / "forecasts", root], check=True)
    subprocess.run([root / "prove", root, root, root], check=True)
    survey = Survey(source)
    files = [Files(mode, root) for mode in MODES]
    for i, choices in enumerate(expected):
        for data, a in zip(files, choices, strict=True):
            data.compare(i, a, survey)
    for data in files:
        data.report()
        for label in (
            "unknown_recipient",
            "known_six",
            "known_distance",
            "new_distance",
            "repeated_return",
            "vote_tied",
        ):
            if not data.tally[label]:
                raise ValueError(f"Unexercised fixture {label}")
    if not survey.repeats[(source.ids["old"], 36)]:
        raise ValueError("Missing return beyond 32")
    if not any(a is not None and a.length > 32 for _, a in expected):
        raise ValueError("No long placement")


def run() -> None:
    """Build and remove all fixture programs and generated tables privately."""
    SCRATCH.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=SCRATCH) as folder:
        challenge(Path(folder))


if __name__ == "__main__":
    run()

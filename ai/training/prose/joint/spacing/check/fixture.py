"""Give the actual C++ writer every short binary paragraph and ternary opening."""

from __future__ import annotations

import subprocess
from array import array
from collections import Counter
from itertools import product
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.completion.index import build
from ai.training.prose.joint.gap.check.panels import Pilot
from ai.training.prose.joint.gap.check.replay import compile_cpp

from .align import search
from .direct import Paragraph, exhaustive
from .replay import SPACING, Output

if TYPE_CHECKING:
    from ai.training.prose.joint.gap.check.replay import Words

    from .align import Result

HERE = Path(__file__).resolve().parent
SCRATCH = SPACING / "check"
WIDTH = Struct("<I28x")
MAXIMUM = 5
type Case = tuple[tuple[str, ...], tuple[str, ...]]
type Rows = list[tuple[Paragraph, ...]]


def binary() -> list[Case]:
    """Use every nonempty binary row through length five and ternary query."""
    prompts = tuple("".join(words) for words in product("abc", repeat=MAXIMUM))
    return [
        (("".join(words),), prompts)
        for n in range(1, MAXIMUM + 1)
        for words in product("ab", repeat=n)
    ]


def boundaries() -> list[Case]:
    """Force repeated tokens, site ties, exact budget limits and long extensions."""
    return [
        (("abbc",), ("abbbc",)),
        (("abbbc",), ("abbc",)),
        (("bac",), ("abc",)),
        (("aac",), ("abc",)),
        (("abc",), ("aac",)),
        (("a", "b"), ("ab",)),
        (("ayb", "azbc"), ("axb",)),
        (("aybcat", "azbcar", "avbchu"), ("axb",)),
        (("axb",) * 512, ("ab",)),
        (("axb",) * 513, ("ab",)),
        (("paxb",) + ("axb",) * 512, ("pab",)),
        (("a" * 40 + "ybc",), ("a" * 40 + "xbc",)),
        (("py" + "a" * 32 + "b",), ("px" + "a" * 32 + "b",)),
    ]


def encode(i: int, sequence: str) -> str:
    """Assign disjoint alphabets so each prompt can match only its own case."""
    return " ".join(f"g{i}{symbol}" for symbol in sequence) + "\n"


def prepare(root: Path, cases: list[Case]) -> tuple[Pilot, Rows]:
    """Build normal text and index tables using independent alphabets."""
    root.mkdir()
    for k, name in enumerate(("train", "dev")):
        lines = [encode(i, words) for i, case in enumerate(cases) for words in case[k]]
        (root / (name + ".txt")).write_text("".join(lines), encoding="utf-8")
        (root / (name + ".ids")).write_text(
            "".join(f"{j // 3}\n" for j in range(len(lines))), encoding="ascii"
        )
    source = Pilot(root)
    build(root / "train.txt", root / "links" / "index")
    rows: Rows = []
    start = 2
    for i, (training, prompts) in enumerate(cases):
        group = []
        for words in training:
            ids = source.encode(tuple(encode(i, words).split()))
            group.append(Paragraph(start, ids))
            start += 1 + len(ids)
        rows.extend([tuple(group)] * len(prompts))
    return source, rows


def expectations(root: Path, source: Pilot, rows: Rows) -> dict[Words, Result]:
    """Build the original positional tables and compute every expected decision."""
    held = root / "prose" / "dev"
    literal = root / "prose" / "literal"
    held.mkdir(parents=True)
    literal.mkdir()
    starts = array("I", [2])
    text = array("I", [0, 0])
    pages = array("I")
    known: dict[Words, tuple[int, Result]] = {}
    stats: Counter[str] = Counter()
    with (literal / "dev.one").open("wb") as f:
        for row, (page, q) in enumerate(source.dev):
            pages.append(page)
            text.extend((*q, 0))
            starts.append(len(text))
            for cut in range(1, len(q) + 1):
                prefix = q[:cut]
                if prefix not in known:
                    w, expected = exhaustive(prefix, rows[row])
                    projected = search(source, prefix, w, stats)
                    if projected != expected or w != source.width(prefix):
                        raise ValueError(f"Independent placements disagree at {prefix}")
                    known[prefix] = w, expected
                f.write(WIDTH.pack(known[prefix][0]))
    (held / "starts").write_bytes(starts.tobytes())
    (held / "text").write_bytes(text.tobytes())
    (held / "pages").write_bytes(pages.tobytes())
    print("unique prompts", len(known), *sorted(stats.items()))
    return {key: value[1] for key, value in known.items()}


def sample(page: int) -> bool:
    """Apply the article sampling rule using unbounded integer arithmetic."""
    return page * 11400714819323198485 % (2**64) < 2**58


def evaluate(
    exe: Path, root: Path, source: Pilot, expected: dict[Words, Result]
) -> None:
    """Check the writer on all requests, then on sampled whole articles."""
    for pilot in (True, False):
        subprocess.run([exe, root, "dev", str(int(pilot)), root], check=True)
        output = Output(root)
        i = 0
        for page, q in source.dev:
            for cut in range(1, len(q) + 1):
                if pilot or sample(page):
                    output.compare(i, source, expected[q[:cut]])
                i += 1
        output.finish()


def run() -> None:
    """Exercise both the complete and article-sampled writer on toy paragraphs."""
    SCRATCH.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=SCRATCH) as temp:
        exe = Path(temp) / "writer"
        compile_cpp(HERE.parent / "write.cpp", exe)
        for name, cases in (("binary", binary()), ("boundaries", boundaries())):
            root = Path(temp) / name
            source, rows = prepare(root, cases)
            expected = expectations(root, source, rows)
            evaluate(exe, root, source, expected)


if __name__ == "__main__":
    run()

"""Give the writer a prompt and save its blind continuation."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT, Index
from ai.training.corpus.overlap import excluded

if TYPE_CHECKING:
    from collections.abc import Iterator

HOME = Path(__file__).parent
WORK = ROOT / "allpairs/continuing"
LENGTH = {"brown": 8, "books": 8, "wiki": 32, "pg19": 32}
METHODS = (
    "literal",
    "suffix",
    "three",
    "all",
    "reverse",
    "even",
    "odd",
    "both",
    "keep",
)
MISSING = (1 << 32) - 1
LIMIT = 6


@dataclass(frozen=True)
class Prompt:
    """Address one prompt and its source for the deferred check."""

    document: str
    row: int
    visible: tuple[str, ...]


def prompts(corpus: str, split: str) -> Iterator[Prompt]:
    """Sample by row ID and presence of a prefix alone."""
    base = ROOT / corpus
    width = LENGTH[corpus]
    omit = excluded(split) if corpus == "pg19" else set()
    samples: dict[str, list[Prompt]] = defaultdict(list)
    with (
        (base / f"{split}.txt").open(encoding="utf-8") as rows,
        (base / f"{split}.ids").open(encoding="utf-8") as docs,
    ):
        for i, (line, doc) in enumerate(zip(rows, docs, strict=True)):
            doc_id = doc.strip()
            if doc_id in omit:
                continue
            prefix = line.casefold().split(None, width)[:width]
            if len(prefix) == width:
                p = Prompt(doc_id, i, tuple(prefix))
                if corpus == "pg19":
                    samples[doc_id].append(p)
                else:
                    yield p
    for group in samples.values():
        yield from sorted(group, key=order)[:100]


def order(p: Prompt) -> bytes:
    """Obtain deterministic per-document sampling order."""
    return hashlib.sha256(f"{p.document}/{p.row}".encode()).digest()


def encode(index: Index, words: tuple[str, ...]) -> str:
    """Hide the distinction between novel words from the training lookup."""
    return " ".join(str(w if w >= 0 else MISSING) for w in index.encode(words))


def build(exe: Path) -> None:
    """Compile the writer once for the whole split."""
    exe.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-pedantic",
            str(HOME / "write.cpp"),
            "-o",
            str(exe),
        ],
        check=True,
    )


def writer(exe: Path, corpus: str, limit: int) -> list[str]:
    """Supply just the training index, training document IDs and length cap."""
    return [
        str(exe),
        str(ROOT / corpus / "index"),
        str(ROOT / corpus / "train.ids"),
        str(limit),
    ]


def sha(path: Path) -> str:
    """Stream a digest without retaining the training text."""
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def seal(split: str, corpus: str) -> str:
    """Bind the saved evidence to all inputs, requests and responses."""
    inputs = [HOME / name for name in ("plan.md", "run.py", "write.cpp")]
    inputs.extend(
        Path("ai/training") / name
        for name in ("corpus/overlap.py", "corpus/overlap.tsv", "completion/index.py")
    )
    base = ROOT / corpus
    archive = HOME / "../../corpus/prepared.sha256"
    hashes = {
        Path(p): h
        for line in archive.read_text(encoding="utf-8").splitlines()
        for h, p in [line.split()]
    }
    inputs.extend(base / name for name in ("train.ids", f"{split}.ids", f"{split}.txt"))
    inputs.extend(
        base / "index" / name
        for name in ("text", "words", "positions", "counts", "starts")
    )
    inputs.extend(WORK / split / f"{corpus}.{ext}" for ext in ("prompts", "replies"))
    record = []
    for path in inputs:
        actual = sha(path)
        if path in hashes and hashes[path] != actual:
            raise ValueError(f"Changed corpus file {path}")
        rel = path.resolve().relative_to(Path.cwd())
        record.append(f"{actual}  {rel}\n")
    return "".join(record)


def inputs(corpus: str, split: str, target: Path) -> None:
    """Send only the visible part of each prompt to the forecast program."""
    index = Index(ROOT / corpus / "index")
    with target.open("w", encoding="utf-8") as out:
        for i, p in enumerate(prompts(corpus, split)):
            print(i, encode(index, p.visible), file=out)


def forecast(corpus: str, split: str) -> None:
    """Write and seal one complete panel before scoring."""
    base = WORK / split
    exe = base / f"{corpus}.exe"
    build(exe)
    source = base / f"{corpus}.prompts"
    inputs(corpus, split, source)
    with (
        source.open("rb") as questions,
        (base / f"{corpus}.replies").open("wb") as replies,
    ):
        subprocess.run(
            writer(exe, corpus, LIMIT), stdin=questions, stdout=replies, check=True
        )
    record = seal(split, corpus)
    path = HOME / f"{split}-{corpus}.sha256"
    if path.exists() and path.read_text(encoding="utf-8") != record:
        raise ValueError(f"Forecast or evidence changed for {split} {corpus}")
    path.write_text(record, encoding="utf-8")


@dataclass
class Response:
    """One generated path with signed distances represented by their magnitudes."""

    number: int
    rule: str
    seen: bool
    copied: bool
    tokens: list[int]
    masks: list[tuple[int, ...]]
    carried: list[bool]


def decode(line: str) -> Response:
    """Parse one complete trace, including every chosen Collection."""
    n, rule, seen, copied, *steps = line.split()
    r = Response(int(n), rule, bool(int(seen)), bool(int(copied)), [], [], [])
    for step in steps:
        word, details = step.split(":")
        carried, *offsets = map(int, details.split(","))
        r.tokens.append(int(word))
        r.carried.append(bool(carried))
        r.masks.append(tuple(offsets))
    return r


def live(corpus: str, text: str, limit: int) -> None:
    """Show all continuations and the observations chosen by All."""
    index = Index(ROOT / corpus / "index")
    if not text.strip() or limit < 1:
        raise ValueError("Supply a nonempty prompt and a positive limit")
    exe = WORK / f"live-{corpus}"
    build(exe)
    query = f"0 {encode(index, tuple(text.split()))}\n"
    result = subprocess.run(
        writer(exe, corpus, limit),
        input=query,
        capture_output=True,
        text=True,
        check=True,
    )
    for line in result.stdout.splitlines():
        r = decode(line)
        continuation = " ".join(index.words[i] or "(End)" for i in r.tokens)
        print(f"{r.rule:8} {continuation}")
        if r.rule == "all":
            for w, mask, carried in zip(r.tokens, r.masks, r.carried, strict=True):
                offsets = " ".join(str(-i) for i in mask) or "global"
                print(
                    "  ",
                    index.words[w] or "(End)",
                    offsets,
                    "carried" if carried else "",
                )


def main() -> None:
    """Build a panel or run interactively from disk."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=LENGTH)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--split", choices=("dev", "test"))
    mode.add_argument("--prompt")
    parser.add_argument("--limit", type=int, default=LIMIT, help="Prompt mode only")
    args = parser.parse_args()
    if args.split:
        forecast(args.corpus, args.split)
    else:
        live(args.corpus, args.prompt, args.limit)


if __name__ == "__main__":
    main()

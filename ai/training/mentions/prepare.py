"""Pick a link-blind sample and number all its positions in the common vocabulary."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import tempfile
from array import array
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.boundaries.run import Boundary, Positions, sample
from ai.training.completion.index import ROOT, Index
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles

if TYPE_CHECKING:
    from collections.abc import Iterator

HERE = Path(__file__).parent
OUT = ROOT / "mentions"
PROSE = ROOT / "links"
WIDTH = 8
DIV = 16


def compile_tool(name: str, root: Path = OUT) -> Path:
    """Build with a C++20 compiler. Keep binaries outside the repository."""
    root.mkdir(parents=True, exist_ok=True)
    output = root / name
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        binary = Path(tmp) / name
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-O3",
                HERE / (name + ".cpp"),
                "-o",
                binary,
            ],
            check=True,
        )
        binary.replace(output)
    return output


def write_array(path: Path, values: array[int]) -> None:
    """Use the casefolded index's native unsigned 32-bit format."""
    if values.itemsize != 4:
        raise ValueError("A four-byte unsigned integer is required")
    with path.open("wb") as f:
        values.tofile(f)


def markers() -> Boundary:
    """Repeat the four-marker procedure on the 2023 introductions."""
    table = Positions.observe(sample(Index(ROOT / "encyclopedia" / "index")))
    table.show()
    return Boundary.from_table(table)


def shapes(root: Path) -> None:
    """Keep case controls tied to the Python version used for the prompts."""
    with (root / "words").open(encoding="utf-8") as f:
        (root / "letters").write_bytes(bytes(w.rstrip("\n").isalpha() for w in f))
    (root / "upper").write_text(
        "".join(chr(i) + "\n" for i in range(sys.maxunicode + 1) if chr(i).isupper()),
        encoding="utf-8",
    )


def common() -> None:
    """Map the four training vocabularies to a shared numbering."""
    OUT.mkdir(parents=True, exist_ok=True)
    raw = shards()
    subprocess.run(
        [compile_tool("unify"), OUT, *(s.directory for s in raw)], check=True
    )
    write_array(OUT / "ends", array("I", Articles("train").rows[1:]))
    shapes(OUT)
    b = markers()
    print(b.opener, sorted(b.markers))
    forms = needed({b.opener, *b.markers})
    write_array(
        OUT / "markers",
        array("I", [forms[b.opener], *(forms[w] for w in sorted(b.markers))]),
    )


def needed(forms: set[str]) -> dict[str, int]:
    """Preserve distinct IDs for spellings absent from every training paragraph."""
    with (OUT / "words").open(encoding="utf-8") as f:
        last = 0
        ids = {}
        for i, line in enumerate(f):
            w = line.rstrip("\n")
            if w in forms:
                ids[w] = i
            last = i
    ids.update({w: i for i, w in enumerate(sorted(forms - ids.keys()), last + 1)})
    return ids


def selected(row: int) -> bool:
    """Take one in sixteen paragraphs without reference to text, labels or length."""
    return hashlib.sha256(f"mentions/{row}".encode()).digest()[0] % DIV == 0


def chosen(split: str) -> Iterator[tuple[int, str]]:
    """Keep all occurrences and all original case within a selected paragraph."""
    with (PROSE / f"{split}.txt").open(encoding="utf-8") as f:
        for i, row in enumerate(f):
            if selected(i):
                yield i, row


def prepare(split: str) -> None:
    """Write requests. No links, titles or page identifiers enter this step."""
    out = OUT / split
    out.mkdir(parents=True, exist_ok=True)
    words: set[str] = set()
    n = 0
    with (out / "rows").open("w", encoding="utf-8") as f:
        for i, row in chosen(split):
            n += 1
            f.write(f"{i}\t{row}")
            words.update(row.casefold().split())
    ids = needed(words)
    total, alpha = number(out, ids)
    print(
        split,
        n,
        "sampled rows",
        total - n,
        "tokens",
        alpha,
        "alphabetic",
        len(ids),
        "types",
    )


def number(out: Path, ids: dict[str, int]) -> tuple[int, int]:
    """Encode positions and prompt-only shape controls."""
    forms = array("I")
    flags = bytearray()
    with (out / "rows").open(encoding="utf-8") as f:
        for line in f:
            row = line.split("\t", 1)[1].split()
            forms.extend(ids[w.casefold()] for w in row)
            forms.append(0)
            flags.extend(
                int(w[0].isupper())
                + 2 * int(w.isalpha())
                + 4 * int(w.islower() and w.isalpha() and len(w) <= 3)
                for w in row
            )
            flags.append(0)
    write_array(out / "text", forms)
    (out / "case").write_bytes(flags)
    return len(forms), sum(1 for x in flags if x & 2)


def run(mode: str, split: str) -> None:
    """Pass only text and page boundaries to the position counter."""
    exe = compile_tool(mode)
    if mode in {"edge", "cast"}:
        subprocess.run([exe, OUT / split], check=True)
    else:
        subprocess.run(
            [exe, OUT, OUT / split, *(s.directory for s in shards())], check=True
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "mode",
        choices=[
            "common",
            "prepare",
            "scan",
            "origins",
            "edge",
            "sample",
            "cast",
            "recenter",
        ],
    )
    parser.add_argument("split", nargs="?", choices=["dev", "test"])
    args = parser.parse_args()
    if args.mode == "common":
        common()
    elif not args.split:
        parser.error("Specify a split")
    elif args.mode == "prepare":
        prepare(args.split)
    else:
        run(args.mode, args.split)

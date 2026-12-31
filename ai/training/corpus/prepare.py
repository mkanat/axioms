"""Fetch two fixed NLTK archives and prepare shared, document-disjoint experiments."""

from __future__ import annotations

import hashlib
import re
import subprocess
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

ROOT = Path("tmp/symbols")
BASE = "https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora"
DIGESTS = {
    "brown": "9b275f9b3b95d7bd66ccfb7cd259f445a13bbe5d1f4107aba09fd3e8364bafa6",
    "gutenberg": "2d3c3ab548c653944310f37f536443ec85d0a0ad855fcae217a0c9efdce2d611",
}
BOOKS = {
    "train": [
        "austen-emma",
        "austen-sense",
        "burgess-busterbrown",
        "chesterton-ball",
        "chesterton-brown",
        "edgeworth-parents",
        "melville-moby_dick",
    ],
    "dev": ["bryant-stories", "chesterton-thursday"],
    "test": ["austen-persuasion", "carroll-alice"],
}


def fetch(base: str, name: str, checksum: str) -> Path:
    """Reject archive changes before using any data."""
    path = ROOT / "raw" / name
    path.parent.mkdir(exist_ok=True, parents=True)
    if not path.exists():
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "3",
                "--remove-on-error",
                f"{base}/{path.name}",
                "-o",
                path,
            ],
            check=True,
        )
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != checksum:
            raise ValueError(f"Unexpected archive contents in {path}")
    return path


def number(label: str) -> int:
    """Use stable choices across Python versions and hash seeds."""
    return int.from_bytes(hashlib.sha256(label.encode()).digest(), "big")


def brown_split(archive: ZipFile) -> dict[str, list[str]]:
    """Hold out roughly one tenth each for development and testing per genre."""
    genres: dict[str, list[str]] = defaultdict(list)
    for row in archive.read("brown/cats.txt").decode().splitlines():
        doc, genre = row.split()
        genres[genre].append(doc)
    result: dict[str, list[str]] = {"train": [], "dev": [], "test": []}
    for docs in genres.values():
        docs.sort(key=number)
        k = (len(docs) + 5) // 10
        result["train"].extend(docs[2 * k :])
        result["dev"].extend(docs[:k])
        result["test"].extend(docs[k : 2 * k])
    return result


def brown(archive: ZipFile, doc: str) -> list[list[str]]:
    """Keep the supplied tokens and boundaries. Discard all tags."""
    return [
        [item.rsplit("/", 1)[0] for item in line.split()]
        for line in archive.read(f"brown/{doc}").decode("ascii").splitlines()
        if line.strip()
    ]


def book(archive: ZipFile, doc: str) -> list[list[str]]:
    """Segment prose deterministically, including imperfect dialogue splits."""
    body = archive.read(f"gutenberg/{doc}.txt").decode("latin-1").split("\n", 1)[1]
    if doc == "chesterton-ball":
        body = body.partition("pattern of a cross.")[0] + "pattern of a cross."
    sentences: list[list[str]] = []
    for paragraph in re.split(r"\n\s*\n", body):
        for line in re.split(r"""(?<=[.!?])\s+|(?<=[.!?]["'])\s+""", paragraph):
            tokens = re.findall(r"[^\W_]+(?:['-][^\W_]+)*|--|[^\w\s]", line)
            if tokens:
                sentences.append(tokens)
    return sentences


def mask(tokens: list[str], doc: str, ordinal: int) -> int | None:
    """Choose one internal alphabetic Mass independently of training evidence."""
    if 6 <= len(tokens) <= 40:
        options = [i for i in range(1, len(tokens) - 1) if tokens[i].isalpha()]
        if options:
            return options[number(f"{doc}/{ordinal}") % len(options)]
    return None


def write(path: Path, rows: list[str]) -> None:
    """Write one UTF-8 record per line."""
    path.write_text("".join(f"{row}\n" for row in rows), encoding="utf-8")


def prepare(corpus: str, archive: ZipFile) -> None:
    """Remove cross-split duplicates from later splits only."""
    directory = ROOT / corpus
    directory.mkdir(parents=True, exist_ok=True)
    parts = brown_split(archive) if corpus == "brown" else BOOKS
    previous: set[str] = set()
    for part, docs in parts.items():
        sentences: list[str] = []
        ids: list[str] = []
        cases: list[str] = []
        dropped = total = 0
        for doc in docs:
            rows = brown(archive, doc) if corpus == "brown" else book(archive, doc)
            for ordinal, tokens in enumerate(rows):
                sentence = " ".join(tokens)
                if sentence.casefold() in previous:
                    dropped += 1
                    continue
                index = mask(tokens, doc, ordinal)
                if part != "train" and index is not None:
                    cases.append(f"{doc}\t{len(sentences)}\t{index}\t{sentence}")
                sentences.append(sentence)
                ids.append(doc)
                total += len(tokens)
        previous.update(row.casefold() for row in sentences)
        write(directory / f"{part}.txt", sentences)
        write(directory / f"{part}.ids", ids)
        if part != "train":
            write(directory / f"{part}.tsv", cases)
        print(corpus, part, len(docs), len(sentences), total, dropped, len(cases))


if __name__ == "__main__":
    print("corpus split documents rows tokens removed masks")
    with ZipFile(fetch(BASE, "brown.zip", DIGESTS["brown"])) as source:
        prepare("brown", source)
    with ZipFile(fetch(BASE, "gutenberg.zip", DIGESTS["gutenberg"])) as source:
        prepare("books", source)

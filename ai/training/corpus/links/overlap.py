"""Screen evaluation paragraphs against both English Wikipedia training snapshots."""

from __future__ import annotations

import hashlib
from pathlib import Path

from ai.training.corpus import encyclopedia
from ai.training.corpus.articles import prepare as articles
from ai.training.corpus.links.fetch import DEST
from ai.training.corpus.links.plan import SPLITS, verify_ids


def screen(destination: Path, previous: Path, older_digest: str) -> None:
    """Keep first exact witnesses after case folding, including test versus dev."""
    queries: dict[str, list[int]] = {}
    for part in ("dev", "test"):
        with (destination / f"{part}.txt").open(encoding="utf-8") as text:
            for i, line in enumerate(text):
                item = queries.setdefault(line.casefold(), [-1, -1, -1])
                if part == "dev" and item[2] < 0:
                    item[2] = i
    with (destination / "train.txt").open(encoding="utf-8") as training:
        for i, line in enumerate(training):
            item = queries.get(line.casefold())
            if item and item[0] < 0:
                item[0] = i
    digest = hashlib.sha256()
    with previous.open("rb") as old:
        for i, raw in enumerate(old):
            digest.update(raw)
            item = queries.get(raw.decode().casefold())
            if item and item[1] < 0:
                item[1] = i
    if digest.hexdigest() != older_digest:
        raise ValueError("Unrecognized November 2023 article training text")
    for part in ("dev", "test"):
        fresh = earlier = development = any_hit = 0
        with (
            (destination / f"{part}.txt").open(encoding="utf-8") as text,
            (destination / f"{part}.repeats.tsv").open("w", encoding="utf-8") as out,
        ):
            for row, line in enumerate(text):
                here, old_row, dev = queries[line.casefold()]
                if part == "dev":
                    dev = -1
                if max(here, old_row, dev) < 0:
                    continue
                out.write(f"{row}\t{here}\t{old_row}\t{dev}\n")
                fresh += here >= 0
                earlier += old_row >= 0
                development += dev >= 0
                any_hit += 1
        print(
            part, "current", fresh, "2023", earlier, "dev", development, "any", any_hit
        )


def compare() -> None:
    """Verify that every older page ID follows the identical split function."""
    verify_ids(encyclopedia.DEST)
    for split in SPLITS:
        with (encyclopedia.DEST / f"{split}.ids").open(encoding="utf-8") as pages:
            if any(encyclopedia.split(page.strip()) != split for page in pages):
                raise ValueError("2023 page assigned to a different 2026 split")
    manifest = Path(articles.__file__).with_name("prepared.sha256")
    previous = articles.DEST / "train.txt"
    hashes = {
        Path(name): digest
        for digest, name in (
            line.split() for line in manifest.read_text(encoding="utf-8").splitlines()
        )
    }
    screen(DEST, previous, hashes[previous])


if __name__ == "__main__":
    compare()

"""Compare tokenized training rows at the same Wikipedia page ID."""

from __future__ import annotations

import argparse
import hashlib
from array import array
from heapq import nsmallest
from pathlib import Path

from ai.training.facts.encyclopedia import SOURCE, WORK

LATER = Path("tmp/symbols/structured/train.txt")


def compare(earlier: Path, later: Path) -> tuple[int, int, int]:
    """Count shared IDs, byte-identical rows and strict token-prefix extensions."""
    shared = identical = extended = 0
    with (
        earlier.with_suffix(".ids").open("rb") as ids,
        earlier.open("rb") as rows,
        later.with_suffix(".ids").open("rb") as new_ids,
        later.open("rb") as new_rows,
    ):
        # Use one-based file positions. Zero marks a missing or counted ID.
        offsets = array("Q", [0]) * (1 + max(map(int, ids)))
        ids.seek(0)
        position = 1
        for page, line in zip(map(int, ids), rows, strict=True):
            if offsets[page]:
                raise ValueError(f"Repeated earlier page ID {page}")
            offsets[page] = position
            position += len(line)
        for page, line in zip(map(int, new_ids), new_rows, strict=True):
            if page >= len(offsets) or not offsets[page]:
                continue
            rows.seek(offsets[page] - 1)
            offsets[page] = 0
            before = rows.readline().removesuffix(b"\n")
            after = line.removesuffix(b"\n")
            shared += 1
            identical += before == after
            extended += after.startswith(before + b" ")
    return shared, identical, extended


def sample_key(page: int) -> bytes:
    """Select pages reproducibly, independently of article contents."""
    return hashlib.sha256(f"facts/{page}".encode("ascii")).digest()


def sample(earlier: Path, later: Path, folder: Path) -> None:
    """Match the number of pages absent from earlier training by sampling shared IDs."""
    with (
        earlier.with_suffix(".ids").open("rb") as ids,
        later.with_suffix(".ids").open("rb") as new_ids,
    ):
        flags = bytearray(1 + max(map(int, ids)))
        ids.seek(0)
        for page in map(int, ids):
            flags[page] = 1
        count = sum(page >= len(flags) or not flags[page] for page in map(int, new_ids))
        new_ids.seek(0)
        ranked = (
            (sample_key(page), page)
            for page in map(int, new_ids)
            if page < len(flags) and flags[page]
        )
        chosen = nsmallest(count, ranked)
    if len(chosen) != count:
        raise ValueError("Not enough shared pages")
    # 0 means absent, 1 present, and 2 present and selected.
    for _, page in chosen:
        flags[page] = 2
    del chosen
    print(count, "pages in each sample")
    folder.mkdir(parents=True, exist_ok=True)
    for ext in (".ids", ".titles", ".txt"):
        with (
            later.with_suffix(".ids").open("rb") as ids,
            later.with_suffix(ext).open("rb") as records,
            (folder / ("absent" + ext)).open("wb") as absent,
            (folder / ("shared" + ext)).open("wb") as shared,
        ):
            for page, row in zip(map(int, ids), records, strict=True):
                if page >= len(flags) or not flags[page]:
                    absent.write(row)
                elif flags[page] == 2:
                    shared.write(row)
    for name in ("absent.txt", "shared.txt"):
        with (folder / name).open("rb") as rows:
            print(name, sum(line.count(b" ") + 1 for line in rows), "tokens")


def main() -> None:
    """Compare matching IDs or save two equal-page-count samples for replay."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--samples", action="store_true", help="Save the later subsets."
    )
    if parser.parse_args().samples:
        sample(SOURCE, LATER, WORK)
    else:
        print("shared, identical, strictly extended", *compare(SOURCE, LATER))


if __name__ == "__main__":
    main()

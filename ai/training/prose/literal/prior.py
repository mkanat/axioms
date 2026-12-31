"""Apply the one- and three-page conditions to the earlier opening study."""

from __future__ import annotations

import argparse
import csv
import tempfile
from array import array
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.literal.audit import RECORD, Reply, binary
from ai.training.prose.literal.write import compile_writer, generate
from ai.training.prose.prepare import encoded, vocabulary
from ai.training.recurrence.ledger import SIMPLE, SOURCE

if TYPE_CHECKING:
    from collections.abc import Sequence


def words(text: Sequence[int], origin: int) -> str:
    """Recover an answer through six positions or an earlier End."""
    if not origin:
        return ""
    reply = []
    for d in range(1, 7):
        reply.append(str(text[origin + d]))
        if not text[origin + d]:
            break
    return " ".join(reply)


def complete(
    split: str, training: Sequence[int], starts: Sequence[int], current: bytes
) -> None:
    """Match every width, site and page count and both six-position replies."""
    n = 0
    with (SIMPLE / f"{split}.all.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            idx = starts[int(row["row"])] + int(row["cut"]) - int(row["row"]) - 3
            if n != idx:
                raise ValueError("Unexpected order")
            r = Reply._make(RECORD.unpack_from(current, idx * RECORD.size))
            counts = tuple(int(row[k]) for k in ("width", "sites", "pages"))
            if (
                r[:3] != counts
                or words(training, r.whole) != row["whole"]
                or words(training, r.column) != row["column"]
            ):
                raise ValueError(("Different choice", n, r, row))
            n += 1
    if n * RECORD.size != len(current):
        raise ValueError("Missing choices")
    print(n, "complete choices matched")


def evidence(split: str, starts: Sequence[int], current: bytes) -> None:
    """Also compare raw support, tie indicators and origin addresses."""
    n = 0
    with (SIMPLE / f"{split}.evidence").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            idx = starts[int(row["row"])] + int(row["cut"]) - int(row["row"]) - 3
            r = Reply._make(RECORD.unpack_from(current, idx * RECORD.size))
            ties = [int(x) > 1 for x in row["column_ties"].split()]
            flags = int(int(row["whole_ties"]) > 1) + 2 * any(ties) + 4 * ties[0]
            if r[3:] != (
                int(row["whole_origin"]),
                int(row["whole_votes"]),
                int(row["column_origins"].split()[-1]),
                int(row["column_votes"].split()[0]),
                flags,
            ):
                raise ValueError(("Different witness", n, r, row))
            n += 1
    print(n, "full supporting records matched")


EARLIER = ROOT / "prose" / "literal" / "earlier"


def individual(path: Path, output: Path) -> None:
    """Use the single opening paragraph on each page."""
    rows = (path / "starts").stat().st_size // 4 - 1
    output.mkdir(parents=True, exist_ok=True)
    with (output / "pages").open("wb") as stream:
        array("I", range(rows)).tofile(stream)


def prepare(split: str) -> None:
    """Use the original numeric layout, assigning IDs to new spellings at first sight."""
    train = SOURCE / "index"
    index = EARLIER / "links" / "index"
    index.mkdir(exist_ok=True, parents=True)
    for name in ("text", "counts", "words", "starts", "positions"):
        dest = index / name
        if not dest.exists():
            dest.hardlink_to(train / name)
        elif not dest.samefile(train / name):
            raise ValueError("Stale index in earlier working directory")
    individual(index, EARLIER / "prose" / "train")
    out = EARLIER / "prose" / split
    out.mkdir(parents=True, exist_ok=True)
    ids = vocabulary(index)
    n = len(ids)
    with (SOURCE / f"{split}.txt").open(encoding="utf-8") as source:
        print(split, encoded(source, ids, out), "openings")
    with (out / "new").open("w", encoding="utf-8") as stream:
        for s, i in ids.items():
            if i >= n:
                print(s, file=stream)
    individual(out, out)


def run(split: str, *, check: bool) -> None:
    """Make the ledgers if needed, then cross-check all shared evidence."""
    if not check:
        prepare(split)
        with tempfile.TemporaryDirectory(dir=EARLIER) as folder:
            generate(compile_writer(Path(folder)), EARLIER, split, 4)
    starts = binary(EARLIER / "prose" / split / "starts")
    current = (EARLIER / "prose" / "literal" / f"{split}.three").read_bytes()
    complete(
        split, memoryview(mapped(SOURCE / "index" / "text")).cast("I"), starts, current
    )
    evidence(split, starts, current)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    run(args.split, check=args.check)

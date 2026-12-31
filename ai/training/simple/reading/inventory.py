"""Compare every selected training origin and signed count with an independent rebuild."""

from __future__ import annotations

import csv
import hashlib
from typing import TYPE_CHECKING

from ai.training.simple.reading.decisions import OUT
from ai.training.simple.reading.roles import direct, train

if TYPE_CHECKING:
    from ai.training.simple.reading.roles import Inventory


def digest(data: Inventory) -> str:
    """Serialize lexicographically by offset, spelling, offset and spelling."""
    hasher = hashlib.sha256()
    for a, b in sorted(data.signed):
        hasher.update(
            f"{a[0]}\t{a[1]}\t{b[0]}\t{b[1]}\t{data.signed[(a, b)]}\n".encode()
        )
    return hasher.hexdigest()


def export() -> None:
    """Write only numerical site indices and checksums of complete observations."""
    known, masked = train()
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "origins.tsv").open("w", encoding="ascii", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("row", "half", "p", "q", "i", "j", "answer"))
        writer.writerows(
            sorted(
                (q.who.row, label, *q.origins, q.crossed)
                for label, group in (("A", known), ("B", masked))
                for q in group
            )
        )
    for label in ("actual", "crossed", "ordinal"):
        result = digest(direct(known, label))
        (OUT / f"{label}.digest").write_text(result + "\n", encoding="ascii")
        print(label, result)


if __name__ == "__main__":
    export()

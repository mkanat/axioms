"""Number Masses by digest, keeping punctuation and all supplied offsets."""

from __future__ import annotations

from collections import Counter
from hashlib import sha256
from pathlib import Path

BASE = Path("tmp/symbols/brown")
WORK = Path("tmp/mobility-transfer")
HERE = Path(__file__).parent


def digest(s: str) -> str:
    """Choose a reproducible order before examining sentences."""
    return sha256(s.encode()).hexdigest()


def main() -> None:
    """Only training text enters the positional inventory."""
    WORK.mkdir(parents=True, exist_ok=True)
    rows = [s.casefold().split() for s in (BASE / "train.txt").read_text().splitlines()]
    counts = Counter(w for row in rows for w in row)
    ids = {
        w: (i if w.isalpha() else -i)
        for i, w in enumerate(sorted(counts, key=digest), 1)
    }
    (WORK / "train.ids").write_text(
        "".join(" ".join(str(ids[w]) for w in row) + "\n" for row in rows)
    )
    (WORK / "masses.tsv").write_text(
        "".join(f"{abs(i)}\t{w}\t{counts[w]}\n" for w, i in ids.items())
    )


if __name__ == "__main__":
    main()

"""Select fresh book paragraphs for the fixed reciprocal map."""

from __future__ import annotations

import csv
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from typing import NamedTuple

from ai.training.mobility.pg19 import PG, TRAIN
from ai.training.mobility.transfer.single.encode import digest

HERE = Path(__file__).parent
WORK = Path("tmp/mobility-compose/books")
PAIRS = HERE.parents[1] / "scale" / "mutual.tsv"


class Row(NamedTuple):
    """One possible triple in a book."""

    doc: str
    line: int
    i: int
    j: int
    k: int
    apart: int

    def rank(self) -> tuple[int, int, str]:
        """Prefer close edits and break ties without using any outcomes."""
        return (
            min(self.j - self.i, self.k - self.j),
            self.k - self.i,
            digest(f"{self.doc}/{self.line}/{self.i}/{self.j}/{self.k}"),
        )


def titles() -> list[str]:
    """Follow the shared post-prefix order on a fresh two-thousand-title slice."""
    n = 0
    after = []
    with (PG / "books.tsv").open(encoding="utf-8") as source:
        for r in csv.DictReader(source, delimiter="\t"):
            if r["split"] == "train":
                if n >= 200_000_000:
                    after.append(r["id"])
                n += int(r["tokens"])
    ordered = sorted(after, key=lambda x: digest("next-book/" + x))
    return ordered[5000:7000]


def mapping() -> dict[str, str]:
    """Read the frozen pairs in both directions."""
    fixed = {}
    with PAIRS.open(encoding="utf-8") as source:
        for r in csv.DictReader(source, delimiter="\t"):
            a, b = r["A"], r["B"]
            if (
                a in fixed
                or b in fixed
                or int(r["shared"]) < 100
                or 10 * int(r["shared"]) < int(r["union"])
            ):
                raise ValueError("Unexpected pair")
            fixed[a] = b
            fixed[b] = a
    if len(fixed) != 1212:
        raise ValueError("Wrong number of substitutions")
    return fixed


def eligible(tokens: list[str]) -> bool:
    """Use only short complete paragraphs."""
    return (
        6 <= len(tokens) <= 45
        and tokens[0][0].isupper()
        and tokens[-1] in {".", "!", "?"}
    )


def fingerprint(tokens: list[str]) -> bytes:
    """Identify duplicate token rows with exact case."""
    return sha256(" ".join(tokens).encode()).digest()


def evidence(ids: dict[str, int]) -> tuple[list[list[int]], set[bytes]]:
    """Record witnessed signed distances as bits, with bit zero for any distance."""
    n = 0
    seen = set()
    pairs = [[0] * len(ids) for _ in ids]
    with TRAIN.open(encoding="utf-8") as source:
        while n < 100_000_000:
            tokens = next(source).split()
            n += len(tokens)
            if eligible(tokens):
                seen.add(fingerprint(tokens))
            pos = [(i, ids[w]) for i, w in enumerate(tokens) if w in ids]
            for left, (i, a) in enumerate(pos):
                for j, b in pos[left + 1 :]:
                    # Bit zero marks cooccurrence even beyond the test window.
                    pairs[a][b] |= 1 | (1 << min(j - i, 45))
    print("Training tokens", n, "eligible training texts", len(seen), flush=True)
    return pairs, seen


def best_triple(
    doc: str, number: int, changes: dict[int, int], pairs: list[list[int]]
) -> Row | None:
    """Find the best unseen triple, with a separate bit for each wholly novel pair."""
    best = None
    for i, j, k in combinations(changes, 3):
        a, b, c = changes[i], changes[j], changes[k]
        if len({a, b, c}) < 3:
            continue
        if (
            pairs[a][b] & (1 << (j - i))
            or pairs[a][c] & (1 << (k - i))
            or pairs[b][c] & (1 << (k - j))
        ):
            continue
        apart = sum(
            1 << n
            for n, (x, y) in enumerate(((a, b), (a, c), (b, c)))
            if not pairs[x][y] and not pairs[y][x]
        )
        row = Row(doc, number, i, j, k, apart)
        if best is None or row.rank() < best.rank():
            best = row
    return best


def candidates(
    substitute: dict[str, int], pairs: list[list[int]], seen: set[bytes]
) -> tuple[dict[str, list[tuple[bytes, Row]]], Counter[bytes]]:
    """Count duplicate originals before choosing any books."""
    docs = titles()
    data: dict[str, list[tuple[bytes, Row]]] = {}
    counts: Counter[bytes] = Counter()
    stats: Counter[str] = Counter()
    for doc in docs:
        data[doc] = []
        with (PG / "parts" / doc).open(encoding="utf-8") as source:
            for number, line in enumerate(source):
                tokens = line.split()
                stats["paragraphs"] += 1
                if not eligible(tokens):
                    continue
                stats["complete"] += 1
                key = fingerprint(tokens)
                counts[key] += 1
                if key in seen:
                    stats["training_overlap"] += 1
                    continue
                changes = {
                    i: substitute[w] for i, w in enumerate(tokens) if w in substitute
                }
                if len(changes) < 3:
                    continue
                stats["three"] += 1
                best = best_triple(doc, number, changes, pairs)
                if best:
                    data[doc].append((key, best))
    print(stats, flush=True)
    return data, counts


def main() -> None:
    """Enumerate the eligible inventory before taking one triple per title."""
    fixed = mapping()
    ids = {w: i for i, w in enumerate(fixed)}
    pairs, seen = evidence(ids)
    substitute = {w: ids[v] for w, v in fixed.items()}
    data, counts = candidates(substitute, pairs, seen)
    inventory = []
    hist = Counter()
    for items in data.values():
        unique = [r for key, r in items if counts[key] == 1]
        hist.update(r.rank()[0] for r in unique)
        if unique:
            inventory.append(min(unique, key=Row.rank))
    print(
        "unique",
        sum(c == 1 and key not in seen for key, c in counts.items()),
        "qualifying paragraphs",
        hist,
        "books",
        len(inventory),
        Counter(r.rank()[0] for r in inventory),
        flush=True,
    )
    d = sorted(r.rank()[0] for r in inventory)[min(600, len(inventory)) - 1]
    panel = [r for r in inventory if r.rank()[0] <= d][:600]
    print(
        "Gap",
        d,
        "panel",
        len(panel),
        "apart",
        Counter(r.apart.bit_count() for r in panel),
        flush=True,
    )
    with (HERE / "rows.tsv").open("w", encoding="utf-8") as out:
        for r in panel:
            print(*r, sep="\t", file=out)


if __name__ == "__main__":
    main()

"""Convert Peterson et al. (2018) image similarity ratings into exact and four-bit ranks."""

from __future__ import annotations

import csv
import hashlib
import struct
import urllib.request
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

OUT = Path("tmp/fc-panel")
CACHE = OUT / "observed"
REVISION = "ac3ad35f1f3a4f25dd9e1a4393b2c3a3914eb128"
BASE = f"https://raw.githubusercontent.com/jcpeterson/peterson2018-image-similarity/{REVISION}/ratings_data/"
FILES = {
    "animals": "46ab5df093aea116cd5250235f1f40b6efbc662cba87039e5c37c3835c72a68a",
    "automobiles": "35920e7fc584e0c244e365eabbb0e2dc5d27be2f5282c006a18405eb6bfd3a01",
    "fruits": "7b381e7ff09285c38dd3b15b36cedad46c290df9f68108a541cdc3ed2bc600dc",
    "furniture": "2e764f7955c419d7029e1e43b24eb928f7f0e907d05805264f19b98516834ca5",
    "various": "f18a9a49c88383c6d30c413f2b0237eed1ed08e820735fce33cbf2095c7c3c31",
    "vegetables": "44d4b61302727483666586cebbaf57c00c58ff44e2498174e83e2ddb58be8f3a",
}


def fetch(domain: str) -> Path:
    """Download each ratings file once and verify it on every run."""
    path = CACHE / f"{domain}.csv"
    if path.exists():
        data = path.read_bytes()
    else:
        with urllib.request.urlopen(BASE + path.name, timeout=60) as response:  # ruff: ignore[suspicious-url-open-usage]
            data = response.read()
    if hashlib.sha256(data).hexdigest() != FILES[domain]:
        raise ValueError(f"unexpected data for {domain}")
    if not path.exists():
        path.write_bytes(data)
    return path


def ties(values: list[int]) -> int:
    """Count unordered pairs of alternatives with equal values per subject."""
    rows: list[list[int]] = [[] for _ in range(120)]
    for (a, b), value in zip(combinations(range(120), 2), values, strict=True):
        rows[a].append(value)
        rows[b].append(value)
    return sum(a == b for row in rows for a, b in combinations(row, 2))


def convert(domain: str) -> None:
    """Check pair coverage, write both integer lists and report loss of strict comparisons."""
    ratings: dict[tuple[str, str], list[int]] = defaultdict(list)
    with fetch(domain).open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            a, b = sorted((row["image_1"], row["image_2"]))
            rating = int(row["rating"])
            if a == b or not 0 <= rating <= 10:
                raise ValueError("invalid rating")
            ratings[(a, b)].append(rating)
    images = sorted({x for pair in ratings for x in pair})
    if (
        len(images) != 120
        or len(ratings) != 7140
        or any(not 8 <= len(v) <= 10 for v in ratings.values())
    ):
        raise ValueError("unexpected pair coverage")
    ordered = [ratings[p] for p in combinations(images, 2)]
    means = [Fraction(sum(v), len(v)) for v in ordered]
    distinct = sorted(set(means), reverse=True)
    rank = {s: i for i, s in enumerate(distinct)}
    exact = [rank[v] for v in means]
    (CACHE / f"{domain}.txt").write_text(
        "\n".join(map(str, exact)) + "\n", encoding="utf-8"
    )
    codes = [round((10 - v) * Fraction(3, 2)) for v in means]
    packed = bytes(lo | hi << 4 for lo, hi in zip(codes[::2], codes[1::2], strict=True))
    data = struct.pack("<4sIBB", b"SR01", len(images), 16, 4) + packed
    (OUT / f"{domain}.bin").write_bytes(data)
    decoded = [(data[10 + i // 2] >> (i % 2 * 4)) & 15 for i in range(len(codes))]
    if decoded != codes:
        raise ValueError("round trip failed")
    precise_ties = ties(exact)
    print(
        domain,
        sum(map(len, ordered)),
        len(distinct),
        precise_ties,
        ties(codes) - precise_ties,
        hashlib.sha256(data).hexdigest(),
        sep=",",
    )


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True, parents=True)
    print("domain,ratings,distinct_means,original_ties,added_ties,sha256")
    for name in FILES:
        convert(name)

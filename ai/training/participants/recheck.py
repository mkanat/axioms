"""Re-run the order search with less or differently concentrated evidence."""

from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.participants.discover import join, orders, read_orders
from ai.training.participants.extract import OUT, ROOT
from ai.training.participants.positions import observations

if TYPE_CHECKING:
    from ai.training.participants.discover import Markers, Matches, Order, Pair
    from ai.training.participants.positions import Triple


def show(label: str, ranking: list[Order], original: str) -> None:
    """Compare exchange diversity and excess over the same-order control."""
    contrast = sorted(ranking, key=lambda x: x.contrast(), reverse=True)
    print(
        label,
        "winner",
        ranking[0].display(),
        ranking[0].score(),
        "excess",
        contrast[0].display(),
        contrast[0].contrast(),
    )
    for i, item in enumerate(ranking, 1):
        if item.display() == original:
            print(
                label, "original", i, item.score(), len(item.fixed), item.fixed.total()
            )
            break


def separate(ids: list[bytes]) -> list[Order]:
    """Remove join records whose two first witnesses occur in the same article."""
    matches: Matches = defaultdict(Counter)
    with (OUT / "wiki-joins.tsv").open("rb") as src:
        for line in src:
            a, b, sign, p, s, _, m, _ = line.rstrip(b"\n").split(b"\t")
            if ids[int(a)] != ids[int(b)]:
                matches[(sign == b"-", (p, s))][m] += 1
    return orders(matches)


def repeat(source: str, included: bytes) -> list[Order]:
    """Recompute both sets of witnesses from just the selected rows."""
    rows = OUT / "subset.tsv"
    with (OUT / f"{source}-train.tsv").open("rb") as src, rows.open("wb") as dst:
        for line in src:
            if included[int(line.partition(b"\t")[0])]:
                dst.write(line)
    return orders(join(rows, OUT / "subset-joins.tsv"))


def reassign(m: bytes, pairs: list[Pair], iteration: int) -> set[Pair]:
    """Keep left and right counts within each middle, then collapse duplicates."""
    n = len(pairs)
    if n < 2 or iteration == 0:
        return set(pairs)
    prefix = sha256(m + b"\t" + str(iteration).encode()).digest()[:8]
    shift = int.from_bytes(prefix, "big") % (n - 1) + 1
    return {(x, pairs[(i + shift) % n][1]) for i, (x, _) in enumerate(pairs)}


def lookup(short: dict[bytes, set[Pair]]) -> dict[Triple, set[Markers]]:
    """Index every longer arrangement that could match a reassigned pair."""
    left = {m: {x for x, _ in pairs} for m, pairs in short.items()}
    right = {m: {y for _, y in pairs} for m, pairs in short.items()}
    result: dict[Triple, set[Markers]] = defaultdict(set)
    for _, (y, inside, x) in observations(OUT / "wiki-train.tsv"):
        if b" " not in inside:
            continue
        words = inside.split()
        for j, m in enumerate(words):
            if m in left and x in left[m] and y in right[m]:
                result[(x, m, y)].add((b" ".join(words[:j]), b" ".join(words[j + 1 :])))
    return result


def scramble() -> None:
    """Repeat the complete ranking with the short participant pairings disrupted."""
    short: dict[bytes, set[Pair]] = defaultdict(set)
    for _, (x, m, y) in observations(OUT / "wiki-train.tsv"):
        if b" " not in m:
            short[m].add((x, y))
    options = lookup(short)
    counts: list[Matches] = [defaultdict(Counter) for _ in range(21)]
    for m, pairs in short.items():
        sequence = sorted(pairs, key=lambda pair: sha256(b"\t".join(pair)).digest())
        for i, table in enumerate(counts):
            for x, y in reassign(m, sequence, i):
                for key in options.get((x, m, y), ()):
                    table[(True, key)][m] += 1
    control = orders(counts[0])[0]
    expected = read_orders(OUT / "wiki-joins.tsv")[0]
    if control.score() != expected.score() or control.display() != expected.display():
        raise ValueError("Wrong unrotated counts")
    for i, table in enumerate(counts):
        top = orders(table)[0]
        studied = table[(True, (expected.before, expected.after))]
        print("Rotation", i, top.display(), top.score(), len(studied), studied.total())


def main() -> None:
    """Compare WikiText articles and remove the largest Tatoeba contributor."""
    label = read_orders(OUT / "wiki-joins.tsv")[0].display()
    ids = (ROOT / "wiki/train.ids").read_bytes().splitlines()
    show("first differ", separate(ids), label)
    folds = bytes(sha256(i).digest()[0] % 2 for i in ids)
    for k in (0, 1):
        show(f"half {k}", repeat("wiki", bytes(i == k for i in folds)), label)
    with (ROOT / "tatoeba/train.owners").open("rb") as owners:
        exclude = bytes(owner.strip() != b"CK" for owner in owners)
    show("without CK", repeat("tatoeba", exclude), label)
    scramble()


if __name__ == "__main__":
    main()

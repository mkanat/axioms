"""Compare changes in observed midpoint relationships on saved choices."""

from __future__ import annotations

from collections import Counter

from ai.training.allpairs.condition.run import DATA, read, training

from .audit import rows


def main() -> None:
    """Count each affected center once, including only complete triples."""
    words = {i: w for w, i in training("brown").items()}
    triples = {
        tuple(t[i : i + 3])
        for line in read(DATA / "brown/train.txt")
        for t in [line.casefold().split()]
        for i in range(len(t) - 2)
    }
    counts: Counter[tuple[int, int, int, bool]] = Counter()
    for r, line in zip(rows(), read(DATA / "brown/test.tsv"), strict=True):
        if not r["changed"]:
            continue
        _, _, pos, text = line.split("\t")
        p = int(pos)
        t = text.casefold().split()
        scores = []
        for method, field in (("near", "local"), ("one", "direct")):
            t[p] = words[r[method]]
            if (tuple(t[p - 1 : p + 2]) in triples) != (r[field] == 4):
                raise ValueError("Disagreement with the original occurrence index")
            scores.append(
                sum(
                    tuple(t[j : j + 3]) in triples
                    for j in range(max(p - 2, 0), min(len(t) - 2, p + 1))
                )
            )
        a, b = scores
        counts[
            ((b > a) - (a > b), r["a"], r["b"], (r["local"] == 4) == (r["direct"] == 4))
        ] += 1
    print("change total repairs losses repairs_center_tied losses_center_tied")
    for d in (-1, 0, 1):
        print(
            d,
            sum(n for k, n in counts.items() if k[0] == d),
            *(sum(counts[(d, x, 1 - x, z)] for z in (True, False)) for x in (0, 1)),
            *(counts[(d, x, 1 - x, True)] for x in (0, 1)),
        )


if __name__ == "__main__":
    main()

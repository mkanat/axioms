"""Form stratified draws before seeing any votes."""

from __future__ import annotations

from collections import defaultdict

from .generate import HERE, WORK, digest, gaps

LABELS = ("b35", "b175", "brown", "p1", "p5")
BANDS = (
    "empty",
    "zero",
    "few",
    "many",
    "d1",
    "d2",
    "d5",
    "d10",
    "w1",
    "w2",
    "w5",
    "w10",
)


def band(d: int, a: int, full: int) -> str:
    """Keep jointly observed and inferred classes separate."""
    if d:
        return ("w" if full else "d") + str(max(x for x in (1, 2, 5, 10) if x <= d))
    return "empty" if a < 0 else "zero" if a == 0 else "few" if a < 5 else "many"


def display(k: int, w: str) -> str:
    """Mark the candidate in place."""
    q = gaps()[k]
    t = q.tokens.copy()
    t[q.i] = f"[[{w}]]"
    return " ".join(t)


def draw(label: str) -> list[tuple[str, str]]:
    """Return up to sixty nonexact choices per band per half."""
    strata: dict[tuple[str, str], list[tuple[str, int, str]]] = defaultdict(list)
    for line in (WORK / f"{label}.tsv").read_text().splitlines():
        key, w, d, a, f = line.split()
        k = int(key)
        q = gaps()[k]
        if w != q.tokens[q.i].casefold():
            b = band(int(d), int(a), int(f))
            strata[(q.half, b)].append((digest(label + "/" + key + "/" + w), k, w))
    pairs = []
    for (half, b), pool in sorted(strata.items()):
        for _, k, w in sorted(pool)[:60]:
            s = display(k, w)
            pairs.append(
                (
                    "\t".join(
                        (label, half, b, str(len(pool)), str(k), w, digest(s)[:16])
                    ),
                    s,
                )
            )
    return pairs


def main() -> None:
    """Blind all distinct sampled displays."""
    pairs = [p for label in LABELS for p in draw(label)]
    (HERE / "draw.tsv").write_text(
        "size\thalf\tband\tpopulation\tgap\tword\tid\n"
        + "".join(k + "\n" for k, _ in pairs)
    )
    texts = sorted({s for _, s in pairs}, key=lambda s: digest("open/" + s))
    print(len(pairs), len(texts))
    for j in range(6):
        packet = texts[j::6]
        (WORK / f"p{j}.blind").write_text(
            "".join(f"{i // 10:03}.{i % 10} {s}\n" for i, s in enumerate(packet))
        )
        print(j, len(packet))


if __name__ == "__main__":
    main()

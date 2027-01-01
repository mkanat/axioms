"""Reconstruct count-mode choices and sample by complete decision history."""

from __future__ import annotations

from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from hashlib import sha256
from multiprocessing import get_context
from pathlib import Path

from ai.training.voynich.construct.conditional.corpus import keys, load, rows
from ai.training.voynich.construct.conditional.depth.matrix import (
    Matrix,
    Work,
    decisions,
)
from ai.training.voynich.construct.conditional.depth.measure import index, questions
from ai.training.voynich.construct.english.samples import BROWN, samples

HERE = Path(__file__).parent
TMP = Path("tmp/mobility")


def digest(s: str) -> str:
    """Hash a display or sampling key."""
    return sha256(s.encode()).hexdigest()


@cache
def originals() -> dict[str, list[list[str]]]:
    """Recover complete tokenized lines by document."""
    docs: dict[str, list[list[str]]] = defaultdict(list)
    for part in ("train", "dev", "test"):
        for doc, line in zip(
            (BROWN / f"{part}.ids").read_text().splitlines(),
            (BROWN / f"{part}.txt").read_text().splitlines(),
            strict=True,
        ):
            if any(w.isalpha() for w in line.split()):
                docs[doc.strip()].append(line.split())
    return docs


def panel(key: tuple[str, str]) -> list[tuple[str, str]]:  # ruff: ignore[too-many-locals]
    """Sample distinct questions by decision path and restore their context."""
    sample, fold = key
    train, held = load(*key)
    sites = index(rows(train))
    _, matches = questions(sites, rows(held))
    pools: dict[str, list[tuple[str, str, tuple[str, ...], str]]] = defaultdict(list)
    work = {d: Work() for d in range(2, 6)}
    for x, y in sorted({tuple(sorted(pair)) for pair in matches}):
        mx, my = Matrix(sites[x]), Matrix(sites[y])
        for a, b, u, v in ((x, y, mx, my), (y, x, my, mx)):
            for o in matches.get((a, b), []):
                hist = "".join(
                    {0: "T", 1: "R", -1: "A"}[n]
                    for n in decisions(
                        u.counts(o, work), v.counts(o, work), use_counts=True
                    )
                )
                pools[hist].append((digest(str((key, a, o))), a, o, b))
    cap = 40 if sample == "large" else 8
    start = (
        {} if sample == "large" else {r.doc: r.first for r in samples()[int(sample)]}
    )
    chosen = {
        (a, o): (b, h, len(pool), min(cap, len(pool)))
        for h, pool in pools.items()
        for _, a, o, b in sorted(pool)[:cap]
    }
    out = []
    for doc, lines in held.items():
        for j, line in enumerate(lines, start.get(doc, 0)):
            for i in range(2, len(line) - 2):
                k = (line[i], line[i - 2 : i] + line[i + 1 : i + 3])
                if k not in chosen:
                    continue
                b, h, total, n = chosen.pop(k)
                words = originals()[doc][j].copy()
                pos = [p for p, w in enumerate(words) if w.isalpha()]
                if not (tuple(words[p].casefold() for p in pos[: len(line)]) == line):
                    raise ValueError("Restored words differ from the held row")
                words[pos[i]] = "[[" + b + "]]"
                text = " ".join(words)
                out.append(
                    (
                        "\t".join(
                            map(
                                str,
                                (
                                    sample,
                                    fold,
                                    h,
                                    total,
                                    n,
                                    doc,
                                    j,
                                    i,
                                    digest(text)[:16],
                                ),
                            )
                        ),
                        text,
                    )
                )
    if chosen:
        raise ValueError("Some sampled rows were never located")
    return out


def main() -> None:
    """Create five blind packets with a shared manifest."""
    TMP.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4, mp_context=get_context("spawn")) as ex:
        pairs = [
            p
            for batch in ex.map(
                panel, [k for k in keys() if k[0] not in {"eva", "joined"}]
            )
            for p in batch
        ]
    (HERE / "sample.tsv").write_text(
        "sample\tfold\tpath\tpopulation\tdraw\tdoc\trow\tindex\tid\n"
        + "".join(k + "\n" for k, _ in pairs)
    )
    texts = sorted({s for _, s in pairs}, key=lambda s: digest("show" + s))
    print(len(pairs), len(texts))
    for j in range(5):
        packet = texts[j::5]
        (TMP / f"p{j}").write_text(
            "".join(f"{i // 10:03}.{i % 10} {s}\n" for i, s in enumerate(packet))
        )
        print(j, len(packet))


if __name__ == "__main__":
    main()

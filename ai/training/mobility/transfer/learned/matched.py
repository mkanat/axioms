"""Match two novel substitutions within a book and the same directed pair."""

from __future__ import annotations

import sys
from collections import Counter, defaultdict
from math import comb
from typing import TYPE_CHECKING, NamedTuple

from ai.training.mobility.transfer.compose.books.generate import eligible, fingerprint
from ai.training.mobility.transfer.single.books import BOOKS
from ai.training.mobility.transfer.single.common import Use, table
from ai.training.mobility.transfer.single.encode import WORK, digest

from .place import HERE, choices, read_train, titles
from .score import export

if TYPE_CHECKING:
    from .place import Sides


class Position(NamedTuple):
    """One candidate position with exactly one missing signed neighbor."""

    word: str
    side: str
    other: str
    known: bool
    use: Use
    key: bytes


def positions(
    doc: str, j: int, t: list[str], e: Sides, sub: dict[str, str]
) -> list[Position]:
    """Partition positions by whether the missing neighbor occurred for A."""
    result = []
    for i in range(1, len(t) - 1):
        a = t[i]
        if a not in sub:
            continue
        b = sub[a]
        lhs, rhs = t[i - 1], t[i + 1]
        if e.novel(b, lhs, rhs) != 1:
            continue
        if lhs not in e.before[b]:
            side, other, known = "left", rhs, lhs in e.before[a]
        else:
            side, other, known = "right", lhs, rhs in e.after[a]
        result.append(
            Position(a, side, other, known, Use(doc, j, i, tuple(t)), fingerprint(t))
        )
    return result


def matched(
    doc: str, items: list[Position], repeat: Counter[bytes]
) -> tuple[Position, Position] | None:
    """Select one matching pair without reading either judgment."""
    cells: dict[tuple[str, str, str], list[Position]] = defaultdict(list)
    for p in items:
        if repeat[p.key] == 1:
            cells[(p.word, p.side, p.other)].append(p)
    for cell in sorted(cells, key=lambda v: digest("/".join([doc, *v]))):
        options = sorted(cells[cell], key=lambda p: p.use.code())
        for x in options:
            if not x.known:
                continue
            for y in options:
                if not y.known and x.use.row != y.use.row:
                    return x, y
    return None


def design(n: int) -> tuple[int, float]:
    """Compute hypothetical sensitivity given the observed count of discordances."""
    weights = [comb(n, j) for j in range(n + 1)]
    k = n + 1
    cumulative = 0
    for i in range(n, -1, -1):
        cumulative += weights[i]
        if cumulative * 40 > 2**n:
            break
        k = i
    return k, sum(weights[i] * 2**i for i in range(k, n + 1)) / 3**n


def packets(
    shown: dict[str, str], controls: dict[str, str], side: dict[str, int], stage: str
) -> None:
    """Send paired items to separate blinded readers with mixed orientation."""
    extra = sorted(
        controls.keys() - shown.keys(), key=lambda x: digest("control-match/" + x)
    )[:120]
    (HERE / f"{stage}-controls.txt").write_text("".join(k + "\n" for k in extra))
    shown.update({k: controls[k] for k in extra})
    for i, k in enumerate(extra):
        side[k] = i % 2
    folder = WORK / stage
    folder.mkdir(parents=True, exist_ok=True)
    for parity in (0, 1):
        selected = sorted(
            (k for k in shown if side[k] == parity),
            key=lambda k: digest("matched/" + k),
        )
        chunks = (len(selected) + 399) // 400
        for j in range(chunks):
            keys = selected[j::chunks]
            p = 2 * j + parity
            (folder / f"p{p}").write_text(
                "".join(
                    f"{i // 10:03}.{i % 10} {shown[k]}\n" for i, k in enumerate(keys)
                )
            )
            print("packet", p, len(keys))


def original_rows() -> set[bytes]:
    """Exclude the earlier panel's assigned source paragraphs from replication."""
    indexes: dict[str, set[int]] = defaultdict(set)
    for q in table(HERE / "matched.tsv"):
        indexes[q["doc"]].add(int(q["row"]))
    seen = set()
    for doc, ns in indexes.items():
        text = (BOOKS / "parts" / doc).read_text(encoding="utf-8").splitlines()
        seen.update(fingerprint(text[i].split()) for i in ns)
    return seen


def prepare(stage: str) -> None:
    """Enumerate each new book and omit duplicates before the matching step."""
    maps = {k: choices(k) for k in (1, 10, 100)}
    seen, e = read_train(maps)
    sub = {a: c.b for a, c in maps[100].items()}
    repeat: Counter[bytes] = Counter()
    counts: Counter[str] = Counter()
    inventory = {}
    if stage == "extension":
        seen.update(original_rows())
    for doc in titles(13000, 16000) if stage == "matched" else titles(16000, 20000):
        counts["books"] += 1
        items = []
        for j, line in enumerate(
            (BOOKS / "parts" / doc).read_text(encoding="utf-8").splitlines()
        ):
            t = line.split()
            counts["rows"] += 1
            if not eligible(t):
                continue
            k = fingerprint(t)
            if k in seen:
                continue
            repeat[k] += 1
            items.extend(positions(doc, j, t, e[100], sub))
        inventory[doc] = items
    counts["unique_rows"] = sum(v == 1 for v in repeat.values())
    present(inventory, repeat, sub, counts, stage)


def present(
    inventory: dict[str, list[Position]],
    repeat: Counter[bytes],
    sub: dict[str, str],
    counts: Counter[str],
    stage: str,
) -> None:
    """Save every selected member with book-local coordinates."""
    rows: list[list[str | int | float]] = []
    shown = {}
    controls = {}
    side = {}
    for doc, items in inventory.items():
        counts["one_new"] += sum(repeat[p.key] == 1 for p in items)
        pair = matched(doc, items, repeat)
        if not pair:
            continue
        counts["paired"] += 1
        for p in pair:
            u = p.use
            content = u.display(sub[p.word])
            k = digest(content)[:20]
            if k in shown:
                raise ValueError("Repeated display")
            shown[k] = content
            original = u.display(p.word)
            controls[digest(original)[:20]] = original
            side[k] = int(digest("flip/" + doc), 16) % 2 ^ int(p.known)
            rows.append(
                [
                    "A-only" if p.known else "neither",
                    doc,
                    u.row,
                    u.pos,
                    p.word,
                    sub[p.word],
                    p.side,
                    p.other,
                    k,
                ]
            )
    print(counts)
    export(stage + "-coverage", "key n", [[k, v] for k, v in counts.items()])
    export(stage, "group doc row index a b side other id", rows)
    packets(shown, controls, side, stage)


if __name__ == "__main__":
    prepare("extension" if "extension" in sys.argv else "matched")

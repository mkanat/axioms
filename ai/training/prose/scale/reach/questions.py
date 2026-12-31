"""Build evaluation questions from already sealed writer replies and all original targets."""

from __future__ import annotations

import hashlib
from collections import defaultdict
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.free.sample import read
from ai.training.prose.scale.shared import TAGS, folder, sample
from ai.training.prose.scale.write.ledger import decisions, fingerprint, root

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.free.sample import Opening
    from ai.training.prose.live.names import Words

PROBE = Struct("<9I")
MISSING = 2**32 - 1
RULES = ("text_col", "short_one_col", "text", "short_one")
HALVES = ("a2", "b2", "full")
END = 0


def work(base: Path, split: str) -> Path:
    """Keep all private ordinals and placements in the ignored workspace."""
    return folder(base) / "reach" / split


def verify(base: Path, split: str) -> None:
    """Verify all answers used here and match the original opening addresses."""
    parent = root(base, split)
    for tag in TAGS:
        path = parent / tag
        lines = (path / "issued.sha256").read_text(encoding="ascii").splitlines()
        record = {p: h for h, p in (s.split("  ", 1) for s in lines)}
        if len(record) != len(lines):
            raise ValueError("Duplicate file in manifest")
        for part in ("", "dense"):
            for name in ("openings", *RULES):
                file = path / part / f"{name}.tsv"
                key = str(file.relative_to(path))
                val = fingerprint(file)
                if record[key] != val:
                    raise ValueError(("Unsealed ledger", file))
                if name == "openings" and fingerprint(sample(base, split, part)) != val:
                    raise ValueError(("Different sample", file))


def pairings(groups: dict[int, list[tuple[int, int]]]) -> dict[int, int]:
    """Assign pairs on visible words before reading the target lengths."""

    def order(item: tuple[int, int]) -> bytes:
        return hashlib.sha256(f"scale.reach.v1.{item[0]}".encode("ascii")).digest()

    pairs: dict[int, int] = {}
    for g in groups.values():
        g.sort(key=order)
        for i in range(0, len(g) - 1, 2):
            (a, u), (b, v) = g[i : i + 2]
            if u == v:
                continue
            pairs[a] = b
            pairs[b] = a
    return pairs


class Surface:
    """Read held-out text and exposure checks only while evaluating sealed replies."""

    def __init__(self, base: Path, split: str) -> None:
        """Use the shared vocabulary for each training size."""
        path = base / "prose" / split
        self.starts = memoryview(mapped(path / "starts")).cast("I")
        self.words = memoryview(mapped(path / "text")).cast("I")
        self.pages = memoryview(mapped(path / "pages")).cast("I")
        self.alpha = memoryview(mapped(path / "letters"))
        overlap = path.parent / "overlap"
        self.whole = memoryview(mapped(overlap / f"{split}.six")).cast("I")
        self.flags = memoryview(mapped(overlap / f"{split}.rows")).cast("I")

    def address(self, o: Opening) -> int:
        """Verify every cut before looking up any Mass."""
        p = self.starts[o.row] + o.cut
        if (
            o.page != self.pages[o.row]
            or p != o.n + o.row + 3
            or o.cut <= 0
            or p >= self.starts[o.row + 1]
        ):
            raise ValueError(o)
        return p

    def goal(self, o: Opening) -> Words:
        """Return one to six original positions through any earlier End."""
        p = self.address(o)
        return tuple(self.words[p : min(p + 6, self.starts[o.row + 1])])

    def match(self, openings: list[Opening]) -> dict[int, int]:
        """Use the common last Mass and remove pairs sharing another."""
        groups: dict[int, list[tuple[int, int]]] = defaultdict(list)
        if len({o.page for o in openings}) != len(openings):
            raise ValueError("Multiple openings in a primary article")
        for o in openings:
            if o.cut >= 5:
                p = self.address(o)
                groups[self.words[p - 1]].append((o.n, self.words[p - 2]))
        return pairings(groups)


class Case(NamedTuple):
    """One true trajectory, its counterfactual pairing and its preissued candidates."""

    opening: Opening
    main: bool
    first: bool
    clear: bool
    alphabetic: bool
    whole: int
    goal: Words
    partner: int
    other: Words
    issued: dict[tuple[str, str], Words]

    def words(self) -> dict[Words, None]:
        """Deduplicate probes at this opening only, in a fixed order."""
        out = dict.fromkeys((self.goal[:1], self.goal))
        if self.other:
            out[self.other[:1]] = None
            out[self.other] = None
        if self.main:
            for tag in HALVES:
                for rule in RULES:
                    y = self.issued[(tag, rule)]
                    if y:
                        out[y] = None
        return out


def cases(base: Path, split: str) -> Iterator[Case]:
    """Keep every main and dense request in ascending article order."""
    surface = Surface(base, split)
    main = list(read(sample(base, split)))
    partners = surface.match(main)
    index = {o.n: o for o in main}
    dense = {o.n: o for o in read(sample(base, split, "dense"))}
    if index.keys() & dense.keys():
        raise ValueError("Overlapping samples")
    rows = {
        (part, tag, rule): decisions(root(base, split) / tag / part, rule)
        for part in ("", "dense")
        for tag in TAGS
        for rule in RULES
    }
    count = 0
    for o in read(sample(base, split, "wide")):
        primary = o.n in index
        if o != (index if primary else dense)[o.n]:
            raise ValueError(("Opening mismatch", o))
        part = "" if primary else "dense"
        issued = {}
        for tag in TAGS:
            for rule in RULES:
                n, reply = next(rows[(part, tag, rule)])
                if n != o.n:
                    raise ValueError(("Reordered reply", o, rule, tag, n))
                given = reply.through
                issued[(tag, rule)] = given[:1] if rule.endswith("_col") else given
        goal = surface.goal(o)
        j = partners.get(o.n, -1)
        yield Case(
            o,
            primary,
            not o.row or surface.pages[o.row - 1] != o.page,
            not any(surface.flags[2 * o.row : 2 * o.row + 2]),
            all(surface.alpha[x] for x in goal),
            surface.whole[o.n],
            goal,
            j,
            surface.goal(index[j]) if j != -1 else (),
            issued,
        )
        count += 1
    if count != len(main) + len(dense) or any(next(it, None) for it in rows.values()):
        raise ValueError("Surplus reply or incomplete ledger")


def encode(c: Case, y: Words) -> bytes:
    """Encode one positive-length query, preserving an early End as the last Mass."""
    n, _, row, cut = c.opening
    if not y or len(y) > 6 or any(x <= 0 for x in y[:-1]) or max(y) >= MISSING:
        raise ValueError(y)
    return PROBE.pack(n, row, cut, *y, *([MISSING] * (6 - len(y))))


def prepare(base: Path, split: str, dest: Path) -> None:
    """Write a deterministic stream, never pairing across a training boundary."""
    verify(base, split)
    queries = 0
    with dest.open("wb") as f:
        for c in cases(base, split):
            for y in c.words():
                f.write(encode(c, y))
                queries += 1
    if queries == 0:
        raise ValueError("No evaluation questions")
    print(queries, "distinct questions across the sample", flush=True)

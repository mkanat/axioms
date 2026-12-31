"""Compare the position scanner with all pairs of sites in tiny articles."""

from __future__ import annotations

import struct
import subprocess
import unittest
from collections import Counter
from itertools import permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterator

# Each character is one token, each string one paragraph. The first eligible
# occurrence may miss, and the rivals can have room in separate paragraphs.
ARTICLES = (
    ("rpxabcurpxabcu", "rpyabcv"),
    ("rpxabcvrpyabcu", "rpyabcu"),
    ("x", "abcu", "rpyabcu"),
    ("rpxabcu", "rpy"),
    ("x~~~~xabcv", "y~~~~yabcu"),
    ("x", "xabcuxabcv", "yabcv"),
    ("x~~cuyabcv", "x~bcvyaxcv"),
    ("uabcxabcu", "x~~ux~~~~u"),
    ("rpxabcu", "cy~v", "x~~v"),
    ("pyab~u", "y~~~~v"),
    ("c~u", "vbc", "bu", "a~v", "a~~~u"),
    ("uxu", "yvu"),
    ("rpxab",),
    ("...",),  # An article with no queried words still advances the shift.
    ("cu",),
    ("vabcy",),
)
PAGES = tuple("".join(article) for article in ARTICLES)


def _index(base: Path) -> None:
    text = [0, 0]
    starts = [len(text)]
    pages = []
    for page, article in enumerate(ARTICLES):
        for paragraph in article:
            text.extend(map(ord, paragraph))
            text.append(0)
            starts.append(len(text))
            pages.append(page)
    index = base / "links" / "index"
    train = base / "prose" / "train"
    index.mkdir(parents=True)
    train.mkdir(parents=True)
    for path, data in (
        (index / "text", text),
        (index / "starts", starts),
        (train / "pages", pages),
    ):
        path.write_bytes(struct.pack(f"<{len(data)}I", *data))


def _cell(prompt: str, rival: str, target: str, d: int) -> Counter[str]:
    anchor = prompt[-d]
    counts: Counter[str] = Counter()
    for article in ARTICLES:
        words = "".join(article)
        pairs = [
            (p, i, j)
            for p in article
            for i, a in enumerate(p)
            for j, b in enumerate(p)
            if a == anchor and b == target
        ]
        gaps = {j - i for _, i, j in pairs}
        hits = [(p, i, j) for p, i, j in pairs if j - i == d]
        tail = [(p, i, j) for p, i, j in hits if p[j - 1] == prompt[-1]]
        first: dict[str, str] = {}
        for p in article:
            for a, b in zip(p, p[d:], strict=False):
                first.setdefault(a, b)
        common = anchor in first and rival[-d] in first

        counts["exact"] += bool(hits)
        counts["occurrences"] += len(hits)
        counts["reverse"] += -d in gaps
        counts["absolute"] += any(abs(g) == d for g in gaps)
        counts["shorter"] += d - 1 in gaps
        counts["longer"] += d + 1 in gaps
        counts["beside"] += any(abs(g - d) == 1 for g in gaps)
        counts["adjacent"] += 1 in gaps
        counts["paragraph"] += bool(pairs)
        counts["article"] += anchor in words and target in words
        counts["ordered"] += any(g > 0 for g in gaps)
        counts["conditioned"] += bool(tail)
        counts["two"] += any(p[j - 2 : j] == prompt[-2:] for p, _, j in tail)
        counts["bridge"] += d > 1 and any(p[i + 1] == prompt[1 - d] for p, i, _ in tail)
        counts["matched"] += common and bool(hits)
        counts["equal"] += common and first[anchor] == target
    return counts


def _queries() -> Iterator[tuple[tuple[str, str], str, int, int]]:
    # The shared p has two different successors. q, z and w are unseen.
    for a, b, targets in (("rpxabc", "rpyabc", "uv"), ("rpxabc", "rqzabc", "uw")):
        yield from product(
            ((a, b), (b, a)), (targets, targets[::-1]), range(1, len(a) + 1), (0, 1)
        )


class ObserveTest(unittest.TestCase):
    """Exercise both trigger choices and both permutations of each axis."""

    def _check_links(self, binary: Path, changes: Path, original: Path) -> None:
        base = original.parent
        pairs, links, counts = base / "pairs", base / "links.tsv", base / "second"
        # ~ occurs only in the link vocabulary. z and ! have no occurrences.
        cases = list(product(permutations("abcpruvxy~z!", 2), (0, 1)))
        with pairs.open("w", encoding="utf-8") as file:
            for k, ((a, b), trigger) in enumerate(cases):
                print(k, ord(a), ord(b), trigger, sep="\t", file=file)
        subprocess.run([binary, base, changes, counts, pairs, links], check=True)
        if counts.read_bytes() != original.read_bytes():
            self.fail("Adding lexical pairs changed the position counts")

        with links.open(encoding="utf-8") as file:
            for k, ((a, b), trigger) in enumerate(cases):
                x = {i for i, p in enumerate(PAGES) if a in p}
                y = {i for i, p in enumerate(PAGES) if b in p}
                together = sum(
                    any(a in p and b in p for p in article) for article in ARTICLES
                )
                current, previous = (y, x) if trigger else (x, y)
                shifted = sum((i - 1) % len(PAGES) in previous for i in current)
                expected = (k, len(x), len(y), len(x & y), together, shifted)
                actual = tuple(map(int, file.readline().split("\t")))
                if actual != expected:
                    self.fail(f"{a} {b} trigger={trigger}: {actual} != {expected}")
            if file.read():
                self.fail("Unexpected trailing links")

    def test_all_counts(self) -> None:
        """Require every output line, including the two frequency margins."""
        with TemporaryDirectory() as temp:
            base = Path(temp)
            _index(base)
            binary = compile_program("prompts/observe", base)
            changes, output = base / "changes", base / "counts"
            with changes.open("w", encoding="utf-8") as file:
                for k, ((a, b), targets, d, trigger) in enumerate(_queries()):
                    n = 1 - d if d > 1 else -1
                    terms = a[-d] + b[-d] + targets + a[-1] + a[-2] + a[n] + b[n]
                    print(k, d, *map(ord, terms), trigger, sep="\t", file=file)
            subprocess.run([binary, base, changes, output], check=True)
            with output.open(encoding="utf-8") as file:
                for k, ((a, b), targets, d, _) in enumerate(_queries()):
                    cells = [
                        _cell(p, q, t, d) for p, q in ((a, b), (b, a)) for t in targets
                    ]
                    rows = {name: [c[name] for c in cells] for name in cells[0]}
                    words = a[-d] + b[-d] + targets
                    rows["pages"] = [sum(w in p for p in PAGES) for w in words]
                    rows["tokens"] = ["".join(PAGES).count(w) for w in words]
                    for name, values in rows.items():
                        expected = "\t".join((str(k), name, *map(str, values))) + "\n"
                        actual = file.readline()
                        if actual != expected:
                            self.fail(
                                f"{a} {b} {targets} d={d}: {actual!r} != {expected!r}"
                            )
                if file.read():
                    self.fail("Unexpected trailing counts")
            self._check_links(binary, changes, output)

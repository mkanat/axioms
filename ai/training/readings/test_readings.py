"""Cross-check the production scans on small complete paragraphs and changed inputs."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import subprocess
from array import array
from collections import Counter
from fractions import Fraction
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override
from unittest import TestCase

from ai.training.completion.index import build
from ai.training.readings import audit, choose, corpus, records, sample, score, writing

WINDOWS: tuple[str, ...] = (
    "Orbit age age tale : dust Orbit East book : grass hill right",
    "boat red red dust young 2 Orbit Gold ash ashes slow hour comets",
    "twin kind reed farm : rise Orbit songs fire shore reef whale wet",
    "stars wind dot dark dark hot Orbit light west west west sun gold",
)
SHARDS: tuple[tuple[str, ...], ...] = (
    (
        WINDOWS[0],
        "Orbit tale comets dust Dark book age red",
        "Red red red Orbit east red . Orbit age",
        "orbit",
        "dust wind",
        "Orbit ",
        "wind "
        + WINDOWS[2]
        + " age age age songs red tall red red wind bright dark hot fall sun moon",
        "",
    ),
    (
        WINDOWS[1],
        "orbit hill",
        "wind dust orbit hill hint tide hour",
        WINDOWS[3],
        "hill dot wind wind reed reed reed wind wind wind young boat ashes "
        + WINDOWS[0].replace("Orbit age", "left age"),
        "grass helms river wind song age fire reef young tide age age red age age "
        + WINDOWS[2]
        + " tail hint tide hour age wind tale tale star red red red red age hot red",
    ),
)
type Frames = list[list[str]]


def mass(row: list[str], p: int) -> str:
    """Give an empty column outside a paragraph."""
    return row[p] if 0 <= p < len(row) else ""


def disjoint(rows: Frames) -> list[set[str]]:
    """Take only measured alphabetic Masses unique to a single window."""
    bags = [{s for s in row if s and s.isalpha() and s != "orbit"} for row in rows]
    return [{s for s in b if sum(s in x for x in bags) == 1} for b in bags]


def direct(
    rows: Frames, view: str
) -> tuple[dict[str, tuple[int, ...]], tuple[int, ...]]:
    """Enumerate joint support in ordinary Python, with no packed fields."""
    bits = {rule: [0] * 16 for rule in choose.METHODS}
    allowed = [d for d in range(-6, 7) if choose.visible(view, d)]
    cues = disjoint(rows)
    order = []
    for lines in SHARDS:
        for number, text in enumerate(lines):
            prior = bool(number % 2 and "orbit" in lines[number - 1].casefold().split())
            words = text.casefold().split()
            for p, w in enumerate(words):
                if w != "orbit":
                    continue
                fresh = all(
                    sum(row[d + 6] == mass(words, p + d) for d in allowed)
                    < (len(allowed) + 1) // 2
                    for row in rows
                )
                hits = dict.fromkeys(choose.METHODS, 0)
                for u, row in enumerate(rows):
                    same = {j for j in allowed if mass(words, p + j) == row[6 + j]}
                    matches = [
                        (j, d)
                        for j in allowed
                        for d in allowed
                        if mass(words, p + j) == row[6 + d]
                    ]
                    good = [(j, d) for j, d in matches if row[6 + d] in cues[u]]
                    mirror = any(
                        row[6 + d] in cues[u] and mass(words, p - d) == row[6 + d]
                        for d in allowed
                    )
                    shared = [
                        (j, d)
                        for j, d in matches
                        if row[6 + d].isalpha() and row[6 + d] != "orbit"
                    ]
                    flags = {
                        "exact": any(j == d for j, d in good),
                        "mirror": mirror,
                        "near": bool(good),
                        "side": any(j * d > 0 for j, d in good),
                        "opposite": any(j * d < 0 for j, d in good),
                        "rare": bool(good),
                        "alphabetic": bool(good),
                        "far": any(min(abs(j), abs(d)) >= 3 for j, d in good),
                        "same_offset": bool(same),
                        "literal": bool(matches),
                        "shared": bool(shared),
                        "alone": any(j * d > 0 for j, d in shared),
                        "two": len({row[6 + d] for _, d in good}) >= 2,
                        "first": bool(good) and not prior,
                        "fresh": bool(good) and fresh,
                    }
                    for name, ok in flags.items():
                        hits[name] += int(ok) << u
                for name, mask in hits.items():
                    bits[name][mask] += 1
                order.append(hits["near"])
                prior = True
    turns = tuple(
        sum(
            (m >> a) & (order[(i + d) % len(order)] >> b) & 1
            for i, m in enumerate(order)
            for d in (k, -k)
        )
        for k in (1, len(order) // 2)
        for a, b in choose.PAIRS
    )
    return {name: tuple(v) for name, v in bits.items()}, turns


def alternatives(rows: Frames) -> list[list[int]]:
    """Rebuild every larger, relaxed or shifted support set by direct enumeration."""
    cues = disjoint(rows)
    aligned = [
        [i - 6 for i, s in enumerate(row) if s in c]
        for c, row in zip(cues, rows, strict=True)
    ]
    witness: list[list[list[bool]]] = [[] for _ in range(8)]
    for lines in SHARDS:
        start = 2
        for i in range(0, len(lines), 2):
            contents = " ".join(lines[i : i + 2]).casefold().split()
            document = [bool(c.intersection(contents)) for c in cues]
            witness[6].append(document)
            if "orbit" in contents:
                witness[7].append(document)
        for text in lines:
            words = text.casefold().split()
            here = [
                [
                    any(s in c for i, s in enumerate(words) if 0 < abs(i - p) <= 6)
                    for c in cues
                ]
                for p in range(len(words))
            ]
            witness[0].extend(here)
            for p in range(len(words)):
                witness[1].append(
                    [
                        any(mass(words, p + d) == row[d + 6] for d in ds)
                        for row, ds in zip(rows, aligned, strict=True)
                    ]
                )
            paragraph = [bool(c.intersection(words)) for c in cues]
            witness[2].append(paragraph)
            if "orbit" in words:
                witness[3].append(paragraph)
            if words.count("orbit") == 1:
                p = words.index("orbit")
                choices = [
                    j
                    for j in (p - 13, p + 13)
                    if all(6 <= z < len(words) - 6 for z in (p, j))
                ]
                if choices:
                    witness[4].append(here[p])
                    witness[5].append(here[choices[-1 if (start + p) % 2 else 0]])
            start += len(words) + 1
    return [
        [sum(row[i] for row in events) for i in range(4)]
        + [sum(row[i] and row[j] for row in events) for i, j in choose.PAIRS]
        for events in witness
    ]


class ReadingTests(TestCase):
    """Use two independently numbered shards with multiple rows per page."""

    root: ClassVar[Path]
    parts: ClassVar[list[Path]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build indices and executables used by the corpus experiment itself."""
        tmp = TemporaryDirectory(dir=corpus.OUT if corpus.OUT.is_dir() else None)
        cls.addClassCleanup(tmp.cleanup)
        cls.root = root = Path(tmp.name)
        cls.parts = []
        ids: dict[str, int] = {}
        totals: array[int] = array("I")
        for i, lines in enumerate(SHARDS):
            path = root / f"shard{i}"
            cls.parts.append(path)
            source = root / f"toy{i}"
            source.write_text("\n".join(lines) + "\n", encoding="utf-8")
            build(source, path)
            local = corpus.merge(path, ids, totals)
            (root / f"0{i}.ids").write_bytes(local.tobytes())
            starts = memoryview((path / "starts").read_bytes()).cast("I")
            (root / f"0{i}.pages").write_bytes(starts[2::2].tobytes())
        (root / "words").write_text("".join(s + "\n" for s in ids), encoding="utf-8")
        (root / "counts").write_bytes(totals.tobytes())
        for name in ("records", "other", "compare", "write"):
            records.compile_program(name, root)
        cls.prepare("original", WINDOWS)

    @classmethod
    def prepare(cls, prefix: str, windows: tuple[str, ...]) -> None:
        """Run without any label, title, page or source metadata for the queries."""
        root = cls.root
        (root / f"{prefix}.text").write_text(
            "\n".join(windows) + "\n", encoding="utf-8"
        )
        records.encode(root, prefix)
        for i, path in enumerate(cls.parts):
            subprocess.run(
                [root / "records", root, prefix, f"0{i}", path],
                check=True,
                stdout=subprocess.DEVNULL,
            )
        subprocess.run(
            [root / "other", root, prefix, *cls.parts],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        for name in ("compare", "write"):
            subprocess.run([root / name, root / prefix, "2"], check=True)
        choose.predict(root, prefix, other=True)

    def test_support(self) -> None:
        """Count shared positions and deduplicate repeated witnesses literally."""
        for view, _, e in choose.read(self.root, "original"):
            rows = [
                [
                    x if choose.visible(view, i - 6) else ""
                    for i, x in enumerate(line.casefold().split())
                ]
                for line in WINDOWS
            ]
            self.assertEqual((e.counts, e.turns), direct(rows, view))
            self.assertEqual(e.match13, 15)
            self.assertEqual(e.match7, 15)
        lines = (self.root / "original.other").read_text(encoding="ascii").splitlines()
        self.assertEqual(
            [list(map(int, s.split())) for s in lines],
            alternatives([s.casefold().split() for s in WINDOWS]),
        )

    def test_mask(self) -> None:
        """Change hidden Masses even to previously unknown or shared Masses."""
        for view, positions in (("hole", {7}), ("left", set(range(7, 13)))):
            altered = tuple(
                " ".join(
                    ("newword" if n % 2 else "age") if i in positions else w
                    for i, w in enumerate(line.split())
                )
                for n, line in enumerate(WINDOWS)
            )
            self.prepare(view, altered)
            for extension in ("partners", "next"):

                def lines(
                    prefix: str, v: str = view, ext: str = extension
                ) -> list[str]:
                    return [
                        line
                        for line in (self.root / f"{prefix}.{ext}")
                        .read_text(encoding="ascii")
                        .splitlines()
                        if line.split()[1] == v
                    ]

                self.assertEqual(lines(view), lines("original"))

    def test_single(self) -> None:
        """Replace the other three contexts completely. Solo writing cannot change."""
        other = "nothing " * 6 + "Orbit " + "red " * 6
        self.prepare("alone", (WINDOWS[0], other, other, other))

        def singles(name: str) -> list[str]:
            return [
                line
                for line in (self.root / f"{name}.next")
                .read_text(encoding="ascii")
                .splitlines()
                if line.split()[2] == "0" and line.split()[3] in writing.SINGLE
            ]

        self.assertEqual(singles("alone"), singles("original"))
        with (self.root / "original.next").open(encoding="ascii") as f:
            ranks = writing.predictions(f, 0, "left", 0)
        tokens = (self.root / "words").read_text(encoding="utf-8").splitlines()
        actual: Counter[int] = Counter()
        for shard in SHARDS:
            for line in shard:
                words = line.casefold().split()
                actual.update(
                    tokens.index(words[i + 1])
                    for i, w in enumerate(words[:-1])
                    if w == "orbit"
                )
        self.assertEqual(
            ranks[("pool", -1)],
            tuple(sorted(actual, key=lambda k: (-actual[k], k))[:10]),
        )
        self.assertEqual(tokens[ranks[("run", -1)][0]], "east")

    def test_order(self) -> None:
        """Repeat all presentations and verify every assignment and relative score."""
        expected: dict[tuple[str, str], score.Result] = {}
        for order in permutations(range(4)):
            self.prepare("order", tuple(WINDOWS[i] for i in order))
            label = order.index(order[0] ^ 1) - 1
            for truth in range(3):
                display = order.index(order[0] ^ (truth + 1)) - 1
                self.assertEqual(audit.vote(order, "ABC"[display], 2), truth)
            with (self.root / "order.other").open(encoding="ascii") as wider:
                for view, uses, e in choose.read(self.root, "order"):
                    methods = choose.comparisons(uses, e)
                    if view == "both":
                        methods.update(choose.wider(wider, e))
                    for name, v in methods.items():
                        result = score.credit(label, v)
                        self.assertEqual(
                            expected.setdefault((view, name), result), result
                        )

    def test_no_evidence(self) -> None:
        """Include all ties and ordinary unseen central spellings in the denominator."""
        self.prepare("unseen", tuple(s.replace("Orbit", "Zyz") for s in WINDOWS))
        for _, _, e in choose.read(self.root, "unseen"):
            values = choose.place(e.counts["near"])
            self.assertEqual(choose.best(values), 7)
            self.assertEqual(
                score.credit(0, values),
                score.Result(assignment=1 / 3, tied=True, triple=0.5),
            )
        for mask in range(1, 8):
            scores = tuple(Fraction((mask >> (i ^ j) - 1) & 1) for i, j in choose.PAIRS)
            self.assertEqual(choose.best(scores), mask)
            self.assertAlmostEqual(
                sum(score.credit(i, scores).assignment for i in range(3)), 1
            )

    def test_sampling(self) -> None:
        """Relabel destinations without changing their equality pattern."""

        def sample_deck(offset: int) -> list[tuple[int, ...]]:
            pool = []
            for word in ("Orbit", "orbit", "Other"):
                for page in range(30):
                    for slot in (6, 10):
                        pool.append(
                            sample.Use(
                                sample.Ref(
                                    page, page, slot, 24, 100 + page % 4 + offset
                                ),
                                (word,) * 13,
                            )
                        )
            return [
                tuple(u.ref.page for u in group)
                for group in sample.draw(pool, 1, Counter())
            ]

        pages = sample_deck(0)
        self.assertEqual(pages, sample_deck(211))
        self.assertEqual(len({u for panel in pages for u in panel}), 8)

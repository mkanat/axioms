# ruff: file-ignore[pytest-unittest-assertion]
"""Run exact position scans and compare them with a separate small calculation."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from struct import Struct
from typing import ClassVar, override

from ai.training.alternates.common import compile_scan
from ai.training.alternates.contrast import Choice, choices
from ai.training.alternates.fresh import groups as prior_evidence
from ai.training.alternates.isolation.evaluate import answers
from ai.training.alternates.judge import differences
from ai.training.alternates.layout.move import Profile as Positions
from ai.training.alternates.layout.move import cleaned
from ai.training.alternates.layout.move import compare as crossed
from ai.training.alternates.layout.observe import observe, select
from ai.training.alternates.layout.orders import Offer
from ai.training.alternates.layout.replay import observed
from ai.training.alternates.layout.score import predictions
from ai.training.alternates.layout.transfer import transfer
from ai.training.alternates.nominate import MODES, RULES, forecasts, produce
from ai.training.alternates.placement.novel import audit, proposed, variants
from ai.training.alternates.placement.outcomes import count, read, requests, word_ids
from ai.training.alternates.prepare import encode, inventory, sample
from ai.training.alternates.references import Identity, Mention, unanimous
from ai.training.alternates.shared import Shared, collect, masks, pair
from ai.training.alternates.shared import direct as cooccurrence
from ai.training.alternates.terms import Term, registry, strict

type Origin = tuple[str, str]
type Profile = dict[Origin, set[tuple[int, int]]]
RECORD = Struct("=11I")
FILLER = "red orange yellow green blue violet"
ROWS = [
    f"{FILLER} went from {word} to school {FILLER}"
    for word in ("Ivy Harbor", "Ivy Harbor", "Canyon", "Canyon")
] + [
    f"{FILLER} school to Cliffs from went {FILLER}",
    "school to Cliffs from went",
    "Bridge to Marsh and Bridge",
    "Bridge to Marsh",
    "Harbor , Canyon to school Ivy Harbor",
    "Name of Lake at sunset",
    "Name of Lake on Monday",
    "BRIDGE TO SCHOOL",
    "blue Atlas east",
    "red Atlas west",
    "blue Orion west",
    "red Orion east",
    "blue Forest east",
    "red Forest west",
    "blue Ocean east",
    "red Ocean west",
    *(["Aster Point ( AP )"] * 2),
    *(["Beacon Bay ( BB )"] * 2),
    *(["Delta Circle [ DC ]"] * 3),
    *(["Grove ( Maple )"] * 2),
    *(["Grove ( Cedar near"] * 2),
    *(["Grove ) Birch ("] * 2),
    "",
]


def profile(lines: list[str], samples: bytes, form: Term, u: int) -> Profile:
    """Derive all positions by re-reading the supplied English."""
    out: Profile = defaultdict(set)
    for rank in range(2):
        _, r, j, *_rest = map(
            int, RECORD.unpack_from(samples, (2 * u + rank) * RECORD.size)
        )
        a = lines[r].split()
        words = form.text.split()
        if a[j : j + len(words)] != words:
            raise ValueError("Incorrect spelling")
        positions = [j - 2, j - 1, j + len(words), j + len(words) + 1]
        near = [a[p] if 0 <= p < len(a) else "" for p in positions]
        for i, k in combinations(range(4), 2):
            x, y = near[i], near[k]
            if x == y or x in words or y in words or not x.isalpha() or not y.isalpha():
                continue
            if x < y:
                out[(x, y)].add((i, k))
            else:
                out[(y, x)].add((k, i))
    return out


def direct(a: Profile, b: Profile) -> tuple[int, ...]:
    """Count matching assignments from sets, with no column index."""
    loose = aligned = both = immediate = single = order = reverse = 0
    for key in a.keys() & b.keys():
        common = a[key] & b[key]
        loose += 1
        aligned += bool(common)
        both += any((j < 2) != (i < 2) for i, j in common)
        immediate += any({i, j} == {1, 2} for i, j in common)
        single += any((j < 2) == (i < 2) for i, j in common)
        order += any((i < j) == (k < m) for i, j in a[key] for k, m in b[key])
        reverse += any((3 - i, 3 - j) in a[key] for i, j in b[key])
    return loose, aligned, both, immediate, single, order, reverse


class Pipeline(unittest.TestCase):
    """Test the complete path on a tiny fixture with independent witnesses."""

    folder: ClassVar[Path]
    forms: ClassVar[list[Term]]
    index: ClassVar[dict[str, int]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Use an isolated version of the same article files."""
        scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(scratch.cleanup)
        p = Path(scratch.name)
        cls.folder = p
        rows = p / "locations" / "train"
        rows.mkdir(parents=True)
        # Rows seven and eight share a page, with different paragraphs.
        (rows / "rows").write_bytes(
            b"".join(Struct("=I").pack(i) for i in range(len(ROWS) + 1) if i != 8)
        )
        (p / "train.txt").write_text("".join(s + "\n" for s in ROWS), encoding="utf-8")
        encode(p, p)
        inventory(p, p, 2)
        sample(p, p, 2)
        produce(p, MODES)
        cls.forms = registry(p)
        cls.index = {t.text: i for i, t in enumerate(cls.forms)}

    def test_frequency(self) -> None:
        """A repeated word still supplies just one page."""
        self.assertEqual(self.forms[self.index["Bridge"]], Term("Bridge", 3, 2))
        self.assertIn("Name of Lake", self.index)
        self.assertNotIn("of Lake", self.index)
        self.assertNotIn("to school", self.index)
        self.assertNotIn("Monday", self.index)

    def test_letters(self) -> None:
        """Check folded words, runs across boundaries, capitals and length."""
        a = Term("Ivy Harbor", 3, 3)
        for b in ("Harbor", "HARbor", "IV", "VYHugo", "Ivy League"):
            self.assertFalse(strict(a, Term(b, 1, 1)))
        self.assertTrue(strict(a, Term("Canyon", 3, 3)))

    def test_search(self) -> None:
        """The first stage can rank a different width at the same origin."""
        rows = list(forecasts("near", self.folder))
        self.assertEqual(len(rows), 2 * len(self.forms))
        self.assertEqual(
            rows[2 * self.index["Ivy Harbor"] + 1].choices["aligned"].partner,
            self.index["Canyon"],
        )
        self.assertTrue(
            all(
                a.ties == 0 or (a.partner < 0) == (a.ties > 1)
                for r in rows
                for a in r.choices.values()
            )
        )

    def test_scores(self) -> None:
        """Verify direction, distance and width of every compared spelling."""
        p = self.folder
        pairs = list(combinations(range(len(self.forms)), 2))
        (p / "requests").write_text(
            "".join(f"{a} {b}\n" for a, b in pairs), encoding="ascii"
        )
        subprocess.run(
            [compile_scan("compare", p), p, "near", p / "requests", p / "scores"],
            check=True,
        )
        data = (p / "sample").read_bytes()
        profiles = [profile(ROWS, data, term, i) for i, term in enumerate(self.forms)]
        rows = (p / "scores").read_text(encoding="ascii").splitlines()
        for (a, b), line in zip(pairs, rows, strict=True):
            u, v, s, _, *values = map(int, line.split())
            self.assertEqual((u, v, s), (a, b, strict(self.forms[a], self.forms[b])))
            score = dict(zip(RULES, values, strict=True))
            expected = direct(profiles[a], profiles[b])
            measured = tuple(
                score[key]
                for key in (
                    "loose",
                    "aligned",
                    "straddle",
                    "adjacent",
                    "one_side",
                    "order",
                    "mirror",
                )
            )
            self.assertEqual(expected, measured, (self.forms[a], self.forms[b]))

    def test_positions_transfer(self) -> None:
        """Require novelty for a word, or for the second word after a known first."""
        p, k = self.folder, self.index
        rows = [(k[x], k["Canyon"]) for x in ("Bridge", "Name of Lake", "Ivy Harbor")]
        rows.append((k["Canyon"], k["Name of Lake"]))
        (p / "donors").write_text(
            "".join(f"{x} {y}\n" for x, y in rows), encoding="ascii"
        )
        subprocess.run([compile_scan("placement/write", p), p, p], check=True)
        proposals = read(p)
        bridge, first, known, tie = (proposals[r] for r in rows)
        self.assertEqual((bridge.fresh.votes, bridge.bridge.votes), (0, 2))
        self.assertEqual((first.fresh.votes, first.bridge.votes), (2, 0))
        self.assertEqual((known.fresh.votes, known.bridge.votes), (0, 0))
        self.assertEqual((tie.fresh.row, tie.fresh.ties), (9, 2))
        audit(p, p)
        self.assertEqual(
            variants(proposed(proposals), p),
            {bridge.bridge.sequence(k["Bridge"], 2): 11},
        )
        tasks = requests(proposals)
        words = word_ids(tasks, p)
        count(
            tasks,
            self.forms,
            words,
            [
                (1, 0, ["Bridge", "to"]),
                (1, 1, ["school", "Name", "of", "Lake", "to", "Marsh"]),
                (1, 2, ["Name", "of", "Lake", "to", "school"]),
                (
                    2,
                    3,
                    ["Name", "of", "Lake", "to", "school", "Bridge", "to", "school"],
                ),
                (3, 4, ["name", "of", "Lake", "to", "school"]),
            ],
        )
        observed = tasks[first.fresh.sequence(k["Name of Lake"], 1)]
        self.assertEqual((observed.tokens, observed.pages), (3, 2))
        observed = tasks[first.fresh.sequence(k["Name of Lake"], 2)]
        self.assertEqual((observed.tokens, observed.pages), (2, 2))
        observed = tasks[bridge.bridge.sequence(k["Bridge"], 2)]
        self.assertEqual((observed.tokens, observed.pages), (1, 1))
        self.assertEqual((observed.row, observed.offset), (3, 5))

    def test_joint_exposure(self) -> None:
        """Count whole pages and same-paragraph use, including separate paragraphs."""
        p, k = self.folder, self.index
        pairs = list(combinations(range(len(self.forms)), 2))
        (p / "dev.pairs").write_text(
            "".join(f"{x} {y}\n" for x, y in pairs), encoding="ascii"
        )
        collect(p, p, "dev")
        counts = cooccurrence("dev", p)
        self.assertEqual(counts[pair(k["Bridge"], k["Marsh"])][:2], (2, 2))
        self.assertEqual(counts[pair(k["Bridge"], k["Marsh"])][-2:], (3, 3))
        self.assertEqual(counts[pair(k["Ivy Harbor"], k["Canyon"])][:2], (1, 1))
        self.assertEqual(counts[pair(k["Bridge"], k["Canyon"])][:2], (1, 0))
        joint = counts[pair(k["Bridge"], k["Canyon"])]
        self.assertEqual(joint.lower if k["Bridge"] < k["Canyon"] else joint.higher, 2)

    def test_combinations(self) -> None:
        """Reconstruct seen left and right positions in a new combination."""
        p = self.folder
        x, y, r, z = (self.index[t] for t in ("Atlas", "Orion", "Forest", "Ocean"))
        (p / "assignment").write_text(
            f"{x} {y} {r} {z} -1 1\n{r} {z} {x} {y} -1 1\n", encoding="ascii"
        )
        (p / "placement").write_text(
            "".join(f"{a} {b} 1\n" for a in (x, r) for b in (y, z)), encoding="ascii"
        )
        subprocess.run([compile_scan("construction/complete", p), p, p], check=True)
        names = (p / "words").read_text(encoding="utf-8").splitlines()
        rows = (p / "completions").read_text(encoding="ascii").splitlines()
        self.assertEqual(len(rows), 4)
        for line in rows:
            u, origin, options, *words = map(int, line.split())
            expected = "west" if names[origin] == "blue" else "east"
            self.assertEqual((options, names[words[0]]), (1, expected))
            self.assertEqual(names[words[2 if u == x else 5]], expected)
            self.assertEqual(words[5 if u == x else 2], 0)
            self.assertEqual(words[3], 0)

    def test_layout(self) -> None:
        """Choose by distinct equalities, then apply the positions to unrelated Masses."""
        p, k = self.folder, self.index
        layout = p / "layout"
        observe(p, p, layout)
        common = select(layout)
        self.assertEqual((common.equalities, common.pages), (2, 4))
        transfer(p, p, layout)
        result = {
            (row.unit, row.level, row.method, row.role): row.choice
            for row in predictions(self.forms, layout)
        }
        for rule in ("position", "literal", "spelling"):
            self.assertEqual(result[(k["Aster Point"], 0, rule, 0)].partner, k["AP"])
        self.assertNotIn((k["Aster Point"], 0, "transfer", 0), result)
        self.assertEqual(result[(k["Grove"], 1, "transfer", 0)].partner, k["Maple"])
        self.assertEqual(result[(k["Grove"], 1, "reverse", 0)].partner, k["Birch"])
        self.assertEqual(result[(k["Grove"], 1, "opening", 0)].ties, 2)

    def test_restricted_positions(self) -> None:
        """Preserve every pair score when no sampled positions are removed."""
        p = self.folder
        group = tuple(
            sorted(
                self.index[word] for word in ("Ivy Harbor", "Canyon", "Marsh", "Cliffs")
            )
        )
        with (p / "sets").open("w", encoding="ascii") as out:
            print(4, *(x for u in group for x in (u, 0)), file=out)
        subprocess.run(
            [compile_scan("isolation/inspect", p), p, p / "sets", p / "filtered", "2"],
            check=True,
        )
        responses = answers(p / "filtered")[group]
        data = (p / "sample").read_bytes()
        for x, y in combinations(group, 2):
            a = profile(ROWS, data, self.forms[x], x)
            b = profile(ROWS, data, self.forms[y], y)
            loose, aligned, *_, mirror = direct(a, b)
            result = responses[(x, y)]
            self.assertEqual(result[:3], (aligned, loose, mirror))
            self.assertEqual(result[:3], result[3:6])
            self.assertEqual(result[:9], result[9:])


class References(unittest.TestCase):
    """Exercise label handling independently of the search implementation."""

    def test_prior(self) -> None:
        """Earlier labels may exist without making a checkable pair."""
        labels = {0: Identity(1, {10}), 1: Identity(1, {11})}
        prior = {0: Identity(2, {20}), 1: Identity(2, {20})}
        self.assertEqual(
            list(prior_evidence(0, 1, labels, prior, {2})),
            ["first_check", "new_targets"],
        )
        prior[0].pages.add(21)
        self.assertEqual(
            list(prior_evidence(0, 1, labels, prior, {1, 2})), ["rechecked", "changed"]
        )
        self.assertEqual(list(prior_evidence(0, 1, labels, labels, {1})), ["rechecked"])

    def test_symmetry(self) -> None:
        """Cancel option popularity and reverse the sign when both assignments swap."""
        a, b, c, d = (5, 2), (1, 4), (0, 2), (3, 4)
        self.assertEqual(differences([a, b]), (4, -2))
        self.assertEqual(differences([a, b, c, d]), (7, 0))
        self.assertEqual(differences([b, a, d, c]), (-7, 0))
        self.assertEqual(differences([c, d, a, b]), (-7, 0))

    def test_erase(self) -> None:
        """Erase joint pages regardless of which of the three spellings is the anchor."""
        joint = {
            (1, 3): Shared(1, 0, 1, 0, 1, 2),
            (1, 4): Shared(1, 0, 1, 0, 4, 8),
            (3, 4): Shared(1, 0, 1, 0, 16, 32),
        }
        self.assertEqual(masks((1, 3, 4), joint), {1: 5, 3: 18, 4: 40})

    def test_exchanged_roles(self) -> None:
        """Require two textual orders and at least two supporting pages."""
        self.assertFalse(Offer(1, 1, 0, 42, -1).separate())
        self.assertFalse(Offer(1, 1, 1, 42, 42).separate())
        self.assertTrue(Offer(1, 1, 1, 42, 43).separate())
        self.assertTrue(Offer(1, 2, 1, 42, 42).separate())
        names = {b"Point": 1, b"Aster Point": 2, b"AP": 3, b"Bee": 4}
        line = b"Aster Point ( AP ) and Bee ( Point )\n"
        self.assertEqual(
            list(observed(line, b" ( ", b" ) ", names)), [([1, 2], 3), ([4], 1)]
        )

    def test_mobility_transfer(self) -> None:
        """Check matched swaps, ties, missing words and unseen movement."""
        places = {
            0: [("a", "house")],
            1: [("a", "house")],
            2: [("b", "stone")],
            3: [("b", "stone")],
        }
        result = crossed((0, 1, 2, 3), places, places, set())
        self.assertEqual(
            result["partner"], [1, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
        )
        self.assertEqual(
            result["swapped"], [0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1]
        )
        donor = Positions([("a", "tree"), ("a", "dog")])
        self.assertEqual(
            donor.answers(Positions(places[0]), ("a", "tree")),
            (True, False, True, True, False, False),
        )
        self.assertEqual(donor.answers(Positions(places[0]), ("", "")), (False,) * 6)
        self.assertEqual(
            list(cleaned([("STONE", "tree"), ("dog", ",")], {"stone"})),
            [("", "tree"), ("dog", "")],
        )

    def test_contrasts(self) -> None:
        """Preserve only unanimous targets and independent sources."""
        forms = [
            Term(w, 128, 128)
            for w in (
                "First",
                "Second",
                "One",
                "Two",
                "False",
                "Lost",
                "Here",
                "First Name",
            )
        ]
        rows = [
            Mention(0, 10, 100, 0, 1, 2),
            Mention(1, 20, 100, 0, 3, 4),
            Mention(2, 10, 101, 1, 2, 3),
            Mention(3, 20, 102, 2, 1, 2),
            Mention(4, 10, 103, 3, 1, 2),
            Mention(4, 20, 104, 4, 1, 2),
            Mention(5, -1, 105, 5, 1, 2),
            Mention(6, 20, 100, 6, 1, 2),
            Mention(7, 10, 107, 7, 1, 3),
        ]
        labels = unanimous(rows)
        self.assertEqual(set(unanimous(rows, {2, 3})), {0, 1, 2, 6, 7})
        self.assertEqual(set(labels), {0, 1, 2, 3, 6, 7})
        self.assertEqual(
            set(choices(forms, labels, rows)),
            {Choice(0, 1, 2, -1), Choice(1, 0, 3, -1), Choice(0, 1, 2, 3)},
        )

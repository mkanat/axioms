# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Known answers and tampering checks on invented rows. No study module supplies expected results."""

from __future__ import annotations

import json
import unittest
from contextlib import contextmanager
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.checks.reading.replay.ballots import verify_votes
from ai.training.descriptions.checks.reading.replay.contrast import contrasts
from ai.training.descriptions.checks.reading.replay.delivery import verify_delivery
from ai.training.descriptions.checks.reading.replay.paired_delivery import paired_cards
from ai.training.descriptions.checks.reading.replay.paired_results import (
    lexical_coverage,
    verify_paired,
)
from ai.training.descriptions.checks.reading.replay.records import Folders
from ai.training.descriptions.checks.reading.replay.results import (
    clear_prompts,
    verify_results,
)
from ai.training.descriptions.checks.reading.replay.sample import (
    EXPOSURE,
    WRITERS,
    Case,
    Source,
    load,
    select,
    selected_novel,
)

if TYPE_CHECKING:
    from collections.abc import Generator

    from ai.training.descriptions.checks.reading.replay.sample import Sample


@contextmanager
def _scratch() -> Generator[Path, None, None]:
    root = Path("tmp/symbols/descriptions/checks/reading/replay")
    root.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=root) as directory:
        yield Path(directory)


def _put(base: Path, name: str, body: str) -> None:
    (base / name).write_text(body, encoding="utf-8")


def _star(page: int, adjective: str, qid: str = "-") -> Source:
    return Source(
        page,
        qid,
        f"A {adjective} star",
        adjective.casefold() + " star",
        {},
        missing=False,
        novel=False,
    )


class Selection(unittest.TestCase):
    """Test matching, exposure, abstentions and the effect of deduplication."""

    def test_clear(self) -> None:
        """Use the first paragraph's full and 32-position marks, ignoring later paragraphs."""
        with _scratch() as root:
            base = root / "descriptions"
            base.mkdir()
            (root / "links").mkdir()
            (root / "prose/overlap").mkdir(parents=True)
            rows = [_star(i, str(i)) for i in range(10, 15)]
            rows[2] = rows[2]._replace(prompt="blue " * 32 + "star")
            for i in (3, 4):
                rows[i] = rows[i]._replace(prompt="", reference="")
            _put(
                base,
                "dev.clean.meta",
                "10\t2\t-\tpresent\n11\t2\t-\tpresent\n12\t2\t-\tpresent\n13\t2\t-\theld\n14\t2\t-\tnull\n",
            )
            pages = "".join(
                f"{10 + i}\t2\t0\t{i}\t{a}\t{b}\tpage\n"
                for i, (a, b) in enumerate(((0, 2), (2, 3), (3, 4), (4, 5), (5, 5)))
            )
            _put(root, "links/dev.pages", pages)
            flags = root / "prose/overlap/dev.rows"
            marks = pack("<10I", 0, 0, 42, 0, 8, 0, 0, 23, 0, 0)
            flags.write_bytes(marks)
            self.assertEqual(clear_prompts(base, "dev", rows), {0})
            flags.write_bytes(marks[:-1])
            with self.assertRaisesRegex(ValueError, "length"):
                clear_prompts(base, "dev", rows)
            flags.write_bytes(marks)
            _put(root, "links/dev.pages", pages.replace("10\t2", "10\t8"))
            with self.assertRaisesRegex(ValueError, "revision"):
                clear_prompts(base, "dev", rows)

    def test_selected_novel(self) -> None:
        """The selected writer's exposure can differ from the draw's repeated writer."""
        with _scratch() as base:
            (base / "checks").mkdir()
            rows = [_star(i, str(i))._replace(novel=i > 0) for i in range(6)]
            for i, row in enumerate(rows):
                row.outputs["selected"] = ("end", f"unlisted phrase{i}")
                row.outputs["repeated"] = ("end", "0 star")
            rows[1].outputs["selected"] = ("limit", "other phrase")
            rows[2].outputs["selected"] = ("end", "word")
            rows[3].outputs["selected"] = ("end", "3 star")
            ledger = (
                EXPOSURE
                + "\n"
                + "".join(
                    f"{i}\t0\t0\t{int(i == 4)}\t{int(i == 5)}\t{int(i == 3)}\t0\t0\t0\t1\n"
                    for i in range(6)
                )
            )
            _put(base, "checks/dev.selected.exposure.tsv", ledger)
            cohort = {
                i: Case(row, "ordinary", row.outputs, -1) for i, row in enumerate(rows)
            }
            self.assertEqual(selected_novel(base, "dev", cohort), {0})
            rows[0].outputs["selected"] = ("end", "0 star")
            with self.assertRaisesRegex(ValueError, "exposure"):
                selected_novel(base, "dev", cohort)
            cohort[0] = cohort[0]._replace(cohort="novel")
            self.assertEqual(selected_novel(base, "dev", cohort), set())

    def test_exposure(self) -> None:
        """A phrase seen in prose or visible here cannot count as novel."""
        with _scratch() as base:
            (base / "checks").mkdir()
            (base / "write").mkdir()
            (base / "meaning").mkdir()
            _put(base, "dev.clean.meta", "1\t4\tQ1\tcleaned\n2\t7\t-\tnull\n")
            _put(base, "dev.first.txt", "A red star shines\nBlue star\n")
            _put(base, "dev.clean.txt", "A red star\n\n")
            _put(
                base,
                "checks/dev.repeated.exposure.tsv",
                EXPOSURE
                + "\n0\t0\t0\t0\t0\t0\t0\t0\t0\t1\n1\t0\t0\t0\t7\t0\t0\t0\t0\t0\n",
            )
            for role, folder in WRITERS.items():
                _put(
                    base,
                    f"{folder}/dev.{role}.blank.tsv",
                    "0\t0\tend\tSmall STAR\n1\t0\tend\tred star\n",
                )
            a, b = load(base, "dev")
            self.assertTrue(a.novel)
            self.assertTrue(b.missing)
            self.assertFalse(b.novel)
            _put(
                base,
                "write/dev.repeated.blank.tsv",
                "0\t0\tend\tRed STAR\n1\t0\tend\tred star\n",
            )
            with self.assertRaisesRegex(ValueError, "exposure"):
                load(base, "dev")

    def test_swap(self) -> None:
        """Exclude the same entity, same prompt, nonletters and already visible words."""
        rows = [
            _star(10, "Red", "Q1"),
            _star(1, "Blue", "Q1"),
            _star(4, "Green")._replace(prompt="a RED star"),
            _star(9, "2019"),
            _star(5, "a"),
            _star(2, "Yellow"),
            _star(7, "White"),
        ]
        sample, counts = select(rows, "dev", (("ordinary", 1),))
        self.assertEqual(list(sample), [0])
        self.assertEqual(sample[0].swap, 2)
        self.assertEqual(sample[0].answers["swap"], ("end", "yellow star"))
        self.assertTrue(counts.endswith(b"ordinary\t1\t7\t7\t1\n"))

    def test_ballot(self) -> None:
        """Two changed intervals, earlier tie resolution and narrower votes."""
        inputs = _star(10, "Red")._replace(prompt="Red giant shines over North")
        answers = {
            "repeated": ("end", "red giant over north"),
            "shared": ("end", "white over old city"),
            "donor": ("end", "blue over new town"),
        }
        case = {0: Case(inputs, "changes", answers, -1)}
        with _scratch() as base:
            (base / "write").mkdir()
            _put(
                base,
                "train.clean.txt",
                "blue over New Town\nwhite over Old City\nwhite over Old City\nnight sky\n",
            )
            moves = "\t0\t0\t0\t2\t1\t1\t3\t4\t3\t2\t1\t2\t3\t1\n"
            _put(
                base,
                "write/dev.evidence.tsv",
                f"0\t0\t0\t0\t4\t2\t1\t2{moves}"
                f"0\t1\t0\t0\t4\t2\t1\t2{moves}"
                "0\t2\t0\t0\t4\t2\t0\t0\n0\t3\t0\t0\t3\t3\t0\t0\n",
            )
            self.assertEqual(
                verify_votes(base, "dev", case),
                {0: "several,unequal,reverse,supported"},
            )
            answers["donor"] = answers["shared"]
            with self.assertRaisesRegex(ValueError, "Winning"):
                verify_votes(base, "dev", case)


POOLS = b"cohort\trequested\teligible\tavailable\tenrolled\nmissing\t2\t2\t2\t2\n"
TAGS = {0: "no_site", 1: "no_site"}


def _seal(base: Path, readers: int = 2, last: str = "pools.tsv") -> None:
    names = (*(f"p{i}.jsonl" for i in range(readers)), "private.tsv", last)
    digest = "".join(
        f"{sha256((base / name).read_bytes()).hexdigest()}  {name}\n" for name in names
    )
    _put(base, "packets.sha256", digest)


def _packet(base: Path) -> Sample:
    case = _star(4, "Red")._replace(reference="", missing=True)
    empty = _star(7, "Green")._replace(reference="", missing=True)
    (base / "pools.tsv").write_bytes(POOLS)
    private = "ticket\treader\tordinal\tpage\tcohort\texchange_page\ttags\troles\n"
    for j, ticket in enumerate(("1dbe6de7cfe7", "72fd8a73c8c6")):
        _put(base, f"p{j}.jsonl", f'["{ticket}", "A Red star", "red star"]\n')
        private += f"{ticket}\t{j}\t0\t4\tmissing\t-1\tno_site\talpha.end,beta.limit\n"
        _put(base, f"r{j}.tsv", f"{ticket}\t1\t2\t2\n")
    _put(base, "private.tsv", private)
    _seal(base)
    return {
        0: Case(
            case,
            "missing",
            {"alpha": ("end", "red star"), "beta": ("limit", "red star")},
            -1,
        ),
        1: Case(empty, "missing", {"alpha": ("pass", ""), "beta": ("end", "")}, -1),
    }


def _reports(base: Path) -> Folders:
    archive = base / "results"
    archive.mkdir()
    for f in ("packets.sha256", "pools.tsv"):
        (archive / f).write_bytes((base / f).read_bytes())
    texts = {
        "ratings": "reader ticket form subject evidence\n0 1dbe6de7cfe7 1 2 2\n1 72fd8a73c8c6 1 2 2\n",
        "readers": "reader n form subject evidence conflict positive\n0 1 1 1 1 0 1\n1 1 1 1 1 0 1\n",
        "agreement": "panel shown form subject evidence both_positive one_positive both_negative all opposite_evidence\n"
        "missing 1 1 1 1 1 0 0 1 0\n",
        "methods": "panel role pages complete pass limit empty_end shown exact exact_strict strict one_yes form subject evidence weak other unsupported conflict both_conflict\n"
        "missing alpha 2 1 1 0 0 1 0 0 1 0 1 1 1 0 0 0 0 0\n"
        "missing beta 2 0 0 1 1 1 0 0 0 0 1 1 1 0 0 0 0 0\n",
        "pairs": "panel left right pages same_text both_yes left_only right_only both_no net net_omit_min net_omit_max left_lenient right_lenient\n"
        "missing alpha beta 2 2 0 1 0 1 1 0 0 1 0\n",
    }
    for file, text in texts.items():
        _put(archive, f"{file}.tsv", text.replace(" ", "\t"))
    return Folders(base, archive)


class Archive(unittest.TestCase):
    """A pass and an empty End on one article and a shared display on another."""

    def test_resealed(self) -> None:
        """A valid new manifest cannot hide an extra field or an incorrect role."""
        with _scratch() as base:
            sample = _packet(base)
            raw = (base / "p0.jsonl").read_bytes()
            (base / "p0.jsonl").write_bytes(raw.replace(b"]", b', "alpha"]'))
            _seal(base)
            with self.assertRaises(ValueError):
                verify_delivery(base, "dev", sample, TAGS, POOLS)
            (base / "p0.jsonl").write_bytes(raw)
            key = base / "private.tsv"
            key.write_bytes(key.read_bytes().replace(b"beta.limit", b"beta.end"))
            _seal(base)
            with self.assertRaisesRegex(ValueError, "Key differs"):
                verify_delivery(base, "dev", sample, TAGS, POOLS)

    def test_reports(self) -> None:
        """Full marks count once for agreement. A cutoff still fails the primary outcome."""
        with _scratch() as base:
            sample = _packet(base)
            cards = verify_delivery(base, "dev", sample, TAGS, POOLS)
            folders = _reports(base)
            verify_results(folders, sample, TAGS, cards, raw=True)
            for name in ("ratings", "methods", "agreement", "pairs", "readers"):
                path = folders.archive / (name + ".tsv")
                content = path.read_bytes()
                path.write_bytes(content[:-2] + b"9\n")
                with self.assertRaises(ValueError):
                    verify_results(folders, sample, TAGS, cards, raw=False)
                path.write_bytes(content)
            _put(base, "r1.tsv", "72fd8a73c8c6\t0\t2\t2\n")
            with self.assertRaisesRegex(ValueError, "sheet"):
                verify_results(folders, sample, TAGS, cards, raw=True)


PAIR_HEADER = "pair\tpanel\ta\tb\ti\tj\tleft\tright\tslot\n"
IDENTITY_ROLES = (
    "publisher",
    "shared",
    "donor",
    "repeated",
    "selected",
    "selected_raw",
    "meaning",
    "meaning_raw",
)
TICKETS = (
    ("9eb8cbb6703c", 0, 0, "12200"),
    ("ac6269de3255", 1, 0, "10022"),
    ("a5764949ac4e", 0, 1, "10022"),
    ("5ef27126d242", 1, 2, "12222"),
    ("6f644d687cc7", 0, 2, "12222"),
    ("22bb5c380c79", 1, 1, "12200"),
)


def _tools() -> list[Source]:
    rows = []
    for i, word in enumerate(("Amber", "Blue", "Gold", "Jade")):
        text = f"Item{i} is a tool from {word} ."
        label = "tool from blue" if i % 2 else "tool from amber"
        outputs = {
            "shared": ("end", "tool"),
            "donor": ("end", label),
            "repeated": ("end", label),
            "selected": ("pass", "") if i % 2 else ("limit", label),
            "selected_raw": ("end", "tool" if i % 2 else label),
            "meaning": ("end", label),
            "meaning_raw": ("end", "tool"),
        }
        rows.append(
            Source(i + 1, f"Q{i}", text, label, outputs, missing=False, novel=False)
        )
    return rows


def _identity_archive(base: Path, rows: list[Source]) -> Folders:
    archive = base / "results"
    archive.mkdir()
    _put(base, "pairs.tsv", PAIR_HEADER + "0\tadditional\t0\t1\t6\t6\t4\t2\t2\n")
    private = "code\treader\tpair\treverse\torigins\n"
    ratings = "reader\tticket\tform\ta_subject\ta_evidence\tb_subject\tb_evidence\n"
    readers = "reader n form first_only second_only both neither\n"
    origins = [
        "publisher.0.end,donor.0.end,repeated.0.end,selected.0.limit,selected_raw.0.end,meaning.0.end",
        "publisher.1.end,donor.1.end,repeated.1.end,meaning.1.end",
        "shared.0.end,shared.1.end,selected_raw.1.end,meaning_raw.0.end,meaning_raw.1.end",
    ]
    for j, (ticket, rev, index, code) in enumerate(TICKETS):
        text = rows[index].reference if index < 2 else "tool"
        card = [ticket, rows[rev].prompt, rows[1 - rev].prompt, text]
        _put(base, f"p{j}.jsonl", json.dumps(card) + "\n")
        private += f"{ticket}\t{j}\t0\t{rev}\t{origins[index]}\n"
        reading = ticket + "\t" + "\t".join(code) + "\n"
        _put(base, f"r{j}.tsv", reading)
        ratings += f"{j}\t{reading}"
        counts = {"12200": "1 0 0 0", "10022": "0 1 0 0", "12222": "0 0 1 0"}[code]
        readers += f"{j} 1 1 {counts}\n"
    _put(base, "private.tsv", private)
    _seal(base, 6, "pairs.tsv")
    _put(
        archive, "packets.sha256", (base / "packets.sha256").read_text(encoding="utf-8")
    )
    _put(archive, "ratings.tsv", ratings)
    _put(archive, "readers.tsv", readers.replace(" ", "\t"))
    _expected(archive)
    return Folders(base, archive)


def _expected(archive: Path) -> None:
    header = "pairs both left_only right_only none net omit_min omit_max\n"
    no_pairs = "0 0 0 0 0 0 0 0\n"
    groups = ("all", "same_labels", "same_widths", "both")
    files = {
        "frames": "subset role "
        + header
        + "".join(
            f"{g} {role} {no_pairs}" for g, role in product(groups, IDENTITY_ROLES)
        ),
        "pools": "panel requested pairs min_span max_span span_sum\nvisible 64 0 0 0 0\nabsent 64 0 0 0 0\nadditional 64 1 6 6 6\n",
        "agreement": "panel displays form both_subject both_evidence both_acceptance opposite agree_distinguish all\nadditional 3 3 3 3 3 0 2 3\n",
        "directions": "panel role articles complete blank cut own own_only own_other_one own_other_both own_one opposite_only lexical\n",
        "pairs": "panel role pairs complete same_text both_exact neither_text both_own both_own_only exact_and_own_only neither_and_own_only lexical readers_only lexical_only zero_positive one_positive zero_positive_success one_positive_success both_tied tied_success tied_neither tied_neither_success\n",
        "comparisons": "panel left right " + header,
    }
    for role in IDENTITY_ROLES:
        directions, pairs = {
            "selected": ("2 0 1 1 0 0 0 0 0 0 0", "1 0 0 0 0 0 0 0 0 0 0 0"),
            "selected_raw": ("2 2 0 0 2 1 0 1 0 0 1", "1 1 0 0 0 1 0 0 0 0 0 0"),
            "shared": ("2 2 0 0 2 0 0 2 0 0 0", "1 1 1 0 1 1 0 0 0 0 0 0"),
        }.get(
            "shared" if role == "meaning_raw" else role,
            ("2 2 0 0 2 2 0 0 0 0 2", "1 1 0 1 0 1 1 1 0 1 0 0"),
        )
        files["directions"] += f"additional {role} {directions}\n"
        extra = {
            "shared": "1 0 0 0 1 0 1 0",
            "meaning_raw": "1 0 0 0 1 0 1 0",
            "selected_raw": "0 1 0 0 0 0 0 0",
        }.get(role, "0 0 0 0 0 0 0 0")
        files["pairs"] += f"additional {role} {pairs} {extra}\n"
    wins = {"publisher", "donor", "repeated", "meaning"}
    for a, b in combinations(IDENTITY_ROLES, 2):
        cells = {
            (True, True): "1 0 0 0 0",
            (True, False): "0 1 0 0 1",
            (False, True): "0 0 1 0 -1",
            (False, False): "0 0 0 1 0",
        }
        files["comparisons"] += (
            f"additional {a} {b} 1 {cells[(a in wins, b in wins)]} 0 0\n"
        )
    for name, text in files.items():
        _put(archive, name + ".tsv", text.replace(" ", "\t"))


class Identity(unittest.TestCase):
    """Interpret the same answer against two subjects before restoring its authorship."""

    def test_lexical_coverage(self) -> None:
        """Separate ties on both subjects, contrary evidence and a single useful cue."""
        margins = {
            0: (0, 0),
            1: (0, 0),
            2: (0, 0),
            3: (-1, 0),
            4: (-1, -2),
            5: (0, 1),
            6: (1, -1),
            7: (1, 2),
        }
        self.assertEqual(
            lexical_coverage(margins, {0, 1, 4, 5, 7}, {1, 2, 3, 4, 5, 6, 7}),
            (5, 2, 3, 1, 3, 2, 2, 1),
        )

    def test_frame(self) -> None:
        """The control donor and its other appearances remain reserved."""
        with _scratch() as base:
            rows = _tools()
            path = base / "pairs.tsv"
            _put(
                base,
                path.name,
                PAIR_HEADER
                + "0\tvisible\t0\t1\t6\t6\t4\t2\t2\n1\tabsent\t2\t3\t6\t6\t4\t2\t2\n",
            )
            visible, absent = contrasts(path, "dev", rows, {})
            self.assertEqual(visible.margin("tool tool from amber"), 1)
            self.assertEqual(absent.margin("tool from amber"), 0)
            self.assertEqual(absent.margin("tool from jade"), -1)
            rows.extend([_star(80, "Green"), _star(81, "Gold", rows[3].qid)])
            main = {4: Case(rows[4], "ordinary", {}, 81)}
            with self.assertRaisesRegex(ValueError, "Reserved"):
                contrasts(path, "dev", rows, main)
            rows[2] = rows[2]._replace(prompt=rows[2].prompt + " Blue")
            with self.assertRaisesRegex(ValueError, "visible"):
                contrasts(path, "dev", rows[:4], {})

    def test_maximal(self) -> None:
        """The chosen words have a stronger alignment later in both paragraphs."""
        rows = _tools()
        for i in range(2):
            name = f"Item{i}"
            place = rows[i].reference.split()[-1]
            text = (
                f"{name} once was a tool from {place} . {name} a b c d e f {place} g h"
            )
            rows[i] = rows[i]._replace(prompt=text)
        with _scratch() as base:
            _put(
                base, "pairs.tsv", PAIR_HEADER + "0\tadditional\t0\t1\t7\t7\t5\t1\t2\n"
            )
            with self.assertRaisesRegex(ValueError, "Weak additional"):
                contrasts(base / "pairs.tsv", "dev", rows, {})

    def test_reports(self) -> None:
        """Opposite orders agree after alignment. Generic approvals identify neither subject."""
        with _scratch() as base:
            rows = _tools()
            folders = _identity_archive(base, rows)
            cases = contrasts(base / "pairs.tsv", "dev", rows, {})
            cards = paired_cards(base, "dev", cases)
            verify_paired(folders, cases, cards, raw=True)
            for name in (
                "directions",
                "pairs",
                "comparisons",
                "frames",
                "agreement",
                "readers",
                "pools",
            ):
                path = folders.archive / (name + ".tsv")
                content = path.read_bytes()
                path.write_bytes(content[:-2] + b"9\n")
                with self.assertRaises(ValueError):
                    verify_paired(folders, cases, cards, raw=False)
                path.write_bytes(content)
            _put(
                base,
                "p1.jsonl",
                json.dumps(
                    [TICKETS[1][0], rows[0].prompt, rows[1].prompt, rows[0].reference]
                )
                + "\n",
            )
            _seal(base, 6, "pairs.tsv")
            with self.assertRaisesRegex(ValueError, "orientation"):
                paired_cards(base, "dev", cases)

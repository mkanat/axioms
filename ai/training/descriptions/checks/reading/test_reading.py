# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Small complete trial. No corpus, trained data or online services required."""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory

from ai.training.descriptions.checks.reading.__main__ import Study
from ai.training.descriptions.checks.reading.draw import draw, eligible, exchange, masks
from ai.training.descriptions.checks.reading.inputs import (
    HEADER,
    Article,
    Proposal,
    Role,
    answer,
    fingerprint,
    read,
    selected_novel,
    sources,
    unfamiliar,
)
from ai.training.descriptions.checks.reading.judgments import (
    Judgment,
    collect,
    combine,
    parse,
    recover,
)
from ai.training.descriptions.checks.reading.packets import MAX_CARDS, assign, verify
from ai.training.descriptions.checks.reading.score import (
    agreement,
    compare,
    count,
    panels,
)
from ai.training.descriptions.checks.reading.trace import Site, check
from ai.training.descriptions.checks.reading.validate import response


def article(i: int) -> Article:
    """Use an actual repeated token, two spelling variants and a missing answer."""
    methods = {
        "shared": Proposal("end", "town in sora"),
        "donor": Proposal("end", "town in sora"),
        "repeated": Proposal("end", "village in sora"),
        "selected": Proposal("end", "village in sora"),
        "selected_raw": Proposal("end", "town in sora"),
        "meaning": Proposal("end", "village in sora"),
        "meaning_raw": Proposal("end", "town in sora"),
        "limit": Proposal("limit", "village in sora"),
        "pass": Proposal("pass", ""),
        "end": Proposal("end", ""),
    }
    return Article(
        i,
        i + 20,
        f"Q{i}",
        f"Yal {i} is a village near the lake in Sora .",
        "village in sora",
        methods,
        novel=True,
    )


def setup_files(base: Path) -> None:
    """Exercise complete and blank rows under the clean status schema."""
    files = {
        "dev.first.txt": "A village in Sora .\nOther text .\n\nA city .\n",
        "dev.clean.txt": "Village in Sora\n\n\n\n",
        "dev.clean.meta": "1\t80\tQ7\tcleaned\n2\t7\t-\tnull\n3\t50\tQ9\theld\n4\t7\t-\tremoved\n",
        "checks/dev.repeated.exposure.tsv": "\t".join(HEADER)
        + "\n"
        + "0\t0\t0\t4\t8\t1\t2\t12\t0\t1\n"
        + "".join(f"{i}\t0\t0\t0\t0\t0\t0\t0\t0\t0\n" for i in (1, 2, 3)),
        "write/dev.repeated.blank.tsv": "0\t0\tend\tVILLAGE in Sora\n1\t0\tpass\t\n2\t0\tend\t\n3\t0\tend\tcity park\n",
    }
    for name, s in files.items():
        p = base / name
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_text(s, encoding="utf-8")


class Sources(unittest.TestCase):
    """A missing row differs from a removed label and from an immediate End."""

    def test_schema(self) -> None:
        """Must use the published split order and clean projection."""
        with TemporaryDirectory() as d:
            base = Path(d)
            setup_files(base)
            roles = (Role("repeated"),)
            a, b, c, e = read("dev", roles, base)
            self.assertEqual(a.methods["repeated"].text, a.label)
            self.assertFalse(a.novel)
            self.assertTrue(eligible(b, "missing"))
            self.assertFalse(eligible(c, "missing"))
            self.assertFalse(eligible(e, "missing"))
            self.assertFalse(eligible(e, "novel"))
            with (base / "dev.clean.txt").open("a", encoding="utf-8") as f:
                f.write("\n")
            with self.assertRaises(ValueError):
                list(read("dev", roles, base))

    def test_selected(self) -> None:
        """The secondary check reads only pages sampled earlier."""
        with TemporaryDirectory() as d:
            folder = Path(d)
            setup_files(folder)
            repeated = folder / "checks/dev.repeated.exposure.tsv"
            selected = folder / "checks/dev.selected.exposure.tsv"
            selected.write_bytes(repeated.read_bytes())
            rows = list(read("dev", (Role("repeated"),), folder))
            for a in rows:
                a.methods["selected"] = a.methods["repeated"]
            rows[3].methods["selected"] = Proposal("end", "new subject")
            self.assertEqual(selected_novel("dev", rows[:2], folder), set())
            self.assertEqual(selected_novel("dev", rows, folder), {3})
            with self.assertRaises(ValueError):
                selected_novel("dev", [article(10)], folder)

    def test_ledgers(self) -> None:
        """An altered blank status or stale exposure must not silently change results."""
        with TemporaryDirectory() as d:
            folder = Path(d)
            setup_files(folder)
            exposure = folder / "checks/dev.repeated.exposure.tsv"
            repeated = folder / "write/dev.repeated.blank.tsv"
            extra = folder / "write/dev.other.blank.tsv"
            extra.write_bytes(repeated.read_bytes())
            (folder / "write/dev.evidence.tsv").touch()
            exposure.with_suffix(".sha256").write_text(
                fingerprint(repeated) + fingerprint(exposure), encoding="utf-8"
            )
            roles = (Role("repeated"), Role("other"))
            digest = sources("dev", roles, folder)
            extra.write_bytes(extra.read_bytes().replace(b"pass", b"end"))
            self.assertNotEqual(sources("dev", roles, folder), digest)
            repeated.write_bytes(extra.read_bytes())
            with self.assertRaises(ValueError):
                sources("dev", roles, folder)

    def test_cut(self) -> None:
        """An answer cannot borrow a label prefix or a neighboring ordinal."""
        for line in (
            "1\t1\tend\tplace",
            "0\t0\tend\tvillage",
            "1\t0\tpass\tword",
            "1\t0\tend\ta  town",
        ):
            with self.assertRaises(ValueError):
                answer(line, 1)

    def test_novel(self) -> None:
        """Require actual absence, including the visible text and inner positions."""
        a = article(4)
        self.assertTrue(unfamiliar("4\t0\t0\t0\t0\t0\t0\t0\t0\t0", a))
        self.assertFalse(unfamiliar("4\t0\t0\t0\t9\t0\t0\t0\t0\t0", a))
        self.assertFalse(unfamiliar("4\t0\t0\t15\t0\t0\t0\t0\t0\t0", a))
        with self.assertRaises(ValueError):
            unfamiliar("4\t0\t4\t0\t0\t0\t0\t0\t0\t0", a)
        with self.assertRaises(ValueError):
            unfamiliar(
                "4\t0\t0\t0\t0\t0\t0\t0\t0\t0", a._replace(text="village in Sora")
            )


class Selection(unittest.TestCase):
    """Hash-ranked selection precedes exchange and reader allocation."""

    def test_exhaust(self) -> None:
        """Duplicate subjects, contexts and depleted pools cannot pad the sample."""
        a, b, c, d, e = map(article, range(5))
        rows = [a, b, c._replace(text=a.text.lower()), d._replace(qid=b.qid), e]
        plan = (("ordinary", 2), ("changes", 2), ("novel", 2))
        panels, s, _ = draw("dev", rows, plan)
        self.assertEqual([x.enrolled for x in s], [2, 1, 0])
        self.assertEqual(len({p.article.key() for p in panels}), 3)
        self.assertEqual(len({p.article.text.casefold() for p in panels}), 3)
        self.assertEqual(draw("dev", list(reversed(rows)), plan)[0], panels)

    def test_meaning(self) -> None:
        """Include passes overall and require two completed answers for differences."""
        one, two, three, four = map(article, range(4))
        one.methods["meaning"] = Proposal("pass", "")
        two.methods["meaning_raw"] = Proposal("limit", "town in sora")
        three.methods["meaning"] = Proposal("end", "town in sora")
        self.assertEqual(
            [eligible(x, "meaning") for x in (one, two, three, four)],
            [False, False, False, True],
        )
        four = four._replace(label="hamlet in sora")
        ordinary, _, _ = draw("dev", [one, two, three], (("ordinary", 3),))
        changes, _, _ = draw("dev", [four], (("meaning", 1),))
        sample = ordinary + changes
        groups = assign("dev", sample)
        answers = {t.key: Judgment(1, 2, 2) for g in groups for t in g}
        strata = dict(panels(combine(sample, groups, answers)))
        self.assertEqual(len(strata["ordinary"]), 3)
        self.assertEqual(len(strata["ordinary_meaning_both"]), 1)
        self.assertEqual(len(strata["meaning_neither_exact"]), 1)

    def test_control(self) -> None:
        """Change one alphabetic token with the others held in their positions."""
        a, b = article(1), article(2)
        pages, _, used = draw("dev", [a], (("ordinary", 1),))
        candidates = [
            b._replace(label="village in terry"),
            article(3)._replace(label="village in 2"),
            article(4)._replace(label="village in lake"),
            article(5)._replace(label="town of terry"),
        ]
        (p,) = exchange("dev", candidates, pages, used)
        self.assertEqual(p.donor, b.page)
        self.assertEqual(p.options["swap"].text, "village in terry")
        self.assertEqual(list(masks("sora")), [])
        self.assertEqual(list(masks("a 2")), [(("", "2"), "a")])


def rehearsal(n: int = 9) -> Study:
    """Two distinct readings per option irrespective of the number of aliases."""
    pages, pools, _ = draw("dev", [article(i) for i in range(n)], (("ordinary", n),))
    groups = assign("dev", pages)
    return Study(pages, pools, groups)


class Allocation(unittest.TestCase):
    """Blind the source and prevent duplicated readings."""

    def test_balance(self) -> None:
        """Every reader sees one proposal per page without any method ID."""
        study = rehearsal(1000)
        verify(study.pages, study.groups)
        self.assertEqual(sum(map(len, study.groups)), 4000)
        for packet in study.groups:
            self.assertLessEqual(len(packet), MAX_CARDS)
            self.assertEqual(len({t.page for t in packet}), len(packet))
            for t in packet:
                self.assertEqual(json.loads(t.line()), [t.key, t.paragraph, t.proposal])
        self.assertEqual(assign("dev", list(reversed(study.pages))), study.groups)

    def test_corruption(self) -> None:
        """Missing or copied tickets make the comparison unusable."""
        study = rehearsal()
        t = study.groups[0][0]
        study.groups[1][0] = t
        with self.assertRaises(ValueError):
            verify(study.pages, study.groups)
        with self.assertRaises(ValueError):
            recover(study.groups, "reader\tticket\tform\tsubject\tevidence\n")
        for row in ("t\t1\t2\t3", "x\t1\t2\t2", "t\t1\t2\t0\t0"):
            with self.assertRaises(ValueError):
                parse("t", row)


class Results(unittest.TestCase):
    """One verdict per article even with parameter ties and abstentions."""

    def test_pairing(self) -> None:
        """Track novelty, unsupported assertions and explicit conflicts separately."""
        study = rehearsal()
        ratings = {
            t.key: Judgment(1, 2, 2 if t.proposal.startswith("village") else 0)
            for g in study.groups
            for t in g
        }
        trials = combine(study.pages, study.groups, ratings)
        c = compare(trials, "repeated", "shared", len(study.groups))
        self.assertEqual((c["left_only"], c["right_only"]), (9, 0))
        self.assertEqual(len(dict(panels(trials, {0, 3, 4}))["ordinary_clear"]), 3)
        self.assertEqual(dict(panels(trials, set()))["ordinary_clear"], [])
        a = agreement(trials)
        self.assertEqual((a["shown"], a["both_positive"], a["all"]), (18, 9, 18))
        for t in trials:
            for k in ("limit", "end", "pass", "shared"):
                self.assertFalse(t.options[k].strict())
            same = t.options["repeated"]
            self.assertEqual(same, t.options["selected"])
            self.assertTrue(same.strict())
            self.assertEqual(
                count(t.options["shared"], t.page.article.label)["both_conflict"], 1
            )

    def test_response(self) -> None:
        """Validate a packet without displaying readings or calculating agreement."""
        study = rehearsal()
        with TemporaryDirectory() as d:
            folder = Path(d)
            digest = study.manifest(folder, check=False)
            (folder / "packets.sha256").write_text(digest, encoding="utf-8")
            self.assertEqual(response(folder, 0, identity=False), "no response yet")
            path = folder / "r0.tsv"
            path.write_text("", encoding="utf-8")
            self.assertIn("received 0", response(folder, 0, identity=False))
            answers = "".join(f"{t.key}\t1\t2\t2\n" for t in study.groups[0])
            path.write_text(answers.replace("\t2", "\t3", 1), encoding="utf-8")
            self.assertEqual(response(folder, 0, identity=False), "invalid lines [1]")
            (folder / "repairs").mkdir()
            (folder / "repairs/r0.1.tsv").write_bytes(path.read_bytes())
            path.write_text(answers, encoding="utf-8")
            self.assertEqual(response(folder, 0, identity=False), "")
            self.assertIn("invalid lines", response(folder, 0, identity=True))
            path.write_text(answers.replace("\t2", "\t1"), encoding="utf-8")
            self.assertIn("changed during repair", response(folder, 0, identity=False))
            (folder / "p0.jsonl").write_text("", encoding="utf-8")
            with self.assertRaises(ValueError):
                response(folder, 0, identity=False)

    def test_archive(self) -> None:
        """Check all delivered materials, archived ratings and regenerated reports."""
        study = rehearsal()
        with TemporaryDirectory() as d:
            folder = Path(d)
            digest = study.manifest(folder, check=False)
            self.assertEqual(digest, study.manifest(folder, check=True))
            for j, group in enumerate(study.groups):
                path = folder / f"r{j}.tsv"
                path.write_text(
                    "".join(f"{t.key}\t1\t2\t2\n" for t in group), encoding="utf-8"
                )
            s = collect(study.groups, folder)
            self.assertEqual(study.score(s), rehearsal().score(s))
            with self.assertRaises(ValueError):
                study.score(s.replace("0\t", "X\t", 1))
            (folder / "p0.jsonl").write_bytes(b"changed")
            with self.assertRaises(ValueError):
                study.manifest(folder, check=True)
            with self.assertRaises(ValueError):
                study.manifest(folder, check=False)


class Movement(unittest.TestCase):
    """Replay both unequal-width changes and winning page support."""

    def test_unequal(self) -> None:
        """Both ends count as agreements. Replace from the right to keep offsets stable."""
        t = Site.parse(b"3 9 2 1 6 0 1 2 0 0 0 2 1 1 6 8 7 2 1 2 6 1")
        paragraphs = (
            "yellow yarrow grows near the quiet town of Ervi",
            "heather grows near the quiet town of New Arl",
            "heather from New Arl",
        )
        self.assertEqual(t.answer(*paragraphs), "yellow yarrow from ervi")
        with self.assertRaises(ValueError):
            t.answer(paragraphs[0], paragraphs[1], "heather from another place")
        with self.assertRaises(ValueError):
            t.answer(paragraphs[0] + " sometext", *paragraphs[1:])
        with self.assertRaises(ValueError):
            Site.parse(b"3 9 2 1 6 0 1 2 0 0 0 2 1 1 6 1 7 2 1 2 6 1")

    def test_sources(self) -> None:
        """Two witnesses for one new spelling, each from a different earlier phrase."""
        with TemporaryDirectory() as d:
            base = Path(d)
            (base / "write").mkdir()
            x = article(1)
            for key in ("donor", "shared"):
                x.methods[key] = Proposal("end", "village in west som")
            pages, _, _ = draw("dev", [x])
            for k, labels in (
                ("clean", ("village in west som", "village in east elea")),
                (
                    "first",
                    (
                        x.text.replace("Sora", "West Som"),
                        x.text.replace("Sora", "East Elea"),
                    ),
                ),
            ):
                data = [(a + "\n").encode() for a in labels]
                (base / f"train.{k}.txt").write_bytes(b"".join(data))
                (base / f"train.{k}.idx").write_bytes(
                    pack("<3Q", 0, len(data[0]), len(b"".join(data)))
                )
            trace = base / "write/dev.evidence.tsv"
            trace.write_bytes(
                b"1\t0\t0\t0\t9\t1\t1\t1\t9\t9\t2\t1\t2\t10\t2\n"
                b"1\t1\t0\t0\t9\t1\t1\t1\t9\t9\t2\t1\t2\t10\t2\n"
            )
            (p,) = check("dev", pages, base)
            self.assertEqual(p.tags, ("one", "unequal", "reverse", "supported"))
            trace.write_bytes(b"")
            with self.assertRaises(ValueError):
                check("dev", pages, base)

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Verify eligibility, concealment, repetition and scoring on invented cases."""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.checks.reading.draw import Page
from ai.training.descriptions.checks.reading.identity.__main__ import (
    Study,
    verify_frame,
)
from ai.training.descriptions.checks.reading.identity.draw import (
    available,
    draw,
    free,
    match,
    places,
    surroundings,
)
from ai.training.descriptions.checks.reading.identity.packets import assign, verify
from ai.training.descriptions.checks.reading.identity.ratings import (
    collect,
    combine,
    parse_pair,
    recover,
)
from ai.training.descriptions.checks.reading.identity.score import (
    comparison,
    matched,
    whole,
)
from ai.training.descriptions.checks.reading.inputs import Article, Proposal


def examples() -> list[Article]:
    """Use the same distinctive word in two panels, visible on only one pair."""
    examples = (
        ("Sori", "Sora", "sora"),
        ("Li", "Yeta", "yeta"),
        ("Kemi", "Cider", "sora"),
        ("Mini", "Rye", "yeta"),
        ("Alta", "Elna", "elna"),
        ("Bee", "Nema", "nema"),
    )
    rows = []
    for i, (name, place, country) in enumerate(examples):
        kind = "village" if i < 4 else "tower"
        phrase = "village in" if i < 4 else "tower among the hills in"
        prose = f"{name} is a {phrase} {place} ."
        description = f"{kind} in {country}"
        methods = {
            "shared": Proposal("end", kind),
            "selected_raw": Proposal("end", kind),
            "donor": Proposal("end", kind),
            "repeated": Proposal("end", f"{kind} at {place.casefold()}"),
            "selected": Proposal("limit", description)
            if i % 2
            else Proposal("pass", ""),
        }
        methods["meaning"] = methods["repeated"] if i < 4 else Proposal("pass", "")
        methods["meaning_raw"] = methods["shared"] if i < 4 else Proposal("pass", "")
        rows.append(
            Article(i, i + 2, f"Q{i}", prose, description, methods, novel=False)
        )
    return rows


def study() -> Study:
    """Generate one complete instance of each expected panel."""
    questions = draw("dev", examples(), [])
    return Study(questions, assign("dev", questions))


def answers(trial: Study, base: Path) -> str:
    """Generate known synthetic decisions directly from the displayed cards."""
    for j in range(len(trial.groups)):
        lines = (base / f"p{j}.jsonl").read_text(encoding="utf-8").splitlines()
        result = []
        for line in lines:
            key, a, b, proposal = json.loads(line)
            location = proposal.split()[-1]
            x = 2 if location in a.casefold().split() else 1
            y = 2 if location in b.casefold().split() else 1
            result.append(f"{key}\t1\t2\t{x}\t2\t{y}\n")
        (base / f"r{j}.tsv").write_text("".join(result), encoding="utf-8")
    return collect(trial.groups, base)


class Eligibility(unittest.TestCase):
    """Ensure the paired panels make different demands on shared Masses."""

    def test_frames(self) -> None:
        """Reversing source order has no effect on the sample."""
        rows = examples()
        x = draw("dev", rows, [])
        self.assertEqual(x, draw("dev", rows[::-1], []))
        self.assertEqual([q.name for q in x], ["visible", "absent", "additional"])
        self.assertEqual(x[0].words, x[1].words)
        self.assertEqual(x[0].contrast.frame(), x[1].contrast.frame())
        self.assertEqual(x[0].contrast.left, 4)
        self.assertEqual(x[0].contrast.right, 2)
        for q in x:
            verify_frame(q)
        with self.assertRaises(ValueError):
            verify_frame(x[0]._replace(name="absent"))

    def test_neighbors(self) -> None:
        """A common boundary may supply one position, never more."""
        self.assertEqual(
            list(surroundings(("", "a", "b", "c", "d", ""), 1)),
            [("", " ", "b", "c", "d")],
        )
        self.assertEqual(
            list(surroundings(("", "a", "b", "c", "d", ""), 4)),
            [("a", "b", "c", " ", "")],
        )
        self.assertEqual(list(surroundings(("", "a", "b", ""), 1)), [])

    def test_controls(self) -> None:
        """Exclude repeated positions and positions whose evidence is shared."""
        a, b, *_ = examples()
        for text in ("Sori is a village in Yeta or Sora .", "Sori is in Sora ."):
            choices = [a._replace(text=text), b]
            self.assertEqual(draw("dev", choices, []), [])
        self.assertEqual(
            draw(
                "dev",
                [a._replace(label="sora in sora"), b._replace(label="sora in yeta")],
                [],
            ),
            [],
        )

    def test_multiple_positions(self) -> None:
        """Cover both matching edges and a longer internal contrast on the same rows."""
        a, b, c, d, *_ = examples()
        rows = [
            a._replace(text="Sora is a village north . that town in Sora"),
            b._replace(text="Yeta is a village south . that town in Yeta"),
            c._replace(text="Rin is a village east . that town in Rin"),
            d._replace(text="Pol is a village west . that town in Pol"),
        ]
        frame = ("village", "in", "")
        group = places(iter(rows))[frame]
        direct = available(group, frame, visible=True)
        hidden = available(group, frame, visible=False)
        self.assertCountEqual([(x.left, x.right) for x in direct], [(1, 3), (4, 1)])
        self.assertCountEqual(
            [(x.left, x.right) for x in hidden], [(1, 3), (4, 1), (3, 4)]
        )
        choice = match(direct, hidden)
        self.assertEqual([(x.left, x.right) for x in choice], [(4, 1), (4, 1)])
        # Hold the complete descriptions even when another frame member
        # provides more closely matched widths.
        good = max(hidden, key=lambda x: x.span())
        alternate_rows = [rows[2]._replace(label="village in orla"), rows[3]]
        others = places(iter(alternate_rows))[frame]
        alternative = next(
            x for x in available(others, frame, visible=False) if x.left == 4
        )
        self.assertEqual(match(direct, [alternative, good])[1], good)

    def test_reservations(self) -> None:
        """The first sample and its control sources also reserve duplicate topics."""
        a, b, c, d, e, f = examples()
        reserved = [Page("ordinary", a, b.page, {})]
        rows = [a, b, c._replace(qid=b.qid), d._replace(text=a.text.lower()), e, f]
        self.assertCountEqual(list(free("dev", rows, reserved)), [e, f])


class Ratings(unittest.TestCase):
    """Check that switched displays are restored before assessing specificity."""

    def test_concealment(self) -> None:
        """Only one display may go to each reader for a shared label frame."""
        trial = study()
        pairs, groups = trial
        verify(pairs, groups)
        for g in groups:
            self.assertEqual(len({pairs[t.pair].words for t in g}), len(g))
        first = groups[0][0]
        groups[0][0] = first._replace(reverse=1 - first.reverse)
        with self.assertRaises(ValueError):
            verify(pairs, groups)
        groups[0][0] = first
        groups[0].append(first)
        with self.assertRaises(ValueError):
            verify(pairs, groups)

    def test_format(self) -> None:
        """Check the second paragraph as rigorously as the first."""
        for bad in ("n\t1\t2\t2\t2\t3", "n\t0\t0\t-1\t2\t1", "m\t1\t2\t2\t2\t2"):
            with self.assertRaises(ValueError):
                parse_pair("n", bad)

    def test_orientation(self) -> None:
        """The synthetic reader accepts the matching location in either order."""
        trial = study()
        with TemporaryDirectory() as d:
            base = Path(d)
            digest = trial.manifest(base, check=False)
            data = answers(trial, base)
            reports = trial.score(data)
            self.assertEqual(trial.manifest(base, check=True), digest)
            self.assertEqual(trial.score(data), reports)
            self.assertIn("visible\tpublisher\t1\t1\t0\t1", reports["pairs.tsv"])
            (base / "r0.tsv").write_text("", encoding="utf-8")
            with self.assertRaises(ValueError):
                collect(trial.groups, base)
        readings = recover(trial.groups, data)
        results = combine(trial.pairs, trial.groups, readings)
        self.assertEqual([len(g) for _, g in matched(results)], [1, 1, 1, 1])
        for item in results:
            d = item.decisions
            self.assertEqual(d["publisher"].attributed(), item.pair.name != "absent")
            self.assertEqual(d["publisher"].lexical(), item.pair.name != "absent")
            self.assertTrue(d["repeated"].attributed())
            self.assertTrue(d["repeated"].lexical())
            self.assertFalse(d["selected"].attributed())
            self.assertEqual(d["meaning"].attributed(), item.pair.name != "additional")
            self.assertFalse(d["meaning_raw"].attributed())
            self.assertEqual(d["donor"], d["shared"])
            self.assertTrue(all(s.grounded() for s in d["donor"]))
            self.assertFalse(d["donor"].attributed())
            self.assertEqual(whole(item, "repeated")["neither_and_own_only"], 1)
            self.assertEqual(len(item.ratings), 5)
            self.assertEqual(whole(item, "selected")["both_tied"], 0)
            self.assertEqual(
                whole(item, "publisher")["both_tied"], int(item.pair.name == "absent")
            )
            self.assertEqual(whole(item, "donor")["tied_neither"], 1)
            # Hold the endorsements fixed and vary the two literal margins.
            good = d["repeated"]
            tie = good._replace(a=good.a._replace(margin=0))
            d["repeated"] = tie
            self.assertEqual(whole(item, "repeated")["one_positive_success"], 1)
            d["repeated"] = tie._replace(b=good.b._replace(margin=-1))
            self.assertEqual(whole(item, "repeated")["zero_positive_success"], 1)
            self.assertEqual(whole(item, "repeated")["tied_success"], 0)
            d["repeated"] = tie._replace(b=good.b._replace(margin=0))
            self.assertEqual(whole(item, "repeated")["tied_neither_success"], 1)

    def test_comparisons(self) -> None:
        """Drop whole paired cases when a reader is omitted."""
        t = comparison(
            [(True, False, {0, 2}), (True, False, {1, 2}), (False, True, {0, 1})], 3
        )
        self.assertEqual((t["net"], t["omit_min"], t["omit_max"]), (1, -1, 1))


if __name__ == "__main__":
    unittest.main()

"""Exercise short lookups, boundaries, punctuation and spacing on tiny shards."""
# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import subprocess
import unittest
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.recurrence.checks.exposure.missing import shortest
from ai.training.recurrence.checks.exposure.parts import spans
from ai.training.recurrence.checks.exposure.prepare import numbers
from ai.training.recurrence.checks.exposure.project import letters, plain, strip
from ai.training.recurrence.checks.exposure.score import Case, Site, Sites, labels
from ai.training.recurrence.checks.exposure.witness import Example, matches

if TYPE_CHECKING:
    from ai.training.recurrence.checks.exposure.project import Words

CODE = Path(__file__).parent


def shard(path: Path, vocab: Words, rows: list[Words]) -> None:
    """Encode a few paragraphs using the integer format, omitting all postings."""
    path.mkdir()
    (path / "words").write_text("".join(w + "\n" for w in vocab), encoding="utf-8")
    (path.parent / (path.name + ".clean")).write_text(
        "".join(str(int(w.isalpha())) + strip(w) + "\n" for w in vocab),
        encoding="utf-8",
    )
    values = array("I", [0, 0])
    starts = array("I", [2])
    for row in rows:
        values.extend(vocab.index(w) for w in row)
        values.append(0)
        starts.append(len(values))
    (path / "text").write_bytes(values.tobytes())
    (path / "starts").write_bytes(starts.tobytes())


def compile_scan(name: str, output: Path) -> Path:
    """Build one test executable outside the source tree."""
    exe = output / name
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O1",
            "-Wall",
            "-Wextra",
            "-Werror",
            CODE / (name + ".cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    return exe


def expected(method: str, rows: list[Words], query: Words) -> Site:
    """Enumerate every possible span directly."""
    if not (letters(query) if method == "alpha" else plain(query)):
        return Site(-2, -2, -2)
    for r, words in enumerate(rows):
        if method == "anywhere":
            key = "".join(plain(query)).encode()
            pos = "".join(plain(words)).encode().find(key)
            if pos >= 0:
                return Site(r, pos, pos + len(key))
            continue
        for start in range(len(words)):
            for stop in range(start + 1, len(words) + 1):
                if matches(words, Example(method, start, stop, query)):
                    return Site(r, start, stop)
    return Site(-1, -1, -1)


class Checks(unittest.TestCase):
    """Check evidence and interpretation separately."""

    def test_rank(self) -> None:
        """A later site with a lower predecessor wins a short search."""
        with TemporaryDirectory() as folder:
            work = Path(folder)
            exe = compile_scan("exact", work)
            vocab = ("", "low", "mid", "high", "mark", "next", "last", "end")
            rows: list[Words] = [
                ("high", "mark", "next", "last"),
                ("low", "mark", "next", "last"),
                ("low", "mid", "mark"),
                ("high", "low", "mark"),
                ("mid", "low", "mark"),
            ]
            shard(work / "leads", vocab, rows)
            shard(work / "00", vocab, rows)
            shard(work / "01", vocab, [("mark", "next"), ("end",)])
            # On row 1 the two previous IDs are low and boundary. On row
            # 4 they are low and mid. The later shard cannot override row 1.
            content = (
                "1 1 1 1 1 mark\n"
                "1 1 1 1 2 mark next\n"
                "0 1 0 1 3 mark next last\n"
                "-1 -1 -1 -1 2 last low\n"
                "-1 -1 -1 -1 1 unknown\n"
                "-1 -1 6 0 1 end\n"
            )
            for name in ("dev", "test"):
                (work / name).write_text(content, encoding="utf-8")
            data = subprocess.run(
                [
                    exe,
                    work / "dev",
                    work / "test",
                    work / "leads",
                    work / "00",
                    work / "01",
                ],
                capture_output=True,
                check=True,
                text=True,
            )
            self.assertIn("test all 6 3 4 3", data.stdout)

    def test_projections(self) -> None:
        """Compare small exhaustive searches with the streamed results."""
        with TemporaryDirectory() as folder:
            work = Path(folder)
            exe = compile_scan("project", work)
            rows: list[Words] = [
                ("ä", "xxnorthstary", "e"),
                ("north", "-", "star", "!", "e"),
                (),
                ("a", "unrequested", "b", "122", "c", "ä", "é"),
                ("a-b", "!", "b"),
                ("!", "!"),
                ("northstar", "122", "b"),
                ("a", "-", "b"),
            ]
            vocab = tuple(sorted({"", *(w for row in rows for w in row)}))
            shard(work / "00", vocab, rows[:5])
            shard(work / "01", vocab, rows[5:])
            queries: list[Words] = [
                ("north", "star"),
                ("northstar",),
                ("northstare",),
                ("north", "star", "122"),
                ("north", "star", "e"),
                ("e", "north"),
                ("e", "a"),
                ("a", "b"),
                ("ä", "é"),
                ("b", "c"),
                ("122",),
                ("!",),
                ("a", "b", "b"),
                ("b", "b"),
                ("unknown",),
                ("b", "122", "c", "ä", "é"),
                ("a-b", "b"),
                ("a", "b"),
                ("xxno", "rth", "star", "y"),
            ]
            with (work / "targets").open("w", encoding="utf-8") as out:
                for q in queries:
                    a, b = plain(q), letters(q)
                    print(len(a), *a, len(b), *b, file=out)
            data = subprocess.run(
                [exe, work, work / "00", work / "01"],
                capture_output=True,
                check=True,
                text=True,
            )
            for q, line in zip(queries, data.stdout.splitlines(), strict=True):
                target = tuple(
                    x for mode in Sites._fields for x in expected(mode, rows, q)
                )
                self.assertEqual(numbers(line), target, q)

            parts = sorted(
                {a[i:j] for q in queries for a in (letters(q),) for i, j in spans(a)}
            )
            with (work / "pieces").open("w", encoding="utf-8") as out:
                for part in parts:
                    print(len(part), *part, file=out)
            pieces = compile_scan("pieces", work / "00")
            sub = subprocess.run(
                [pieces, work, work / "00", work / "01"],
                capture_output=True,
                check=True,
                text=True,
            )
            for part, line in zip(parts, sub.stdout.splitlines(), strict=True):
                self.assertEqual(numbers(line), expected("alpha", rows, part), part)

    def test_shortest_missing(self) -> None:
        """Separate a new pair on each side of X from missing the whole only."""
        words = ("the", "large", "cat", "in", "the", "garden")
        t = Case(
            1,
            7,
            2,
            1,
            first_page=True,
            first_event=True,
            prefix=("large", "cat", "on", "stool", ",", "with", "food"),
            answer=words,
            reply=words,
        )
        proper = {words[i:j] for i, j in spans(words) if j - i < 6}
        self.assertEqual(shortest(t, proper), (6, 6, ""))
        known = {words[i:j] for i, j in spans(words) if not (i < 1 < j or i < 3 < j)}
        self.assertEqual(shortest(t, known), (6, 2, "left_right"))

    def test_preserve_reference(self) -> None:
        """Changing the answer cannot influence novelty eligibility."""
        reply = ("red", "green", "blue", "brown", "!", "?")
        t = Case(
            1,
            1,
            1,
            0,
            first_page=True,
            first_event=True,
            prefix=("red",),
            answer=reply,
            reply=reply,
        )
        absent = Site(-1, -1, -1)
        raw = {t.opening(): (True, True), reply: (False, False)}
        evidence: dict[Words, Sites] = {reply: Sites(absent, absent, absent, absent)}

        def scoring(c: Case) -> list[str]:
            return list(labels(c, set(), raw, set(reply), evidence))

        self.assertIn("strict.clear.known_x.first_page", scoring(t))
        self.assertEqual(scoring(t), scoring(t._replace(answer=("red",))))
        self.assertNotIn(
            "strict", scoring(t._replace(prefix=("red", "greenblue", "brown")))
        )
        self.assertNotIn(
            "strict",
            scoring(t._replace(prefix=("red", "green", "-", "blue", "122", "brown"))),
        )
        evidence[reply] = Sites(absent, Site(3, 4, 8), absent, absent)
        self.assertNotIn("strict", scoring(t))


if __name__ == "__main__":
    unittest.main()

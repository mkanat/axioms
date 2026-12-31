# ruff: file-ignore[pytest-unittest-assertion]
"""Exercise complete writing and changed intervals without any Wikipedia files."""

from __future__ import annotations

import io
import subprocess
import unittest
from array import array
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.descriptions.write.encode import encode, pair_rows
from ai.training.descriptions.write.run import command, digest, issue, live, request

TRAIN = (
    ("Calet is a village on the coast of Sora .", "Village in Sora"),
    ("Marle is a village on the coast of Nor .", "Village in Nor"),
    ("Lem is a hill on the coast of Nor .", "Hill in Nor"),
    ("No heading", ""),
    ("Uru is a city in East Glen .", "City in East Glen"),
    ("Ren is a city in East Glen .", "City in East Glen"),
    ("Kanto is a mountain in Felt .", "Mountain in Felt"),
    ("Jo is a painter .", "Painter"),
    ("Kuo is a painter .", "Painter"),
    ("Atlas over Brak until Teno sat by Depo .", "Atlas visits Teno"),
)
P = "Turan is a village on the coast of West Isla."


def read(path: Path) -> array[int]:
    """Read a small integer table."""
    result: array[int] = array("I")
    result.frombytes(path.read_bytes())
    return result


class TestDescriptions(unittest.TestCase):
    """Test literal, modified and returned answers with and without prefixes."""

    base: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile against a complete and independently constructed training example."""
        cls.base = Path(cls.enterClassContext(TemporaryDirectory()))
        idx = cls.base / "index"
        idx.mkdir()
        first, second = zip(*TRAIN, strict=True)
        with redirect_stdout(io.StringIO()):
            encode(idx, pair_rows(first, second, None))
        subprocess.run(
            [command("sites", cls.base), idx], check=True, capture_output=True
        )

    def ask(self, paragraph: str, prefix: str = "") -> dict[str, str]:
        """Extract the text only from the candidate set."""
        return {
            name: s
            for name, _, _, _, _, s in (
                line.split("\t")
                for line in live(
                    self.base, [request(0, paragraph, prefix)]
                ).splitlines()
            )
        }

    def test_tables(self) -> None:
        """Enumerate the physical sites without using the sorted range reader."""
        root = self.base / "index"
        words = (root / "words").read_text(encoding="utf-8").splitlines()
        self.assertNotIn("heading", words)
        for name in ("source", "short"):
            t = read(root / name / "text")
            sites = read(root / name / "sites")
            counts = read(root / name / "counts")
            starts = read(root / name / "starts")
            self.assertEqual(starts[3] + 1, starts[4])
            for i in range(1, len(words)):
                direct = [j for j, v in enumerate(t) if v == i]
                direct.sort(key=lambda j: tuple(t[j : t.index(0, j)]))
                self.assertEqual(direct, list(sites[counts[i] : counts[i + 1]]))

    def test_changed(self) -> None:
        """Two different earlier place names support the same two-word recipient."""
        out = self.ask(P)
        self.assertEqual(out["shared"], "village in sora")
        self.assertEqual(out["equal"], out["shared"])
        for name in ("repeated", "reciprocal", "confirmed", "reopen"):
            self.assertEqual(out[name], "village in west isla")
        self.assertEqual(out["shift"], "village in isla .")
        self.assertEqual(out["donor"], out["shared"])

    def test_interval(self) -> None:
        """Only one matching flank is insufficient."""
        out = self.ask("Turan is a village on the coast of West Isla!")
        self.assertEqual(out["shared"], out["repeated"])

    def test_two_changes(self) -> None:
        """Moving two separated Collections changes multiple description positions."""
        out = self.ask("Utah over Brak until New Bay sat by Depo.")
        self.assertEqual(out["shared"], "atlas visits teno")
        self.assertEqual(out["repeated"], "utah visits new bay")
        self.assertEqual(out["first"], "atlas visits new bay")
        self.assertEqual(out["confirmed"], out["shared"])

    def test_prefix(self) -> None:
        """Neither the unknown answer length nor the next real Mass is visible."""
        self.assertEqual(self.ask(P, "Village in")["repeated"], "west isla")
        self.assertEqual(self.ask(P, "Village in West")["repeated"], "isla")
        rows = live(self.base, [request(1, P, "Village in West Isla")])
        self.assertIn("repeated\t0\t1\t4\tend\t\n", rows)
        self.assertIn("literal\t4294967295\t1\t4\tpass\t\n", rows)

    def test_reordered(self) -> None:
        """Reversing requests cannot change earlier answers, including new spellings."""
        rows = [
            request(1, P, "village in"),
            request(2, P.replace("West Isla", "East Kela"), "village in"),
            request(3, P, "village in west isla"),
            request(4, P.replace("West Isla", "Near ß")),
            request(5, P.replace("West Isla", "New Peak")),
            request(6, P, "Village"),
        ]
        a = live(self.base, rows)
        b = live(self.base, reversed(rows))
        self.assertEqual(sorted(a.splitlines()), sorted(b.splitlines()))
        self.assertIn("village in new peak", a)
        self.assertIn("village in near ss", a)

    def test_seal(self) -> None:
        """The evidence has exactly the two primary donors for the example."""
        src = self.base / "requests"
        src.write_text(request(0, P), encoding="utf-8")
        folder = self.base / "out"
        issue(self.base, src, folder, "dev", "blank")
        check = (folder / "dev.blank.sha256").read_text(encoding="utf-8")
        for row in check.splitlines():
            checksum, f = row.split("  ", 1)
            self.assertEqual(checksum, digest(Path(f)))
        trace = (folder / "dev.evidence.tsv").read_text(encoding="utf-8")
        self.assertEqual(len(trace.splitlines()), 2)
        self.assertEqual(
            trace.splitlines()[0].split("\t")[-7:], ["8", "8", "2", "2", "1", "7", "2"]
        )

    def test_stop(self) -> None:
        """An unmatched paragraph can still be given a complete seen description."""
        self.assertEqual(self.ask("Unebrumen")["shared"], "city in east glen")
        self.assertEqual(self.ask("Painter")["longest"], "painter")


if __name__ == "__main__":
    unittest.main()

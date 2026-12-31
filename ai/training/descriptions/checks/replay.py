"""Validate whole and continuation exposures by exhausting source positions."""

from __future__ import annotations

import argparse
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.checks.inventory import records, suffixes
from ai.training.descriptions.checks.ledger import read, read_pages, rule
from ai.training.descriptions.checks.novel import inspect
from ai.training.descriptions.checks.panels import roster
from ai.training.descriptions.checks.requests import DATA, file_digest, location

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.descriptions.checks.exposure import Words
    from ai.training.descriptions.checks.inventory import Found
    from ai.training.descriptions.checks.panels import Roster


@dataclass(slots=True)
class Recheck:
    """Build one agreed claim for each distinct phrase and each visible occurrence."""

    checks: dict[str, tuple[int, int, int]] = field(default_factory=dict)
    forms: set[str] = field(default_factory=set)
    total: int = 0

    def add(self, key: Words, row: Found, para: str, prefix: Words = ()) -> None:
        """Test local presence directly on space-padded strings in each visible row."""
        if not key:
            if any(row):
                raise ValueError("Empty key has an exposure claim")
            return
        self.total += 1
        text = " ".join(key)
        needle = " " + text + " "
        seen = needle in para or needle in (" " + " ".join(prefix) + " ")
        if int(seen) != row.local:
            raise ValueError("Inconsistent local match")
        expected = row.train_description, row.inside_description, row.prose
        if self.checks.setdefault(text, expected) != expected:
            raise ValueError("Inconsistent training evidence")
        if row.fresh():
            spelling = " ".join(w for w in key if w.isalpha())
            if spelling:
                self.forms.add(spelling)

    def populate(
        self,
        samples: Sequence[Roster],
        folder: Path,
        split: str,
        files: Sequence[Path],
    ) -> None:
        """Use every nonempty claimed author row, author tail and writer response."""
        pages = [r.page for r in samples]
        tails = suffixes(folder / f"{split}.truth.prefix.tsv", pages)
        sources = [" " + " ".join(p.paragraph) + " " for p in pages]
        for r, para in zip(samples, sources, strict=True):
            self.add(r.page.label, r.record.whole, para)
            for k in r.page.cuts(partial=True):
                self.add(r.page.label[k:], next(tails), para, r.page.label[:k])
        if next(tails, None) is not None:
            raise ValueError("Too many reference continuations")
        for path in files:
            part = path.name.endswith(".prefix.tsv")
            name = rule(path, split, partial=part)
            key = f"{split}.{name}" + (".prefix" if part else "")
            all_keys = ((p, k) for p in pages for k in p.cuts(partial=part))
            catalog = folder / f"{key}.exposure.tsv"
            results = inspect(catalog, samples, path, partial=part)
            replies = read(path, pages, partial=part)
            for (p, k), answer, (w, v) in zip(all_keys, replies, results, strict=True):
                y = () if answer.state == "pass" else p.label[:k] + answer.words
                para = sources[p.ordinal]
                self.add(y, w, para)
                if part:
                    self.add(answer.words, v, para, p.label[:k])

    def counts(self, text: Path) -> None:
        """Check exact whole-row counts directly in the training description source."""
        found = dict.fromkeys(self.checks, 0)
        with text.open(encoding="utf-8") as f:
            for line in f:
                s = line.removesuffix("\n").casefold()
                if s in found:
                    found[s] += 1
        for k, (count, _, _) in self.checks.items():
            if count != found[k]:
                raise ValueError("Different whole-row counts")
        print(
            self.total,
            "claims,",
            len(found),
            "distinct training counts verified",
            flush=True,
        )

    def export(self, path: Path, column: int, forms: Sequence[str] = ()) -> None:
        """For each training source write the proposed position, or zero for absence."""
        if column not in {1, 2}:
            raise ValueError("Unexpected source")
        with path.open("w", encoding="utf-8") as f:
            for key, item in self.checks.items():
                print(item[column], key, sep="\t", file=f)
            for key in forms:
                print(2**32 - 1, key, sep="\t", file=f)


def alphabet(index: Path, dest: Path) -> None:
    """Identify entire tokens consisting of alphabetic characters."""
    with (index / "words").open(encoding="utf-8") as f:
        dest.write_bytes(bytes(line.removesuffix("\n").isalpha() for line in f))


def save(folder: Path, temporary: Path, split: str, forms: Sequence[str]) -> None:
    """Keep the first positions of matching sequences of alphabetic tokens."""
    name = f"{split}.alphabetic.tsv"
    out = folder / name
    with (
        (temporary / "1").open(encoding="ascii") as labels,
        (temporary / "2").open(encoding="ascii") as prose,
        (temporary / name).open("w", encoding="utf-8") as result,
    ):
        for key, a, b in zip(forms, labels, prose, strict=True):
            print(int(a), int(b), key, sep="\t", file=result)
    (temporary / name).replace(out)
    out.with_suffix(".sha256").write_text(
        f"{file_digest(out)}  {out}\n", encoding="utf-8"
    )


def compile_replay(folder: Path) -> Path:
    """Prepare the independent single-pass scanner."""
    program = folder / "replay"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            Path(__file__).with_suffix(".cpp"),
            "-o",
            program,
        ],
        check=True,
    )
    return program


def run(split: str, paths: Sequence[Path], *, pilot: bool) -> None:
    """Recompute presence and absence for every query in both sources."""
    folder = location(split, pilot=pilot)
    pages = list(read_pages(split, pilot=pilot))
    data = roster(pages, records(folder / f"{split}.truth.tsv", pages))
    checks = Recheck()
    checks.populate(data, folder, split, paths)
    del data, pages
    checks.counts((folder if pilot else DATA) / "train.clean.txt")
    forms = sorted(checks.forms)
    prose = folder / "prose" if pilot else DATA.parent / "links" / "index"
    with TemporaryDirectory(dir=folder) as d:
        tmp = Path(d)
        exe = compile_replay(tmp)
        for i, index in enumerate((folder / "index", prose), start=1):
            test = tmp / "claims"
            checks.export(test, i, forms)
            alphabet(index, tmp / "mask")
            subprocess.run([exe, index, test, tmp / "mask", tmp / str(i)], check=True)
        save(folder, tmp, split, forms)


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("split", choices=("dev", "test"))
    args.add_argument("files", nargs="*", type=Path)
    args.add_argument("--pilot", action="store_true")
    cmd = args.parse_args()
    run(cmd.split, cmd.files, pilot=cmd.pilot)

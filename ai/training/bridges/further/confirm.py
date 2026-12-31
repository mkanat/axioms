"""Count the frozen proposals in E only after rechecking each against A, B and D."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.bridges.frames import TATOEBA
from ai.training.bridges.further.discover import WORK, compile_scanner
from ai.training.bridges.further.forecast import offers
from ai.training.bridges.further.prepare import SIZES, groups
from ai.training.bridges.probe import Evidence
from ai.training.bridges.tables import PG
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from ai.training.bridges.probe import Records
    from ai.training.bridges.sets import Pair

HERE = Path(__file__).parent


def queries(sizes: tuple[int, ...]) -> set[Pair]:
    """Request all assignments along with the original placement."""
    items = groups()
    return {
        (x, r.word)
        for size in sizes
        for r in offers(size)
        for x in items[r.group].words
    }


def run(stage: str, sizes: tuple[int, ...]) -> None:
    """Use the first study's separate book counter for selected pairs only."""
    t = TATOEBA if stage == "a" else PG
    path = WORK / f"{stage}.queries"
    words = (t / "index" / "words").read_text(encoding="utf-8").splitlines()
    codes = {w: i for i, w in enumerate(words)}
    orders = queries(sizes)
    with path.open("w", encoding="utf-8") as f:
        for x, y in sorted(orders):
            if x in codes and y in codes:
                print(codes[x], codes[y], sep="\t", file=f)
            elif stage != "a":
                raise ValueError("Missing spelling in books")
    print(stage, len(orders), "pairs", flush=True)
    subprocess.run(
        [
            WORK / "probe",
            t / "index" / "text",
            WORK / f"{stage}.starts",
            path,
            "1",
            WORK / f"{stage}.probe",
        ],
        check=True,
    )


def records(stage: str) -> Records:
    """Read nonzero cell counts and keep the first two book witnesses."""
    t = TATOEBA if stage == "a" else PG
    words = (t / "index" / "words").read_text(encoding="utf-8").splitlines()
    counts = {}
    with (WORK / f"{stage}.probe").open(encoding="utf-8") as f:
        for line in f:
            i, j, d, n, _, _, k, p, q = map(int, line.split())
            if n:
                counts[(words[i], words[j], d)] = Evidence(n, 0, 0, k, p, q)
    return counts


def validate() -> None:
    """Require absence in both earlier sources, then a single supported donor."""
    items = groups()
    for stage in ("a", "b"):
        data = records(stage)
        for size in SIZES:
            for r in offers(size):
                if any((x, r.word, r.sign) in data for x in items[r.group].words):
                    raise ValueError("Direct observation before D")
    for size in SIZES:
        data = records(f"d{size}")
        total = 0
        for r in offers(size):
            for i, x in enumerate(items[r.group].words):
                e = data.get((x, r.word, r.sign), Evidence())
                if r.donor == i:
                    if (e.count, e.books, e.first) != (
                        r.count,
                        r.books,
                        r.first,
                    ) or e.books < 2:
                        raise ValueError("Wrong witness")
                elif e.count:
                    raise ValueError("Proposed position already observed")
            total += 1
        print(size, "verified", total, "offers", flush=True)


def new_frames() -> None:
    """Test the intermediate prediction of a new direct shared local frame."""
    start, *_, end = map(
        int, (WORK / "d100.starts").read_text(encoding="utf-8").split()
    )
    table = Index(PG / "index")
    text = WORK / "d100.text"
    with text.open("wb") as out:
        out.write(table.text[:2].cast("B"))
        out.write(table.text[start:end].cast("B"))
    subprocess.run([compile_scanner(), text, WORK / "d100.narrow"], check=True)


def main(*, confirm: bool) -> None:
    """Separate the check that earlier observations are correct from confirmation."""
    subprocess.run(
        [
            "sha256sum",
            "--quiet",
            "-c",
            HERE / "groups.sha256",
            HERE / "offers.sha256",
        ],
        check=True,
    )
    if confirm:
        validate()
        new_frames()
        run("e100", (100,))
        run("e1000", SIZES)
    else:
        subprocess.run(
            [
                "g++",
                "-std=c++17",
                "-O3",
                HERE.parent / "probe.cpp",
                "-o",
                WORK / "probe",
            ],
            check=True,
        )
        run("a", SIZES)
        run("b", SIZES)
        for size in SIZES:
            run(f"d{size}", (size,))
        validate()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirm", action="store_true")
    main(confirm=parser.parse_args().confirm)

"""Trace two development passages and remove one inferred association at a time."""

from __future__ import annotations

import csv
import io
import subprocess
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.editions.write.checks.audit import (
    DIRECT,
    OUT,
    ROOT,
    compile_check,
    inputs,
    pairs,
)

EDITION = "asv-bsb"
CASES = (("GAL 6 7", 15), ("EZR 1 3", 9), ("EZR 1 3", 17))
DROPS = (
    ("0", "-", "-"),
    ("1", "the", "a"),
    ("2", "the", "a"),
    ("2", "sower", "farmer"),
    ("1", "that", "who"),
    ("2", "that", "who"),
    ("1", "thy", "your"),
    ("2", "thy", "your"),
    ("2", "let", "may"),
)
PARABLE = ("MAT 13 3", "MRK 4 3", "LUK 8 5")
EXCLUSIONS = (
    *(frozenset({verse}) for verse in PARABLE),
    *(frozenset(PARABLE) - {verse} for verse in PARABLE),
    *(
        frozenset({verse})
        for verse in ("2CH 36 23", "MAT 13 37", "MRK 4 14", "2CO 9 6")
    ),
)


def refs(split: str) -> list[str]:
    """Use the verse numbers only to select and report the cases."""
    data = (ROOT / f"{split}.ids").read_text(encoding="utf-8").splitlines()
    return [" ".join(row.split()) for row in data]


@dataclass(frozen=True)
class Case:
    """Record only the first input and the location for subsequent comparison."""

    request: str
    index: int
    desired: str


def cases() -> list[Case]:
    """Calculate the position of each case in the full development ledger."""
    result: dict[tuple[str, int], Case] = {}
    index = 0
    for key, (a, b) in zip(refs("dev"), pairs(EDITION, "dev"), strict=True):
        for target, width in CASES:
            if key == target:
                request = a + "\t" + " ".join(b[:width]) + "\n"
                result[(key, width)] = Case(
                    request, index + width - 1, " ".join(b[width : width + 6])
                )
        index += len(b)
    return [result[key] for key in CASES]


def compare_full(examples: list[Case], answers: list[dict[str, str]]) -> None:
    """Check the unaltered run against the writing experiment."""
    expected = {e.index: a for e, a in zip(examples, answers, strict=True)}
    with (ROOT / "write" / EDITION / "dev.tsv").open(encoding="utf-8") as file:
        rows = csv.DictReader(file, delimiter="\t", quoting=csv.QUOTE_NONE)
        for i, line in enumerate(rows):
            if i in expected:
                reply = expected.pop(i)
                if any(reply[k] != line[k] for k in DIRECT):
                    raise ValueError("Base replay changed")
    if expected:
        raise ValueError("Missing development results")


def explain(fields: list[list[str]]) -> None:
    """Show the supports and voting sites used in the two worked examples."""
    names = refs("train")
    texts = list(pairs(EDITION, "train"))
    print("sites    pass  id  reference  x  y  A  B", flush=True)
    for kind, step, a, b, *info in fields:
        if kind != "site":
            continue
        site, row, x, y = map(int, info)
        source, target = texts[row]
        left, right = a.split(), b.split()
        source_words = [*source.split(), "[End]"]
        target_words = [*target, "[End]"]
        if (
            source_words[x : x + len(left)] != left
            or target_words[y : y + len(right)] != right
        ):
            raise ValueError("Misplaced training witness")
        early = "sower" in left and names[row] in {*PARABLE, "MRK 4 14"}
        same_place = (
            step == "2"
            and ["him", "go", "up", "to", "jerusalem", ","][: len(left)] == left
            and y > 0
            and target[y - 1] == "may"
        )
        if (
            early
            or ("soweth" in left and names[row] == "MAT 13 37")
            or a == "soweth"
            or same_place
        ):
            print("site", step, site, names[row], x, y, a, b, sep="\t")


def exclusions(binary: Path, material: str) -> None:
    """Repeat after removing whole related training rows and rebuilding both passes."""
    directory = binary.parent
    ids = refs("train")
    lines = (directory / "training").read_text(encoding="utf-8").splitlines()
    copy = directory / "shorter"
    for omitted in EXCLUSIONS:
        kept = [x for key, x in zip(ids, lines, strict=True) if key not in omitted]
        if len(kept) != len(ids) - len(omitted):
            raise ValueError("Unknown training exclusions")
        copy.write_text("\n".join(kept) + "\n", encoding="utf-8")
        process = subprocess.run(
            [binary, copy, "--inspect", "0", "-", "-"],
            input=material,
            text=True,
            capture_output=True,
            check=True,
        )
        label = " + ".join(sorted(omitted))
        for line in process.stderr.splitlines():
            if line.startswith(("link\t2\tsower\t", "link\t2\tlet\t")):
                print("retained", label, line[5:], sep="\t")
        rows = csv.DictReader(
            io.StringIO(process.stdout), delimiter="\t", quoting=csv.QUOTE_NONE
        )
        for (key, width), reply in zip(CASES, rows, strict=True):
            print(
                "exclude",
                label,
                key,
                width,
                reply["strong"],
                reply["ledger"].split()[0],
                sep="\t",
            )


def run(folder: Path) -> None:
    """Rebuild each evidence table after a global, single-pass deletion."""
    binary = compile_check(folder)
    inputs(EDITION, "dev", folder, complete=False)
    examples = cases()
    material = "".join(e.request for e in examples)
    for (key, cut), case in zip(CASES, examples, strict=True):
        print("reference", key, cut, case.desired, sep="\t")
    print("support    omission   pass   changed-A   changed-B   distinct rows")
    print("answer     omission   reference  cut   x   y   text  first step")
    for deletion in DROPS:
        label = " ".join(deletion)
        process = subprocess.run(
            [
                binary,
                folder / "training",
                "--inspect",
                *deletion,
                "sower",
                "soweth",
                "him",
                "may",
            ],
            input=material,
            text=True,
            capture_output=True,
            check=True,
        )
        answers = list(
            csv.DictReader(
                io.StringIO(process.stdout), delimiter="\t", quoting=csv.QUOTE_NONE
            )
        )
        fields = [s.split("\t") for s in process.stderr.splitlines()]
        if deletion[0] == "0":
            compare_full(examples, answers)
            explain(fields)
        for kind, step, a, b, *extra in fields:
            if kind == "link" and a in {"the", "that", "thy", "sower", "let"}:
                print("support", label, step, a, b, *extra, sep="\t")
        for stage in ("0", "1"):
            for old in ("let", "shall"):
                hits = {
                    line[5]
                    for line in fields
                    if line[:4] == ["site", stage, old, "may"]
                }
                print("rows", label, stage, old, "may", len(hits), sep="\t")
        for (key, width), reply in zip(CASES, answers, strict=True):
            if deletion[0] == "0":
                for method in ("seed", "pass"):
                    print(method, key, width, reply[method], sep="\t")
            print(
                "answer",
                label,
                key,
                width,
                reply["origin_a"],
                reply["origin_b"],
                reply["strong"],
                reply["ledger"].split()[0],
                sep="\t",
            )
    exclusions(binary, material)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as dest:
        run(Path(dest))

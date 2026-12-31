"""Copy the compact training evidence and selected contrasts without any raw text."""

from __future__ import annotations

import argparse
import shutil
from csv import DictReader
from hashlib import file_digest, sha256
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.revisions.spell.prepare import BASE
from ai.training.revisions.spell.produce import SETS, files
from ai.training.revisions.spell.validate import report

if TYPE_CHECKING:
    from ai.training.revisions.spell.produce import Files

RESULTS = Path(__file__).with_name("results")
MAIN = {
    "merged": ("revised", "control"),
    "partial": ("complete", "benchmark"),
    "initial": ("combined_run", "follow"),
    "split": ("once", "mark"),
    "join": ("apply", "mark"),
    "boundary": ("strict", "copy"),
}
EXTRA = {
    "merged": (("once", "control"), ("neighbor", "once"), ("revised", "neighbor")),
    "partial": (
        ("applied", "long"),
        ("edge_selected", "edge_start"),
        ("edge_selected", "edge_turn"),
        ("inward", "single"),
        ("outward", "single"),
        ("mask_residual", "mask_column"),
        ("joint", "support"),
        ("joint", "mirror"),
        ("joint", "letters"),
        ("counterpart", "forward"),
    ),
    "initial": (
        ("start", "follow"),
        ("start", "rare"),
        ("start", "end"),
        ("inner", "role"),
        ("combined_run", "combined"),
    ),
    "split": (("run", "once"), ("once", "skip"), ("joint", "inverse")),
    "join": (("apply", "common"), ("from_split", "common"), ("joint", "inverse")),
    "boundary": (("loose", "copy"), ("whole", "copy"), ("joint", "copy")),
}
TRAIN = (
    "totals",
    "scale",
    "orient",
    "orientation",
    "stability",
    "conflicts",
)
OTHER = (
    "coverage",
    "unconditional",
    "stability",
    "conflicts",
    "scales.late",
    "scales.glyphs",
)
BLIND = ("agreement", "blind", "population")
RAW_DEPENDENCIES = "70dc3b4df8146403d10a82e9a8b4264d79c61d793db996c6a677a424c07263f7"


def dependencies(source: Path, dest: Path) -> None:
    """Append a nonempty count while preserving every frozen field, including blanks."""
    raw = source.read_bytes()
    if sha256(raw).hexdigest() != RAW_DEPENDENCIES:
        raise ValueError("Dependency observations differ from the frozen table")
    header, *lines = raw.splitlines()
    rows = [header + b"\tessential_count"]
    for line in lines:
        pairs = line.rpartition(b"\t")[2]
        n = len(pairs.split(b",")) if pairs else 0
        rows.append(line + b"\t" + str(n).encode("ascii"))
    if b"".join(row.rpartition(b"\t")[0] + b"\n" for row in rows) != raw:
        raise ValueError("Publication changed a dependency observation")
    dest.write_bytes(b"\n".join(rows) + b"\n")


def train() -> None:
    """Publish the complete Start evidence and the observations used in the small demo."""
    folder = BASE["train"]
    letters = RESULTS / "letters"
    letters.mkdir(parents=True, exist_ok=True)
    for key in TRAIN:
        shutil.copyfile(folder / (key + ".tsv"), RESULTS / (key + ".tsv"))
    dependencies(folder / "dependencies.tsv", RESULTS / "dependencies.tsv")
    shutil.copyfile(folder / "inside.tsv", letters / "inside.tsv")
    with (
        (folder / "rules.tsv").open(encoding="utf-8") as source,
        (letters / "rules.tsv").open("w", encoding="utf-8") as out,
    ):
        for row in source:
            _, w, v, at, _, x, y, _ = row.rstrip("\n").split("\t")
            if w == v == at == "1" and len(x) == len(y) == 1:
                out.write(row)
    with (
        (folder / "initials.tsv").open(encoding="utf-8") as source,
        (letters / "initials.tsv").open("w", encoding="utf-8") as out,
    ):
        for row in source:
            if row.partition("\t")[0] in {"first", "subsequent", "inner", "role"}:
                out.write(row)


def short(paths: Files, dest: Path, *, full: bool) -> None:
    """Keep every main comparison and all methods over the full panel."""
    with (dest / "comparisons.tsv").open("w", encoding="utf-8") as out:
        for i, key in enumerate(MAIN):
            with (paths.dest / (key + ".counts.tsv")).open(encoding="utf-8") as src:
                head = next(src)
                if i == 0:
                    out.write("panel\t" + head)
                for line in src:
                    group, method, base, _ = line.split("\t", 3)
                    which = (method, base)
                    if (
                        group == "all"
                        or which == MAIN[key]
                        or (full and which in EXTRA[key])
                    ):
                        out.write(key + "\t" + line)
    with (
        (paths.dest / "scales.counts.tsv").open(encoding="utf-8") as src,
        (dest / "scales.tsv").open("w", encoding="utf-8") as out,
    ):
        out.write(next(src))
        for line in src:
            if line.split("\t", 2)[1] == "hidden":
                out.write(line)


def stability(paths: Files) -> None:
    """Check the original mask and the independent replay agree exactly."""
    with (paths.dest / "stability.tsv").open(encoding="utf-8") as f:
        original = {
            k["divide"]: k for k in DictReader(f, delimiter="\t") if k["order"] == "0"
        }
    rows = 0
    with (paths.dest / "scales.counts.tsv").open(encoding="utf-8") as f:
        for k in DictReader(f, delimiter="\t"):
            if (
                k["group"] == "hidden"
                and k["trial"] == "closure"
                and k["base"] == "round_one"
            ):
                other = original[k["divide"]]
                if any(
                    k[name] != other[name]
                    for name in ("changed", "win", "lose", "win6", "lose6")
                ):
                    raise ValueError("Mask replay differs")
                rows += 1
    if rows != len(original):
        raise ValueError("A nested sample is absent")


def archive(split: str) -> None:
    """List checksums of all aggregate counts and prediction ledgers for replay."""
    for kind in SETS:
        paths = files(split, kind)
        dest = RESULTS / split / kind
        dest.mkdir(parents=True, exist_ok=True)
        stability(paths)
        short(paths, dest, full=split == "test")
        other = OTHER
        if split == "test" and kind == "pairs":
            other = (*OTHER, *BLIND)
        for key in other:
            shutil.copyfile(paths.dest / (key + ".tsv"), dest / (key + ".tsv"))
        with (dest / "source.sha256").open("w", encoding="ascii") as out:
            for path in sorted(paths.dest.iterdir()):
                if path.name == "latest.scale.tsv" or not path.is_file():
                    continue
                if path.name.endswith(".counts.tsv"):
                    report(path)
                with path.open("rb") as f:
                    code = file_digest(f, "sha256").hexdigest()
                    print(code, path.name, sep="  ", file=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=("train", "dev", "test"))
    args = parser.parse_args()
    if args.role == "train":
        train()
    else:
        archive(args.role)

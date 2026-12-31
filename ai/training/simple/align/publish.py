"""Collect aggregate comparisons and the digests of the local answer ledgers."""

from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.align import addition, exchange, prepare

ANSWERS = ("positions", "addition", "transfer", "disjoint", "remainder", "unrestricted")
NONTRAIN = (*ANSWERS, "coincidence", "contributors", "reciprocal")


def continuity(stage: Path, part: str) -> None:
    """Require identical initial choices across all treatments and repeated rounds."""
    with (stage / f"{part}.direct.tsv").open(encoding="utf-8") as f:
        original = {
            (r["projection"], r["cohort"], r["from"]): tuple(
                int(r[k]) for k in ("n", "correct", "mutual", "mutual_correct")
            )
            for r in csv.DictReader(f, delimiter="\t")
            if r["group"] == "all" and r["method"] == "places"
        }
    with (stage / f"{part}.sequence.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["group"] != "all":
                continue
            key = row["projection"], row["cohort"], row["from"]
            if row["step"] == "1" and row["rule"] == "places":
                values = tuple(int(row[k]) for k in ("n", "before", "reserved", "hit"))
                if original[key] != values:
                    raise ValueError("Initial sequential choices changed")
            if not (int(row["hit"]) <= int(row["reserved"]) <= int(row["n"])):
                raise ValueError("Inconsistent reservations")
    if part == "train":
        return
    with (stage / f"{part}.remainder.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            key = row["projection"], row["cohort"], row["from"]
            values = tuple(int(row[k]) for k in ("n", "direct", "reserved", "correct"))
            if row["round"] == "1" and original[key] != values:
                raise ValueError("Initial removals changed")
    with (stage / f"{part}.disjoint.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            key = row["projection"], row["cohort"], row["from"]
            if row["group"] == "all" and original[key][0] != int(row["n"]):
                raise ValueError("Disjoint denominator changed")


def check(stage: Path, part: str) -> None:
    """Check totals across independently run stages of each experiment."""
    with (stage / f"{part}.direct.tsv").open(encoding="utf-8") as f:
        original = {
            (r["projection"], r["cohort"], r["from"]): (int(r["n"]), int(r["correct"]))
            for r in csv.DictReader(f, delimiter="\t")
            if r["group"] == "all" and r["method"] == "places"
        }
    if part == "train":
        return
    for source, rules in (
        ("addition", set(addition.RULES)),
        ("transfer", set(exchange.TRIALS)),
    ):
        with (stage / f"{part}.{source}.tsv").open(encoding="utf-8") as f:
            seen = set()
            for row in csv.DictReader(f, delimiter="\t"):
                key = row["projection"], row["cohort"], row["from"]
                if original[key] != (int(row["n"]), int(row["before"])):
                    raise ValueError("Comparison uses different questions")
                seen.add((key, row["rule"]))
                if row["rule"] == "original" and int(row["changed"]):
                    raise ValueError("Identity control differs")
                if (
                    source == "addition"
                    and row["rule"] not in {"expands", "permuted"}
                    and int(row["gain_omitted"])
                ):
                    raise ValueError("Fixed proposal experiment introduced candidates")
        if seen != {(key, rule) for key in original for rule in rules}:
            raise ValueError("Missing comparison")
    with (stage / f"{part}.positions.tsv").open(encoding="utf-8") as f:
        entries = {
            (r["projection"], r["cohort"], r["condition"], r["rule"]): r
            for r in csv.DictReader(f, delimiter="\t")
        }
    for index, row in entries.items():
        delta = float(row["above_reflected"]) - float(row["below_reflected"])
        control = entries[(*index[:3], "reflected")]
        if abs(float(row["credit"]) - float(control["credit"]) - delta) > 1e-6:
            raise ValueError("Paired position scores disagree")


def unrestricted(stage: Path, part: str) -> None:
    """Reconcile every direct cutoff control with the already verified primary report."""
    if part == "train":
        return
    with (stage / f"{part}.direct.tsv").open(encoding="utf-8") as f:
        prior = {
            (r["projection"], r["cohort"], r["method"]): (r["n"], r["correct"])
            for r in csv.DictReader(f, delimiter="\t")
            if r["group"] == "all" and r["from"] == "simple"
        }
    with (stage / f"{part}.unrestricted.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["group"] != "all":
                continue
            key = row["projection"], row["cohort"], row["rule"]
            if prior[key] != (row["n"], row["before"]):
                raise ValueError("Inconsistent full-inventory comparison")


def ledgers(part: str, folder: Path, stage: Path) -> None:
    """Verify and concatenate pre-grading digests without distributing raw prose."""
    files = [folder / "out" / f"{m}.sha256" for m in ("visible", "hidden")]
    files.append(folder / "sequence" / "results.sha256")
    files.extend(folder / "rivals" / f"{kind}.sha256" for kind in ("ballots", "length"))
    if part != "train":
        files.extend(folder / m / "results.sha256" for m in ANSWERS)
    with (stage / f"{part}.answers.sha256").open("w", encoding="utf-8") as out:
        for path in files:
            for row in path.read_text(encoding="utf-8").splitlines():
                digest, relative = row.split("  ", 1)
                p = Path(relative)
                if p.parent != path.parent:
                    raise ValueError("Unexpected answer path")
                with p.open("rb") as f:
                    if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                        raise ValueError("Ledger digest differs")
                print(row, file=out)


def collect(
    part: str, work: Path = prepare.WORK, dest: Path = prepare.HERE / "results"
) -> None:
    """Copy only aggregate rows, single-word exchanges and checksums."""
    folder = work / part
    files = {
        "direct": folder / "report.tsv",
        "sequence": folder / "sequence.tsv",
        "rivals": folder / "rivals" / "matched.tsv",
    }
    if part == "train":
        files["exchanges"] = work / "lexicon" / "lineage.tsv"
    else:
        files.update({s: folder / f"{s}.tsv" for s in NONTRAIN})
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=work) as d:
        stage = Path(d)
        for name, path in files.items():
            (stage / f"{part}.{name}.tsv").write_bytes(path.read_bytes())
        check(stage, part)
        continuity(stage, part)
        unrestricted(stage, part)
        ledgers(part, folder, stage)
        for p in stage.iterdir():
            p.replace(dest / p.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=prepare.PARTS)
    collect(parser.parse_args().part)

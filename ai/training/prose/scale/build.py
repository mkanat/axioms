"""Stream the ten projections and rebuild the live writing aids on each."""

from __future__ import annotations

import argparse
import csv
import shutil
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.combined.run import stamp
from ai.training.prose.run import compile_program, home
from ai.training.prose.scale.draw import digest
from ai.training.prose.scale.shared import DENOMINATORS, TAGS, folder, training

ORDER = tuple(f"{side}{n}" for side in "ab" for n in DENOMINATORS)
COLUMNS = ("tag", "articles", "empty", "paragraphs", "tokens", "spellings")
RAW = (
    "links/index/text",
    "links/index/starts",
    "links/index/counts",
    "links/index/positions",
    "links/index/words",
    "links/train.pages",
    "links/train.pages.idx",
    "prose/train/pages",
    "prose/train/letters",
    "prose/train/original",
)
PREPARED = (
    "prose/returns/bits",
    "prose/returns/earlier",
    "prose/returns/offset",
    "prose/literal/catalog/info",
    "prose/literal/catalog/entries",
    "prose/literal/catalog/sites",
)


def checked(path: Path, expected: list[Path]) -> None:
    """Check the complete set of files named by one run."""
    entries = []
    for line in path.read_text(encoding="utf-8").splitlines():
        wanted, name = line.split("  ", 1)
        p = Path(name)
        if digest(p) != wanted:
            raise ValueError(f"Modified file {p}")
        entries.append(p)
    if entries != expected:
        raise ValueError(f"Incomplete stamp {path}")


def inventory(base: Path, stage: Path, data: str) -> None:
    """Confirm that the halves partition the corpus and record all actual sizes."""
    header, *lines = data.splitlines()
    if tuple(header.split()) != COLUMNS:
        raise ValueError("Unexpected inventory format")
    counts = {}
    for line in lines:
        tag, *fields = line.split()
        counts[tag] = tuple(map(int, fields))
    if tuple(counts) != ORDER:
        raise ValueError("Projection order changed")
    both = tuple(a + b for a, b in zip(counts["a2"], counts["b2"], strict=True))
    vocab = base / "links" / "index"
    counts["full"] = (
        (folder(base) / "groups").stat().st_size,
        both[1],
        (vocab / "starts").stat().st_size // 4 - 1,
        (vocab / "positions").stat().st_size // 4,
        (vocab / "counts").stat().st_size // 4 - 2,
    )
    if counts["full"][:4] != both[:4]:
        raise ValueError("The halves do not add up")
    with (stage / "counts.tsv").open("w", encoding="ascii", newline="") as f:
        rows = csv.writer(f, delimiter="\t", lineterminator="\n")
        rows.writerow(COLUMNS)
        for tag in TAGS:
            rows.writerow((tag, *counts[tag]))


def filtered(base: Path, stage: Path) -> None:
    """Recode only observed positions. IDs of equal symbols stay identical."""
    dest = [stage / tag for tag in ORDER]
    for root in dest:
        (root / "links" / "index").mkdir(parents=True)
        (root / "prose" / "train").mkdir(parents=True)
    binary = compile_program("scale/filter", stage)
    result = subprocess.check_output(
        [binary, base, folder(base) / "groups", *dest], text=True
    )
    inventory(base, stage, result)
    print(result, end="", flush=True)
    for root in dest:
        for part in ("links/index/words", "prose/train/letters"):
            shutil.copyfile(base / part, root / part)


def projection_files(base: Path) -> list[Path]:
    """Give all projections stable paths in the same order."""
    files = [training(base, k) / name for k in ORDER for name in RAW]
    return [folder(base) / "counts.tsv", *files]


def project(base: Path) -> None:
    """Build each projected training index and seal every output before writing."""
    target = folder(base)
    checked(target / "groups.sha256", [target / "groups"])
    if any((target / tag).exists() for tag in ORDER):
        raise FileExistsError("Projection folders exist. Use check to verify them.")
    with TemporaryDirectory(dir=target) as tmp:
        stage = Path(tmp)
        filtered(base, stage)
        for part in (*ORDER, "counts.tsv"):
            (stage / part).replace(target / part)
        stamp(projection_files(base), stage / "projection.sha256")
        (stage / "projection.sha256").replace(target / "projection.sha256")


def prepare(base: Path, tags: list[str]) -> None:
    """Count returns and common endings anew from each draw alone."""
    target = folder(base)
    if not (target / "projection.sha256").exists():
        raise ValueError("Project the training positions first")
    start = time.monotonic()
    with TemporaryDirectory(dir=target) as tmp:
        work = Path(tmp)
        earlier = compile_program("returns/previous", work)
        ballot = compile_program("literal/catalog", work)
        for key in tags:
            where = training(base, key)
            ready = where / "ready.sha256"
            files = [where / k for k in PREPARED]
            if ready.exists():
                checked(ready, files)
                continue
            print("Preparing", key, round(time.monotonic() - start, 1), "s", flush=True)
            (where / "prose" / "returns").mkdir(exist_ok=True)
            subprocess.run([earlier, where], check=True)
            with TemporaryDirectory(dir=where) as scratch:
                draft = Path(scratch) / "catalog"
                draft.mkdir()
                subprocess.run([ballot, where, draft, "1", "1024"], check=True)
                output = where / "prose" / "literal" / "catalog"
                output.parent.mkdir(exist_ok=True)
                draft.replace(output)
            stamp(files, work / "ready.sha256")
            (work / "ready.sha256").replace(ready)
            print("Ready", key, round(time.monotonic() - start, 1), "s", flush=True)


def warm(base: Path, tags: list[str]) -> None:
    """Compile the identical live readers once and install a copy in each subset."""
    with TemporaryDirectory(dir=folder(base)) as tmp:
        work = Path(tmp)
        for name in ("live/inspect", "live/joint"):
            binary = compile_program(name, work)
            for tag in tags:
                if tag not in ORDER:
                    raise ValueError(tag)
                target = training(base, tag) / "prose" / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(binary, work / "run")
                (work / "run").replace(target)


def check(base: Path, tags: list[str]) -> None:
    """Check all projected inputs and selected writing tables."""
    target = folder(base)
    checked(target / "groups.sha256", [target / "groups"])
    checked(target / "projection.sha256", projection_files(base))
    for tag in tags:
        root = training(base, tag)
        checked(root / "ready.sha256", [root / k for k in PREPARED])
    print("Verified", len(tags), "prepared draws")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("project", "prepare", "check", "warm"))
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--tag", action="append", choices=ORDER)
    opts = p.parse_args()
    source = home(pilot=opts.pilot)
    keys = opts.tag or list(TAGS[:-1])
    if opts.action == "project":
        if opts.tag:
            p.error("Projection builds both ladders in one pass")
        project(source)
    elif opts.action == "warm":
        warm(source, keys)
    elif opts.action == "prepare":
        prepare(source, keys)
    else:
        check(source, keys)

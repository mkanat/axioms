"""Prepare English rows, keeping linked Tatoeba sentences in the same split."""

from __future__ import annotations

import argparse
import bz2
import hashlib
import itertools
import subprocess
from collections import Counter, defaultdict
from contextlib import ExitStack
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.prepare import ROOT, number

if TYPE_CHECKING:
    from collections.abc import Iterator

BASE = "https://downloads.tatoeba.org/exports/per_language/eng"
DEST = ROOT / "tatoeba"
MANIFEST = Path(__file__).with_suffix(".sha256")
ENGLISH = "eng_sentences_detailed.tsv.bz2"
DIRECT = "eng-eng_links.tsv.bz2"
SPLITS = ("train", "dev", "test")
FIELDS = ("txt", "ids", "owners", "groups")
type Sentences = dict[int, tuple[str, str]]
type Pairs = dict[tuple[int, int], int]


def digest(path: Path) -> str:
    """Return a file checksum without loading the file into memory."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def acquire(root: Path, *, fresh: bool) -> Path:
    """Verify the pinned export, or record all hashes for a separate, new run."""
    download = root / "download"
    download.mkdir(parents=True, exist_ok=True)
    actual: list[str] = []
    for row in MANIFEST.read_text(encoding="utf-8").splitlines():
        expected, name = row.split()
        path = download / name
        if not path.exists():
            subprocess.run(
                [
                    "curl",
                    "-fsSL",
                    "--retry",
                    "3",
                    "--remove-on-error",
                    f"{BASE}/{name}",
                    "-o",
                    str(path),
                ],
                check=True,
            )
        value = digest(path)
        if not fresh and expected != value:
            raise ValueError(f"Export has changed at {name}. See tatoeba.md.")
        actual.append(f"{value}  {name}\n")
    (root / "inputs.sha256").write_text("".join(actual), encoding="utf-8")
    return download


def english(path: Path) -> Sentences:
    """Keep each English ID once, with its spelling and contributor."""
    rows: Sentences = {}
    empty = 0
    with bz2.open(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            raw, language, text, owner, _, _ = line.rstrip("\n").split("\t")
            uid = int(raw)
            if language != "eng" or uid in rows:
                raise ValueError(f"Invalid English record at {raw}")
            words = tokenize(text)
            if words:
                rows[uid] = words, owner
            else:
                empty += 1
    print("English", len(rows), "empty", empty, flush=True)
    return rows


def links(path: Path) -> Iterator[tuple[int, int]]:
    """Read sentence IDs only, including for translations."""
    with bz2.open(path) as stream:
        for line in stream:
            a, b = line.split()
            yield int(a), int(b)


def shared(path: Path, rows: Sentences) -> Iterator[tuple[int, int]]:
    """Return pairs of English IDs sharing a translation in this language."""
    by_foreign: dict[int, list[int]] = defaultdict(list)
    for uid, foreign in links(path):
        if uid in rows:
            by_foreign[foreign].append(uid)
    for ids in by_foreign.values():
        if len(ids) > 1:
            yield from itertools.combinations(sorted(set(ids)), 2)


def evidence(download: Path, rows: Sentences, names: list[str]) -> Pairs:
    """Set bit zero for direct English links and one bit per shared language."""
    pairs: Pairs = {}
    absent: set[tuple[int, int]] = set()
    for a, b in links(download / DIRECT):
        if a not in rows or b not in rows:
            absent.add((min(a, b), max(a, b)))
        elif a != b:
            pairs[(min(a, b), max(a, b))] = 1
    print("Direct", len(pairs), "excluded missing ID", len(absent), flush=True)
    for i, name in enumerate(names, 1):
        bit = 1 << i
        for key in shared(download / name, rows):
            pairs[key] = pairs.get(key, 0) | bit
    print("Linked pairs", len(pairs), flush=True)
    return pairs


def words(text: str) -> str:
    """Fold case and strip punctuation, preserving token boundaries."""
    return " ".join(
        "".join(x for x in token if x.isalnum())
        for token in text.casefold().split()
        if token[0].isalnum()
    )


def groups(rows: Sentences, pairs: Pairs) -> dict[int, int]:
    """Connect duplicate rows and all linked pairs, using the least ID as root."""
    parent = {uid: uid for uid in rows}

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def join(a: int, b: int) -> None:
        left, right = find(a), find(b)
        parent[max(left, right)] = min(left, right)

    first: dict[str, int] = {}
    for uid, (text, _) in rows.items():
        join(uid, first.setdefault(words(text), uid))
    del first
    for a, b in pairs:
        join(a, b)
    for uid in rows:
        parent[uid] = find(uid)
    return parent


def split(group: int) -> str:
    """Reserve roughly a tenth of components each for development and test."""
    return {0: "dev", 1: "test"}.get(number(str(group)) % 10, "train")


def write(root: Path, rows: Sentences, pairs: Pairs, group: dict[int, int]) -> None:
    """Write aligned plain text files and a separate file of reference edges."""
    totals: dict[str, Counter[str]] = {s: Counter() for s in SPLITS}
    with ExitStack() as stack:
        files = {
            (s, field): stack.enter_context(
                (root / f"{s}.{field}").open("w", encoding="utf-8")
            )
            for s in SPLITS
            for field in (*FIELDS, "links")
        }
        for uid in sorted(rows):
            text, owner = rows[uid]
            gid = group[uid]
            part = split(gid)
            fields = (text, str(uid), owner, str(gid))
            for field, value in zip(FIELDS, fields, strict=True):
                files[(part, field)].write(value + "\n")
            stats = totals[part]
            stats["rows"] += 1
            stats["tokens"] += 1 + text.count(" ")
            stats["components"] += uid == gid
            stats["CK"] += owner == "CK"
        for a, b in sorted(pairs):
            if group[a] != group[b]:
                raise ValueError(f"Separated linked sentences {a} and {b}")
            part = split(group[a])
            mask = pairs[(a, b)]
            direct = mask & 1
            languages = (mask >> 1).bit_count()
            files[(part, "links")].write(f"{a}\t{b}\t{direct}\t{languages}\n")
            stats = totals[part]
            stats["pairs"] += 1
            stats["direct"] += direct
            stats["indirect"] += languages > 0
            stats["multiple"] += languages >= 2
            stats["direct_and_multiple"] += direct == 1 and languages >= 2
    for part in SPLITS:
        print(part, dict(totals[part]), flush=True)
    hashes = [
        f"{digest(path)}  {path.name}\n"
        for path in sorted(root / f"{s}.{f}" for s, f in files)
    ]
    (root / "outputs.sha256").write_text("".join(hashes), encoding="utf-8")


def audit(root: Path) -> None:
    """Check saved rows for leakage, repeated forms and group concentration."""
    seen: dict[str, int] = {}
    known: dict[int, int] = {}
    owners: Counter[str] = Counter()
    for part in SPLITS:
        counts: Counter[int] = Counter()
        edges: Counter[int] = Counter()
        previous = 0
        start = len(seen)
        with ExitStack() as stack:
            files = [
                stack.enter_context((root / f"{part}.{f}").open(encoding="utf-8"))
                for f in FIELDS
            ]
            for text, raw, owner, gid in zip(*files, strict=True):
                uid, group = int(raw), int(gid)
                if uid in known or uid <= previous or split(group) != part:
                    raise ValueError(f"Invalid ID or partition at {uid}")
                known[uid] = group
                previous = uid
                if group > uid or known.get(group) != group:
                    raise ValueError(f"Invalid component root at {uid}")
                if seen.setdefault(words(text), group) != group:
                    raise ValueError(f"Separated equal spellings at {uid}")
                counts[group] += 1
                owners[owner.rstrip("\n")] += 1
        with (root / f"{part}.links").open(encoding="utf-8") as stream:
            for row in stream:
                a, b, direct, languages = map(int, row.split())
                if a >= b or known[a] != known[b] or known[a] not in counts:
                    raise ValueError(f"Out-of-partition pair {a} and {b}")
                if direct not in {0, 1} or languages < 0 or not (direct or languages):
                    raise ValueError(f"Invalid link at {a} and {b}")
                edges[known[a]] += 1
        print(
            part,
            "distinct forms",
            len(seen) - start,
            "largest by rows",
            counts.most_common(1),
            "groups with links",
            len(edges),
            "largest by links",
            edges.most_common(1),
            flush=True,
        )
    print("Owner counts", owners.most_common(5), "unknown", owners[r"\N"])


def prepare(root: Path, *, fresh: bool) -> None:
    """Use only English text plus IDs to partition linked records."""
    download = acquire(root, fresh=fresh)
    names = [
        row.split()[1]
        for row in MANIFEST.read_text(encoding="utf-8").splitlines()
        if row.split()[1] not in {ENGLISH, DIRECT}
    ]
    rows = english(download / ENGLISH)
    pairs = evidence(download, rows, names)
    group = groups(rows, pairs)
    print("Largest components", Counter(group.values()).most_common(5), flush=True)
    write(root, rows, pairs, group)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--new-export",
        type=Path,
        help="Fetch this week's files in a new directory and record updated checksums.",
    )
    mode.add_argument(
        "--audit", type=Path, help="Check an existing prepared directory."
    )
    args = parser.parse_args()
    if args.audit:
        audit(args.audit)
    elif args.new_export:
        args.new_export.mkdir(parents=True, exist_ok=False)
        prepare(args.new_export, fresh=True)
    else:
        prepare(DEST, fresh=False)

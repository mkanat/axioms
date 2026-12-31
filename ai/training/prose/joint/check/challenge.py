"""Rerun the two writers after replacing every pilot suffix and renumbering unseen Masses."""

from __future__ import annotations

import shutil
import subprocess
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.joint.check.replay import (
    FILES,
    HERE,
    KEY,
    LITERAL,
    PILOT,
    REPLIES,
    ROW_BYTES,
    SCRATCH,
    WIDTH,
    read,
)
from ai.training.prose.literal.write import compile_writer, generate

type Window = tuple[int, ...]
type Mapping = dict[int, int]


def panels() -> list[Window]:
    """Discard text left of the eight-position limit and reverse unseen numbering."""
    known = {
        word: i
        for i, word in enumerate(
            (FILES / "index" / "words").read_text(encoding="utf-8").splitlines()
        )
    }
    held = list(read(FILES / "dev.txt"))
    unknown = list(dict.fromkeys(w for row in held for w in row if w not in known))
    for symbol in reversed(unknown):
        known[symbol] = len(known)
    out = []
    for row in held:
        words = tuple(known[w] for w in row)
        for cut in range(1, len(row) + 1):
            out.append(words[max(0, cut - WIDTH) : cut])
    return out


def replace(base: Path, prompts: list[Window], decoy: Window) -> Mapping:
    """Turn each original cut into a separate paragraph in a fresh text table."""
    target = base / "prose" / "dev"
    target.mkdir(parents=True)
    ids: array[int] = array("I", [0, 0])
    starts: array[int] = array("I")
    mapping: Mapping = {}
    order = range(len(prompts))
    for i in reversed(order) if decoy else order:
        n = len(ids) - len(starts) - 2
        starts.append(len(ids))
        ids.extend(prompts[i])
        ids.extend(decoy)
        ids.append(0)
        mapping[n + len(prompts[i]) - 1] = i
    starts.append(len(ids))
    (target / "text").write_bytes(ids.tobytes())
    (target / "starts").write_bytes(starts.tobytes())
    return mapping


def compare_literal(base: Path, mapping: Mapping) -> int:
    """Compare all fields except where using only the last eight changes the width."""
    prior = (PILOT / "prose" / "literal" / "dev.one").read_bytes()
    current = (base / "prose" / "literal" / "dev.one").read_bytes()
    shorter = 0
    for new, old in mapping.items():
        a, b = old * LITERAL.size, new * LITERAL.size
        (width,) = LITERAL.unpack_from(prior, a)
        if LITERAL.unpack_from(current, b) != (min(WIDTH, width),):
            raise ValueError(f"Different continuous width at cut {old}")
        if width > WIDTH:
            shorter += 1
        elif prior[a : a + LITERAL.size] != current[b : b + LITERAL.size]:
            raise ValueError(f"Different continuous ballot at cut {old}")
    return shorter


def compare_joint(path: Path, mapping: Mapping) -> int:
    """Ignore extra filler cuts and compare absence, offset and every recorded field."""
    prior = REPLIES.read_bytes()
    original = {
        KEY.unpack_from(prior, at)[0]: prior[at + 4 : at + ROW_BYTES]
        for at in range(0, len(prior), ROW_BYTES)
    }
    verified = 0
    with path.open("rb") as stream:
        while row := stream.read(ROW_BYTES):
            if len(row) != ROW_BYTES:
                raise ValueError("Partial ballot")
            new, _ = KEY.unpack_from(row)
            if new not in mapping:
                continue
            old = mapping[new]
            if original.pop(old, None) != row[4:]:
                raise ValueError(f"Different joint ballot at cut {old}")
            verified += 1
    if original:
        raise ValueError(f"Missing joint ballot at cut {min(original)}")
    return verified


def run() -> None:
    """Use independently altered pilot copies and the current C++ sources."""
    SCRATCH.mkdir(parents=True, exist_ok=True)
    prompts = panels()
    with TemporaryDirectory(dir=SCRATCH) as temp:
        root = Path(temp)
        literal = compile_writer(root)
        joint = root / "joint"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-pthread",
                "-O3",
                HERE.parent / "write.cpp",
                "-o",
                joint,
            ],
            check=True,
        )
        for tail in ((), (1_000_000_001, 1, 2, 3, 4, 5, 6)):
            with TemporaryDirectory(dir=root) as variant:
                base = Path(variant)
                mapping = replace(base, prompts, tail)
                shutil.copytree(FILES / "index", base / "links" / "index")
                (base / "prose" / "train").mkdir()
                shutil.copyfile(
                    PILOT / "prose" / "train" / "pages",
                    base / "prose" / "train" / "pages",
                )
                generate(literal, base, "dev", 1)
                out = base / "dev.rows"
                subprocess.run(
                    [joint, base, "dev", out, str(1 + bool(tail))], check=True
                )
                clipped = compare_literal(base, mapping)
                rows = compare_joint(out, mapping)
                print(
                    f"{len(tail)} decoys, {len(mapping)} cuts, {clipped} widths clipped, {rows} joint ballots"
                )


if __name__ == "__main__":
    run()

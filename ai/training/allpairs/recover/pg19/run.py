"""Reconstructibility on the complete PG-19 training collection."""

from __future__ import annotations

import argparse
import subprocess
from array import array
from pathlib import Path

from ai.training.allpairs.recover.residual import finish, read
from ai.training.allpairs.recover.run import SCRATCH, build, confirm
from ai.training.completion.index import ROOT

HERE = Path(__file__).parent
DATA = ROOT / "pg19"
TEXT = DATA / "index/text"
TAPE = SCRATCH / "proof.bin"


def save(name: str, content: str) -> None:
    """Write or verify one summary."""
    output = HERE / name
    if output.exists() and output.read_text(encoding="utf-8") != content:
        raise ValueError(f"Evidence changed for {output}")
    output.write_text(content, encoding="utf-8")


def base() -> None:
    """Check the input and measure the initial positive-key procedure."""
    save("pg19.sha256", confirm(DATA))
    exe = SCRATCH / "large"
    build(exe)
    result = subprocess.run(
        [exe, TEXT, "--save", SCRATCH / "pg19-base"],
        text=True,
        check=True,
        capture_output=True,
    )
    save("pg19.tsv", result.stdout)


def prove() -> None:
    """Reproduce the first four orders, emitting a compact proof."""
    exe = SCRATCH / "prover"
    build(exe, program="pg19/proof.cpp")
    result = subprocess.run(
        [exe, TEXT, TAPE], text=True, check=True, capture_output=True
    )
    if not (HERE / "pg19.tsv").read_text(encoding="utf-8").startswith(result.stdout):
        raise ValueError("Different removal counts")


def verify() -> None:
    """Check each step in reverse against the original bag and compare tails."""
    exe = SCRATCH / "verifier"
    build(exe, program="pg19/verify.cpp")
    output = SCRATCH / "verified.rows"
    result = subprocess.run(
        [exe, TEXT, TAPE, output], text=True, check=True, capture_output=True
    )
    if (SCRATCH / "pg19-base4.rows").read_bytes() != output.read_bytes():
        raise ValueError("Different residual")
    save("verified.tsv", result.stdout)


def compact(source: Path, dest: Path) -> None:
    """Give the remaining alphabet consecutive IDs and expand multiplicities."""
    bag = read(source)
    remap = {w: i + 1 for i, w in enumerate(sorted({w for row in bag for w in row}))}
    data = array("I", [0, 0])
    for row, copies in bag.items():
        data.extend(array("I", [*(remap[w] for w in row), 0]) * copies)
    dest.write_bytes(data.tobytes())


def resolve() -> None:
    """Read the remaining placements and solve only from their joint counts."""
    short = SCRATCH / "pg19-4.text"
    compact(SCRATCH / "verified.rows", short)
    search = SCRATCH / "extend-books"
    check = SCRATCH / "replay-books"
    build(search, program="extend.cpp")
    build(check, program="check/replay.cpp")
    final = SCRATCH / "pg19-replay.rows"
    replay = SCRATCH / "pg19-replay.check"
    trace = SCRATCH / "pg19-replay.trace"
    with trace.open("wb") as file:
        keys = subprocess.run(
            [search, short, "4", final, "--trace"],
            check=True,
            stdout=subprocess.PIPE,
            stderr=file,
        )
    with trace.open("rb") as file:
        result = subprocess.run(
            [check, short, "4", replay], check=True, stdin=file, stdout=subprocess.PIPE
        )
    if final.read_bytes() != replay.read_bytes():
        raise ValueError("Independent relative replay failed")
    save("keys.tsv", keys.stdout.decode("ascii"))
    header = "order2\tabsolute\trelative\tremoved_rows\tleft_rows\tleft_types\n"
    save("replay.tsv", header + result.stdout.decode("ascii"))
    left, possible, progress = finish(read(final), 4, absolute=False)
    if possible or left:
        raise ValueError("Unresolved candidate types")
    save("joint.tsv", "candidates\tforced\tpositive\n" + progress)


if __name__ == "__main__":
    steps = {"base": base, "prove": prove, "verify": verify, "resolve": resolve}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--step", choices=steps)
    args = parser.parse_args()
    for name, action in steps.items():
        if args.step is None or args.step == name:
            print(name, flush=True)
            action()

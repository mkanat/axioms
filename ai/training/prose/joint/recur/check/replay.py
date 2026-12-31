"""Verify the isolated prompts and all decisions on the small rehearsal."""

from __future__ import annotations

import shutil
import subprocess
from collections import Counter
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.joint.exchange.check.votes import RECORD
from ai.training.prose.joint.gap.check.replay import DECISION, PILOT, compile_cpp

from .interval import TRACE, comparisons, trace
from .reader import SILENCE, Archive, generate, openings

if TYPE_CHECKING:
    from ai.training.prose.joint.gap.check.replay import Words

    from .reader import Origin, Reading

FILE = Path(__file__).with_name("probe.cpp")
ROOT = PILOT.parent / "joint" / "recur"
WORK = ROOT / "check"
REPLY = Struct("<80I")
ONE = Struct("<8I")
DIRECT = Struct("<36I")
SIZE = ONE.size + DECISION.size + RECORD.size * 2 + DIRECT.size
METHODS = (
    "one_whole",
    "one_column",
    "gap_whole",
    "gap_column",
    "move_whole",
    "move_column",
)


def ballot(a: Reading) -> bytes:
    """Serialize separately elected ballots in the probe's field order."""
    v = a.one
    return b"".join(
        (
            ONE.pack(
                v.length,
                v.n,
                a.pages,
                v.whole,
                v.votes,
                v.column,
                v.first_votes,
                v.flags,
            ),
            DECISION.pack(*a.gap),
            RECORD.pack(*a.column) if a.column else bytes(RECORD.size),
            RECORD.pack(*a.whole) if a.whole else bytes(RECORD.size),
            DIRECT.pack(*(w for row in a.replies for w in row)),
        )
    )


def request(origin: Origin) -> bytes:
    """Only expose the Masses supplied to this single reading."""
    q = origin.prompt
    return Struct(f"<{len(q) + 3}I").pack(origin.number, origin.flags, len(q), *q)


def rename(x: int, first: int) -> int:
    """Permute unknown spellings into disjoint IDs with reversed order."""
    return SILENCE - x if first <= x < SILENCE else x


def perturb(case: Origin, row: Words, first: int) -> tuple[bytes, bytes]:
    """Change all unknown IDs and both control fields, preserving the expected reply."""
    altered = case._replace(prompt=tuple(rename(x, first) for x in case.prompt))
    fields = list(row)
    fields[0] ^= 0xAAAAAAAA
    fields[1] ^= 7
    for j in (5, *range(8, 80)):
        fields[j] = rename(fields[j], first)
    return request(altered), REPLY.pack(*fields)


def same(expected: bytes, saved: Path, stride: int) -> None:
    """Fail at the first differing byte, including missing records and trailing data."""
    data = saved.read_bytes()
    if len(expected) != len(data):
        raise ValueError(
            f"{saved.name} expected {len(expected)} bytes, saw {len(data)}"
        )
    if data != expected:
        pos = next(
            i for i, (a, b) in enumerate(zip(expected, data, strict=True)) if a != b
        )
        rec, byte = divmod(pos, stride)
        raise ValueError(f"{saved.name} differs in record {rec} at byte {byte}")


def isolate(base: Path) -> None:
    """Prepare training tables for the probe with no target material."""
    for part in ("links/index", "prose/train", "prose/literal/catalog"):
        (base / part).mkdir(parents=True)
    for part, names in (
        ("links/index", ("text", "starts", "counts", "positions")),
        ("prose/train", ("pages",)),
        ("prose/literal/catalog", ("info", "entries", "sites")),
    ):
        for name in names:
            shutil.copyfile(PILOT / part / name, base / part / name)


def observe(tally: Counter[str], row: Words, steps: dict[Words, Reading]) -> None:
    """Measure coverage and the arithmetic of each preserved transcript."""
    flags = row[1]
    tally["openings"] += 1
    tally["sample"] += flags & 1
    tally["first_whole"] += bool(flags & 2)
    tally["first_column"] += bool(flags & 4)
    tally["readings"] += len(steps)
    tally["marked_ballots"] += sum(
        int(bool(a.whole)) + int(bool(a.column)) for a in steps.values()
    )
    tally["confirmed_marks"] += row[6].bit_count()
    tally["same_origin"] += row[7].bit_count()
    for i, name in enumerate(METHODS):
        k = i * 6 + 8
        direct, generated = row[k : k + 6], row[k + 36 : k + 42]
        tally[f"changed_{name}"] += direct != generated
        tally["immediate_silence"] += generated[0] == SILENCE
        tally["immediate_end"] += not generated[0]
        tally["later_silence"] += generated[0] != SILENCE and SILENCE in generated
        tally["later_end"] += bool(generated[0]) and 0 in generated
        tally["active_steps"] += next(
            (j + 1 for j, x in enumerate(generated) if x in {0, SILENCE}), 6
        )


def pilot() -> None:
    """Verify prompt membership, intervening votes, and direct and repeated replies."""
    source = Archive(PILOT)
    inputs = openings(source, PILOT)
    tally: Counter[str] = Counter()
    challenges: list[tuple[bytes, bytes]] = []
    requests = bytearray()
    details = bytearray()
    replies = bytearray()
    traces = bytearray()
    shifted: list[tuple[str, ...]] = []
    for basis in inputs:
        steps: dict[Words, Reading] = {}
        row = generate(source, basis, steps)
        observe(tally, row, steps)
        traces.extend(TRACE.pack(*trace(basis, row, steps)))
        shifted.extend(comparisons(source, basis, row, steps, tally))
        challenges.append(perturb(basis, row, source.radix))
        replies.extend(REPLY.pack(*row))
        for q, reading in steps.items():
            requests.extend(request(basis._replace(prompt=q)))
            details.extend(ballot(reading))
    same(bytes(replies), ROOT / "pilot" / "replies", REPLY.size)
    same(bytes(traces), ROOT / "pilot" / "replies.trace", TRACE.size)
    saved = (ROOT / "pilot" / "intervals").read_text(encoding="utf-8").splitlines()[1:]
    if ["\t".join(q) for q in shifted] != saved:
        raise ValueError("Shifted votes differ")
    tally["intervals"] = len(shifted)
    probes(requests, details, challenges)
    for label, count in sorted(tally.items()):
        print(label, count)


def probes(
    requests: bytearray, details: bytearray, challenges: list[tuple[bytes, bytes]]
) -> None:
    """Compare with the C++ writer given only the isolated visible prompts."""
    WORK.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=WORK) as tmp:
        d = Path(tmp)
        isolate(d)
        exe = d / "probe"
        compile_cpp(FILE, exe)
        tasks = d / "tasks"
        tasks.write_bytes(requests)
        subprocess.run([exe, d, tasks, d / "votes", "0"], check=True)
        same(bytes(details), d / "votes", SIZE)
        sent, expected = zip(*reversed(challenges), strict=True)
        tasks.write_bytes(b"".join(sent))
        subprocess.run([exe, d, tasks, d / "perturbed", "1"], check=True)
        same(b"".join(expected), d / "perturbed", REPLY.size)


if __name__ == "__main__":
    pilot()

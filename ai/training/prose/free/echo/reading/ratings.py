"""Bind anonymous grades to the two separately assigned sets of displays."""

from __future__ import annotations

from collections import defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.echo.reading.packets import PROBES
from ai.training.prose.free.reading.checks import CHECKS, Display
from ai.training.prose.free.reading.ratings import Ratings, check_fixed, parse

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.echo.reading.packets import Study
    from ai.training.prose.free.reading.packets import Packet

PURPOSE = ("P", "D", "U")


class Readings(NamedTuple):
    """Two full readings and, when applicable, two purpose judgments."""

    main: Ratings
    focus: Ratings


def checked(text: str, name: str, views: list[Display]) -> list[str]:
    """Check format and fixed fields without selecting on any subjective grade."""
    if name.startswith("p"):
        grades = parse(text, len(views))
        for i, (view, grade) in enumerate(zip(views, grades, strict=True), 1):
            check_fixed(grade, view, i)
        return grades
    if not name.startswith("f"):
        raise ValueError("Unknown packet family")
    lines = text.splitlines()
    if len(lines) != len(views):
        raise ValueError(f"{len(lines)} rows, expected {len(views)}")
    result = []
    for i, row in enumerate(lines, 1):
        number, _, grade = row.partition("\t")
        if number != str(i) or grade not in PURPOSE:
            raise ValueError(f"Malformed row {i}")
        result.append(grade)
    return result


def manifest(study: Study) -> str:
    """Record counts and packet hashes before the readers begin."""
    return "".join(f"{p.name}\t{len(p.views)}\t{p.digest()}\n" for p in study.packets)


def verify(study: Study, folder: Path) -> None:
    """Check all assignments and the exact packet bytes before collection."""
    if (folder / "assignment.tsv").read_bytes() != study.assignment().encode():
        raise ValueError("Changed method assignment")
    if (folder / "manifest.tsv").read_bytes() != manifest(study).encode():
        raise ValueError("Changed packet manifest")
    for p in study.packets:
        data = (folder / "packets" / f"{p.name}.tsv").read_bytes()
        if p.text().encode() != data:
            raise ValueError(("Changed packet", p.name))


def create(study: Study, folder: Path) -> None:
    """Keep already dispatched work intact when rehearsing or resuming."""
    inputs = folder / "packets"
    answers = folder / "answers"
    inputs.mkdir(parents=True, exist_ok=True)
    answers.mkdir(exist_ok=True)
    if any(answers.iterdir()) or (folder / "ratings.tsv").exists():
        verify(study, folder)
        return
    for p in study.packets:
        (inputs / f"{p.name}.tsv").write_text(p.text(), encoding="utf-8")
    (folder / "manifest.tsv").write_text(manifest(study), encoding="ascii")
    (folder / "assignment.tsv").write_text(study.assignment(), encoding="ascii")
    verify(study, folder)


def status(folder: Path) -> None:
    """Check only completeness, packet integrity, order and syntax."""
    missing = []
    invalid = []
    rows = (folder / "manifest.tsv").read_text(encoding="ascii").splitlines()
    for record in rows:
        name, size, digest = record.split("\t")
        raw = (folder / "packets" / f"{name}.tsv").read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError(("Changed packet", name))
        views = [Display(*line.split("\t")[1:]) for line in raw.decode().splitlines()]
        if len(views) != int(size):
            raise ValueError(("Incorrect packet size", name))
        try:
            text = (folder / "answers" / f"{name}.tsv").read_text(encoding="ascii")
            checked(text, name, views)
        except FileNotFoundError:
            missing.append(name)
        except ValueError as exc:
            invalid.append(name)
            print(name, exc)
    print(len(rows), "packets", len(missing), "missing", len(invalid), "invalid")
    if missing:
        print("Missing", *missing)


def archive(study: Study, folder: Path) -> str:
    """Bind every complete packet to its original order and concealed checks."""
    verify(study, folder)
    lines = [f"assignment\t{study.digest()}"]
    for p in study.packets:
        answers = (folder / "answers" / f"{p.name}.tsv").read_text(encoding="ascii")
        codes = checked(answers, p.name, p.views)
        lines.append(f"{p.name}\t{p.digest()}\t{' '.join(codes)}")
    return "\n".join(lines) + "\n"


def unpack(
    study: Study, entries: list[tuple[Packet, list[str]]], *, focus: bool
) -> Ratings:
    """Count each distinct item once, retaining the two separate readings."""
    controls = {c.display: c for c in (PROBES if focus else CHECKS)}
    expected = {
        view for (*_, offset), view in study.views.items() if (offset < 0) == focus
    }
    result: dict[Display, list[str]] = defaultdict(list)
    checks = []
    for packet, grades in entries:
        if packet.name.startswith("f") != focus:
            continue
        for view, code in zip(packet.views, grades, strict=True):
            if view in controls:
                checks.append((controls[view], code))
            else:
                result[view].append(code)
    if result.keys() != expected or any(len(g) != 2 for g in result.values()):
        raise ValueError("Incomplete double reading")
    return Ratings({v: (a, b) for v, (a, b) in result.items()}, checks)


def recover(study: Study, text: str) -> Readings:
    """Reproduce the original assignments before associating grades and writers."""
    lines = text.splitlines()
    if not lines or lines[0] != f"assignment\t{study.digest()}":
        raise ValueError("Changed assignment")
    entries = []
    for packet, line in zip(study.packets, lines[1:], strict=True):
        name, digest, raw = line.split("\t")
        if name != packet.name or digest != packet.digest():
            raise ValueError(("Packet mismatch", packet.name))
        rows = "\n".join(f"{i}\t{g}" for i, g in enumerate(raw.split(" "), 1))
        entries.append((packet, checked(rows, name, packet.views)))
    return Readings(
        unpack(study, entries, focus=False), unpack(study, entries, focus=True)
    )

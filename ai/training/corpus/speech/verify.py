"""Compare prepared turns with the independent text and metadata exports."""

from __future__ import annotations

import hashlib
import tarfile
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.speech.prepare import DEST, EXT, SPLITS, archive, turns

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from ai.training.corpus.speech.prepare import Turn


class Check(NamedTuple):
    """Retain only what the publisher's alternative files can corroborate."""

    digest: bytes
    speaker: str
    role: str


def digest(text: str) -> bytes:
    """Compare full strings including case and punctuation in bounded memory."""
    return hashlib.sha256(text.encode()).digest()


def tally(t: Turn, previous: Turn | None, stats: Counter[str]) -> None:
    """Report structural availability of contiguous changes of identified speaker."""
    stats["turns"] += 1
    stats["tokens"] += len(t.words)
    stats["segments"] += t.segments
    stats["unknown"] += t.speaker == "-"
    if not t.words or t.segments < 1:
        raise ValueError(f"Empty turn {t.turn}")
    if previous is None or previous.debate != t.debate:
        if not t.gap or (previous and previous.debate >= t.debate):
            raise ValueError(f"Section boundary or order error at {t.turn}")
        stats["sections"] += 1
    elif t.gap:
        stats["interruption"] += 1
    elif t.speaker != "-" and previous.speaker not in {"-", t.speaker}:
        stats["switch"] += 1
        stats["after_question"] += previous.words[-1] == "?"


def check_years(part: str, destination: Path) -> None:
    """Check that annual files concatenate exactly to the declared split."""
    for ext in EXT:
        joined = hashlib.sha256()
        for year in SPLITS[part]:
            with (destination / "years" / f"{year}.{ext}").open("rb") as rows:
                while chunk := rows.read(1024 * 1024):
                    joined.update(chunk)
        with (destination / f"{part}.{ext}").open("rb") as source:
            if hashlib.file_digest(source, "sha256").digest() != joined.digest():
                raise ValueError(f"Annual files disagree with {part}.{ext}")


def inspect(
    part: str,
    destination: Path,
    checks: dict[str, Check],
    training: set[bytes],
    known: set[str],
) -> None:
    """Verify row alignment, order and partition independently of the TEI reader."""
    check_years(part, destination)
    stats: Counter[str] = Counter()
    speakers: set[str] = set()
    previous = None
    order: Counter[str] = Counter()
    with (destination / f"{part}.roles").open(encoding="utf-8") as roles:
        for t, line in zip(turns(part, destination), roles, strict=True):
            key, role, _, _ = line.rstrip("\n").split("\t")
            day = f"{t.date}-{t.chamber}"
            order[day] += 1
            if (
                int(t.date[:4]) not in SPLITS[part]
                or not t.debate.startswith(day + ".")
                or key != t.turn
                or key in checks
                or key != f"ParlaMint-GB_{day}.u{order[day]}"
            ):
                raise ValueError(f"Unexpected ID, partition or order at {t.turn}")
            tally(t, previous, stats)
            previous = t
            if t.speaker != "-":
                speakers.add(t.speaker)
                if part != "train" and t.speaker not in known:
                    stats["new_speaker_turns"] += 1
            stats["chairs"] += role == "chair"
            text = " ".join(t.words)
            checks[key] = Check(digest(text), t.speaker, role)
            folded = digest(text.casefold())
            if part == "train":
                training.add(folded)
            elif folded in training:
                stats["whole_train_repeats"] += 1
    if part == "train":
        known.update(speakers)
    else:
        stats["new_speakers"] = len(speakers - known)
    print(
        part,
        len(order),
        "meetings with turns,",
        len(speakers),
        "speakers,",
        dict(stats),
        flush=True,
    )


def check_text(rows: Iterable[bytes], checks: dict[str, Check]) -> None:
    """Consume one independent publisher text row per turn, exactly once."""
    for raw in rows:
        key, text = raw.decode().split("\t", 1)
        if checks.pop(key).digest != digest(tokenize(text)):
            raise ValueError(f"Text disagreement at {key}")


def check_roles(
    rows: Iterable[bytes], checks: dict[str, Check], speakers: dict[str, str]
) -> None:
    """Verify equality and inequality of speaker IDs and the supplied chair flag."""
    labels = {"Regular": "regular", "Chairperson": "chair"}
    lines = iter(rows)
    header = next(lines).decode().rstrip("\n").split("\t")
    fields = [header.index(name) for name in ("ID", "Speaker_role", "Speaker_ID")]
    for raw in lines:
        columns = raw.decode().rstrip("\n").split("\t")
        key, role, who = (columns[i] for i in fields)
        t = checks.pop(key)
        if (
            labels[role] != t.role
            or (who == "-") != (t.speaker == "-")
            or speakers.setdefault(t.speaker, who) != who
        ):
            raise ValueError(f"Speaker or role disagreement at {key}")


def verify(destination: Path = DEST) -> None:
    """Require both release exports to cover the prepared TEI rows exactly."""
    path = archive(destination)
    plain: dict[str, Check] = {}
    training: set[bytes] = set()
    known: set[str] = set()
    for part in SPLITS:
        inspect(part, destination, plain, training, known)
    if len(plain) != 670_912:
        raise ValueError("Unexpected number of turns")
    roles = plain.copy()
    speakers: dict[str, str] = {}
    with tarfile.open(path, "r|gz") as source:
        for item in source:
            if not item.name.startswith("ParlaMint-GB.txt/") or not item.isfile():
                continue
            if not item.name.endswith(("-commons.txt", "-lords.txt", "-meta-en.tsv")):
                continue
            rows = source.extractfile(item)
            if rows is None:
                raise ValueError(f"Cannot read {item.name}")
            if item.name.endswith(".txt"):
                check_text(rows, plain)
            else:
                check_roles(rows, roles, speakers)
    if plain or roles or len(speakers) != 1952 or len(set(speakers.values())) != 1952:
        raise ValueError("Inconsistent turn coverage or speaker mapping")
    print("All turns and speaker identifiers verified")


if __name__ == "__main__":
    verify()

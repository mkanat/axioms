"""Prepare chronological English parliamentary turns from ParlaMint-GB 5.0."""

from __future__ import annotations

import hashlib
import re
import shutil
import subprocess
import tarfile
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple
from xml.etree import ElementTree as ET  # ruff: ignore[suspicious-xml-etree-import] - pinned archive digest

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterator

DEST = ROOT / "speech"
ARCHIVE = "ParlaMint-GB.tgz"
URL = (
    "https://www.clarin.si/repository/xmlui/bitstream/handle/11356/2004/"
    "ParlaMint-GB.tgz?sequence=14&isAllowed=y"
)
SHA256 = "6ca899e53b94b93025dca6ffb7d7310d54d55092ad7c42b66a056023ce7f76ac"
XML_ID = "{http://www.w3.org/XML/1998/namespace}id"
DAY = re.compile(
    r"ParlaMint-GB\.TEI/(\d{4})/ParlaMint-GB_(\1-\d{2}-\d{2}-(?:lords|commons))\.xml"
)
SPLITS = {
    "train": range(2015, 2021),
    "dev": range(2021, 2022),
    "test": range(2022, 2023),
}
EXT = ("txt", "ids", "meta", "roles")


class Turn(NamedTuple):
    """One case-preserving source utterance, with zero-based row in this part."""

    row: int
    date: str
    chamber: str
    debate: str
    speaker: str
    turn: str
    gap: bool
    segments: int
    words: tuple[str, ...]


def turns(part: str, destination: Path = DEST) -> Iterator[Turn]:
    """Read a split or individual year, excluding all reference annotations."""
    path = (destination / "years" if part.isdigit() else destination) / part
    with (
        path.with_suffix(".txt").open(encoding="utf-8") as text,
        path.with_suffix(".ids").open(encoding="utf-8") as ids,
        path.with_suffix(".meta").open(encoding="utf-8") as meta,
    ):
        for i, (line, key, info) in enumerate(zip(text, ids, meta, strict=True)):
            date, chamber, debate, speaker, turn, gap, count = info.rstrip("\n").split(
                "\t"
            )
            if key.rstrip("\n") != debate or gap not in {"0", "1"}:
                raise ValueError(f"{path} has inconsistent metadata at row {i}")
            yield Turn(
                i,
                date,
                chamber,
                debate,
                speaker,
                turn,
                gap == "1",
                int(count),
                tuple(line.split()),
            )


def verify_digest(path: Path) -> None:
    """Require the exact archive before reading XML or any member."""
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA256:
            raise ValueError(f"Unexpected archive contents in {path}")


def archive(destination: Path) -> Path:
    """Download once, checking the digest on both fresh and cached copies."""
    destination.mkdir(exist_ok=True, parents=True)
    path = destination / ARCHIVE
    if path.exists():
        verify_digest(path)
    else:
        with TemporaryDirectory(dir=destination) as tmp:
            stage = Path(tmp) / ARCHIVE
            subprocess.run(
                [
                    "curl",
                    "-fsSL",
                    "--retry",
                    "3",
                    "--remove-on-error",
                    "--max-filesize",
                    "545300967",
                    URL,
                    "-o",
                    stage,
                ],
                check=True,
            )
            verify_digest(stage)
            stage.replace(path)
    return path


def meetings(path: Path, store: Path) -> list[Path]:
    """Spool daily chamber files in the archive for chronological reading."""
    with tarfile.open(path, "r|gz") as source:
        for item in source:
            match = DAY.fullmatch(item.name)
            if not match or not item.isfile():
                continue
            xml = source.extractfile(item)
            if xml is None:
                raise ValueError(f"Missing {item.name}")
            with (store / match[2]).open("xb") as target:
                shutil.copyfileobj(xml, target)
    days = sorted(store.iterdir())
    if len(days) != 2209:
        raise ValueError(f"Unexpected meeting count {len(days)}")
    return days


def section_records(
    section: ET.Element, debate: str, speakers: dict[str, str]
) -> Iterator[tuple[str, str, str, str]]:
    """Do not join turns across a new section, heading or editorial note."""
    date, chamber = debate.partition(".")[0].rsplit("-", 1)
    section_type = section.attrib["type"]
    heading = tokenize(section.findtext("{*}head", ""))
    gap = True
    for item in section:
        if item.tag.endswith(("}note", "}head")):
            gap = True
            continue
        if not item.tag.endswith("}u") or not len(item):
            raise ValueError(f"Unexpected markup in {debate}")
        turn = item.attrib[XML_ID]
        speaker = "-"
        if who := item.get("who"):
            speaker = speakers.setdefault(who, f"s{len(speakers) + 1:04d}")
        text = tokenize(" ".join(seg.text or "" for seg in item))
        role = item.attrib["ana"].partition(" ")[0].removeprefix("#")
        meta = (
            f"{date}\t{chamber}\t{debate}\t{speaker}\t{turn}\t{int(gap)}\t{len(item)}"
        )
        roles = f"{turn}\t{role}\t{section_type}\t{heading}"
        yield text, debate, meta, roles
        gap = False


def records(
    file: Path, speakers: dict[str, str]
) -> Iterator[tuple[str, str, str, str]]:
    """Keep original section ordinals and mark any intervening editorial material."""
    day = file.name
    root = ET.fromstring(file.read_bytes())  # ruff: ignore[suspicious-xml-element-tree-usage] - pinned archive digest
    body = root.find(".//{*}body")
    if body is None or root.attrib[XML_ID] != f"ParlaMint-GB_{day}":
        raise ValueError(f"Inconsistent TEI header for {day}")
    count = 0
    for ordinal, section in enumerate(body, 1):
        for row in section_records(section, f"{day}.{ordinal:04d}", speakers):
            yield row
            count += 1
    measure = root.find(".//{*}measure[@unit='speeches']")
    if measure is None or int(measure.attrib["quantity"]) != count:
        raise ValueError(f"Inconsistent speech count in {day}")


def prepare(destination: Path = DEST) -> None:
    """Mirror whole years and their chronological concatenations, with no filtering."""
    path = archive(destination)
    (destination / "years").mkdir(exist_ok=True)
    speakers: dict[str, str] = {}
    stats: Counter[str] = Counter()
    with TemporaryDirectory(dir=destination) as tmp:
        stage = Path(tmp)
        files = meetings(path, stage)
        with ExitStack() as outputs:
            streams = {
                (name, ext): outputs.enter_context(
                    (stage / f"{name}.{ext}").open("w", encoding="utf-8")
                )
                for name in [
                    *SPLITS,
                    *(str(y) for years in SPLITS.values() for y in years),
                ]
                for ext in EXT
            }
            for file in files:
                year = file.name[:4]
                part = next(
                    name for name, years in SPLITS.items() if int(year) in years
                )
                for fields in records(file, speakers):
                    for ext, value in zip(EXT, fields, strict=True):
                        streams[(part, ext)].write(value + "\n")
                        streams[(year, ext)].write(value + "\n")
                    stats[part] += 1
                    stats[part + "_tokens"] += len(fields[0].split())
        print(dict(stats), flush=True)
        if sum(stats[part] for part in SPLITS) != 670_912 or len(speakers) != 1951:
            raise ValueError("Incomplete release")
        for part, years in SPLITS.items():
            for ext in EXT:
                name = f"{part}.{ext}"
                (stage / name).replace(destination / name)
                for year in years:
                    name = f"{year}.{ext}"
                    (stage / name).replace(destination / "years" / name)


if __name__ == "__main__":
    prepare()

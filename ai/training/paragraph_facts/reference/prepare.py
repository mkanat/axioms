"""Separate subject names from independent reference answers before prediction."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from dataclasses import dataclass
from http.client import HTTPSConnection
from pathlib import Path
from typing import Required, TypedDict
from urllib.parse import unquote

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.prepare import ROOT

HERE = Path(__file__).parent
PRIVATE = ROOT / "paragraph_facts" / "reference"
SOURCE = "98b25d869ff07cd5e7af81784c841d68ee24ce906a5c4f2d66d135f9aeb81835"
OUTPUTS = {
    "people.tsv": "0f2a2b4859c377108be8d7fed2404faf6880f1526dd086ea881f0ce870699d19",
    "titles.tsv": "e667d6406d0a7dfe2ebbcaf6105157501411b25b483f4dac3a8cb1e50d8d6f56",
    "answers.tsv": "2e46efff099bde5c623da2601d8e30fe710d499c1acce9abbd4f22efebd991cc",
}
WIKI = "https://en.wikipedia.org/wiki/"


class Event(TypedDict, total=False):
    """Date and individual place fields from the API."""

    date: str
    place: dict[str, dict[str, str]]


class Record(TypedDict, total=False):
    """Only the fields used to select and score a laureate."""

    id: Required[str]
    orgName: dict[str, str]
    knownName: dict[str, str]
    fullName: dict[str, str]
    wikipedia: Required[dict[str, str]]
    birth: Event
    death: Event


@dataclass(frozen=True)
class Entry:
    """A person's public name forms and the separate scoring fields."""

    number: str
    known: str
    full: str
    title: str
    answers: tuple[str, ...]


def records(path: Path) -> list[Record]:
    """Check the live response or a cached copy before using any records."""
    if path.exists():
        data = path.read_bytes()
    else:
        api = HTTPSConnection("api.nobelprize.org", timeout=90)
        try:
            api.request("GET", "/2.1/laureates?limit=2000")
            response = api.getresponse()
            if response.status != 200:
                raise ValueError(f"Unexpected API status {response.status}")
            data = response.read()
        finally:
            api.close()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SOURCE:
        raise ValueError(f"Reference snapshot changed (SHA-256 {digest})")
    payload = json.loads(data)
    rows: list[Record] = payload["laureates"]
    meta = payload["meta"]
    if meta["offset"] != 0 or meta["count"] != len(rows):
        raise ValueError("Incomplete API page")
    if len({int(row["id"]) for row in rows}) != len(rows):
        raise ValueError("Repeated laureate ID")
    if not path.exists():
        path.write_bytes(data)
    return rows


def folded(text: str) -> str:
    """Match the case-insensitive token sequence used for evaluation."""
    return tokenize(text).casefold()


def earlier() -> dict[str, set[str]]:
    """Include date demonstrations and both sets of chain creators."""

    def lines(name: str) -> list[str]:
        return (HERE.parents[1] / name).read_text(encoding="utf-8").splitlines()

    suffix = " was born in the city of"
    panels: dict[str, set[str]] = {}
    for group, index in (("names/questions", 1), ("phrasing/prompts", 0)):
        prompts = (line.split("\t")[index] for line in lines(group + ".tsv"))
        panels[group] = {
            folded(prompt.removesuffix(suffix))
            for prompt in prompts
            if prompt.endswith(suffix)
        }
    for group, field in (
        ("relations/panel/composers.demos", "title"),
        ("relations/panel/composers.answers", "title"),
        ("relations/panel/people.answers", "title"),
        ("relations/panel/films.answers", "first"),
        ("relations/panel/novels.answers", "first"),
        ("chains/panel/films.answers", "person"),
        ("chains/panel/novels.answers", "person"),
    ):
        header, *rows = lines(group + ".tsv")
        index = header.split("\t").index(field)
        panels[group] = {folded(row.split("\t")[index]) for row in rows}
    return panels


def year(event: Event) -> str:
    """Allow an unknown month or day, but require a complete four-digit year."""
    part = event.get("date", "").partition("-")[0]
    return part if re.fullmatch(r"[1-9][0-9]{3}", part) else ""


def clean(city: str) -> str:
    """Use only the label before the first comma or parenthetical detail."""
    return city.partition(",")[0].partition("(")[0].strip()


def new_subject(
    row: Record, panels: dict[str, set[str]], counts: Counter[str]
) -> tuple[str, str, str] | None:
    """Compare only exact name forms supplied by the API to earlier panels."""
    known = row.get("knownName", {}).get("en", "")
    full = row.get("fullName", {}).get("en", "")
    url = row["wikipedia"]["english"]
    if not url.startswith(WIKI):
        raise ValueError("Expected an English Wikipedia URL")
    title = unquote(url.removeprefix(WIKI)).replace("_", " ")
    forms = set(map(folded, (known, full, title))) - {""}
    prior = [key for key, names in panels.items() if names & forms]
    if prior:
        counts["earlier subject"] += 1
        counts.update(prior)
        return None
    counts["distinct full name"] += folded(full) != folded(known)
    counts["distinct title"] += folded(title) not in {folded(known), folded(full)}
    counts["known trimmed"] += known != known.strip()
    counts["full trimmed"] += full != full.strip()
    return known.strip(), full.strip(), title


def city_counts(
    raw: list[str],
    cities: list[str],
    modern: list[str],
    aliases: list[str],
    counts: Counter[str],
) -> None:
    """Measure each transformation among retained records only."""
    for i, role in enumerate(("birth", "death")):
        counts[f"{role} clean"] += raw[i] != cities[i]
        counts[f"{role} now supplied"] += bool(aliases[i])
        counts[f"{role} now clean"] += modern[i] != aliases[i]
        counts[f"{role} now differs"] += bool(aliases[i]) and folded(
            aliases[i]
        ) != folded(cities[i])
    first = {folded(cities[0]), folded(aliases[0])}
    last = {folded(cities[1]), folded(aliases[1])}
    counts["overlap with modern aliases"] += bool((first & last) - {""})


def select(
    rows: list[Record], panels: dict[str, set[str]], counts: Counter[str]
) -> list[Entry]:
    """Keep all qualifying people in ID order without consulting corpus coverage."""
    selected: list[Entry] = []
    for row in sorted(rows, key=lambda item: int(item["id"])):
        if "orgName" in row:
            counts["organization"] += 1
            continue
        birth, death = row.get("birth", {}), row.get("death", {})
        first, last = year(birth), year(death)
        if not first or not last:
            counts["missing birth year" if not first else "missing death year"] += 1
            continue
        if int(last) > 2022:
            counts["after 2022"] += 1
            continue
        places = [birth.get("place", {}), death.get("place", {})]
        raw = [p.get("city", {}).get("en", "") for p in places]
        cities = list(map(clean, raw))
        start, end = map(folded, cities)
        if not start or not end:
            counts["missing birth city" if not start else "missing death city"] += 1
            continue
        if start == end:
            counts["same city"] += 1
            continue
        names = new_subject(row, panels, counts)
        if names is None:
            continue
        modern = [p.get("cityNow", {}).get("en", "") for p in places]
        aliases = list(map(clean, modern))
        city_counts(raw, cities, modern, aliases, counts)
        answers = (first, last, *cities, *raw, *aliases, *modern)
        selected.append(Entry(row["id"], *names, answers))
    return selected


def write(path: Path, rows: list[tuple[str, ...]]) -> None:
    """Write headerless UTF-8 TSV and report its digest without printing labels."""
    if any(re.search(r"[\t\r\n]", value) for row in rows for value in row):
        raise ValueError("Invalid TSV field")
    data = "".join("\t".join(row) + "\n" for row in rows).encode()
    digest = hashlib.sha256(data).hexdigest()
    if digest != OUTPUTS[path.name]:
        raise ValueError(f"Unexpected {path.name} (SHA-256 {digest})")
    if not path.exists() or path.read_bytes() != data:
        path.write_bytes(data)
    print(digest, path)


def main() -> None:
    """Write the two public name tables separately from the held-out answers."""
    PRIVATE.mkdir(exist_ok=True, parents=True)
    rows = records(PRIVATE / "laureates.json")
    panels = earlier()
    print(len(rows), "records,", len(set.union(*panels.values())), "prior names")
    counts: Counter[str] = Counter()
    selected = select(rows, panels, counts)
    print(dict(sorted(counts.items())))
    print(len(selected), "selected")
    write(HERE / "people.tsv", [(e.number, e.known, e.full) for e in selected])
    write(HERE / "titles.tsv", [(e.number, e.title) for e in selected])
    write(PRIVATE / "answers.tsv", [(e.number, *e.answers) for e in selected])


if __name__ == "__main__":
    main()

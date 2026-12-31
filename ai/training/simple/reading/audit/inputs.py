"""Recheck the opening screen and both upstream ledgers from the original rows."""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator

DATA = Path("tmp/symbols/simple")
PARTS = ("train", "calibrate", "dev", "reserve", "test")
TITLES = ("same", "different")
WRITERS = ("copy", "target", "base", "paired")
type Display = tuple[str, ...]
type Reply = tuple[str, str] | None
type Choices = dict[tuple[str, int], dict[str, Reply]]


class Opening(NamedTuple):
    """The two original strings and an independently checked repetition flag."""

    source: str
    simple: str
    clean: bool


class Item(NamedTuple):
    """One selected article and every option, including abstentions."""

    address: str
    group: str
    options: dict[str, Display | None]


type Pages = dict[str, Opening]
type Panels = dict[str, list[Item]]


def draw(*keys: object) -> bytes:
    """Apply the specified shuffle salt with tab-separated keys."""
    return sha256(("simple-read-v1\t" + "\t".join(map(str, keys))).encode()).digest()


def lines(path: Path) -> Iterator[str]:
    """Read strictly LF-delimited UTF-8, preserving all other Unicode characters."""
    with path.open("rb") as data:
        for row in data:
            if not row.endswith(b"\n") or b"\r" in row:
                raise ValueError(f"Noncanonical line in {path}")
            yield row[:-1].decode()


def corpus(part: str, title: str, table: str) -> Iterator[str]:
    """Locate a single corpus file by its split and title cohort."""
    root = DATA if title == "same" else DATA / title
    return lines(root / f"{part}.{table}")


def openings(part: str) -> Pages:
    """Stream earlier paragraphs and compare only strings present in this split."""
    rows: dict[str, list[tuple[str, str]]] = {}
    for title in TITLES:
        rows[title] = list(
            zip(
                corpus(part, title, "en.txt"),
                corpus(part, title, "simple.txt"),
                strict=True,
            )
        )
    unseen = {
        s.casefold() for cohort in rows.values() for pair in cohort for s in pair if s
    }
    for earlier in PARTS[: PARTS.index(part)]:
        for title in TITLES:
            for table in ("en.txt", "simple.all"):
                unseen.difference_update(
                    line.casefold() for line in corpus(earlier, title, table)
                )
    pages: Pages = {}
    for title in TITLES:
        paragraphs = corpus(part, title, "simple.all")
        spans = corpus(part, title, "spans")
        overlap = corpus(part, title, "overlap")
        clean: list[int] = []
        cursor = 0
        for n, ((source, simple), span, record) in enumerate(
            zip(rows[title], spans, overlap, strict=True)
        ):
            ok = source.casefold() in unseen and simple.casefold() in unseen
            if ok:
                clean.append(n)
            if record.split("\t")[8] != str(int(ok)):
                raise ValueError(f"Repetition screen disagrees at {part}.{title}.{n}")
            pages[f"{part}.{title}.{n}"] = Opening(source, simple, ok)
            unseen.discard(source.casefold())
            start, stop = map(int, span.split("\t"))
            if start != cursor or stop < start:
                raise ValueError("Discontinuous paragraph spans")
            unseen.difference_update(
                next(paragraphs).casefold() for _ in range(start, stop)
            )
            cursor = stop
        if next(paragraphs, None) is not None:
            raise ValueError("Unclaimed paragraph")
        if clean != list(map(int, corpus(part, title, "clean"))):
            raise ValueError("Wrong list of clean introductions")
    return pages


def ledger(path: Path, header: str) -> Iterator[list[str]]:
    """Enforce the declared columns without interpreting quotation marks."""
    fields = header.split()
    source = lines(path)
    if next(source, "").split("\t") != fields:
        raise ValueError(f"Unexpected header in {path}")
    for line in source:
        row = line.split("\t")
        if len(row) != len(fields):
            raise ValueError(f"Unexpected field count in {path}")
        yield row


def proposals(part: str, pages: Pages, method: str) -> dict[str, str | None]:
    """Recover every nominated address and check abstentions and query coverage."""
    path = DATA / "align" / f"{part}.{method}.tsv"
    header = "cohort row split_to cohort_to row_to ties mutual strict"
    out: dict[str, str | None] = {}
    for title, n, split, cohort, index, ties, mutual, strict in ledger(path, header):
        address = f"{part}.{title}.{n}"
        if address in out or address not in pages:
            raise ValueError(f"Duplicate or unknown query {address}")
        if index == "-1":
            if (split, cohort, ties, mutual, strict) != ("-", "-", "0", "0", "0"):
                raise ValueError("Nonempty abstention")
            out[address] = None
        else:
            if (
                split not in {"train", part}
                or cohort not in TITLES
                or int(index) < 0
                or int(ties) < 1
            ):
                raise ValueError("Unexpected alignment destination")
            out[address] = f"{split}.{cohort}.{index}"
    if out.keys() != pages.keys():
        raise ValueError("Missing alignment query")
    return out


def response(words: str, stop: str) -> Reply:
    """Distinguish an explicit empty End, exactly 36 tokens, and a pass."""
    size = words.count(" ") + 1 if words else 0
    if "  " in words or words.startswith(" ") or words.endswith(" "):
        raise ValueError("Empty token")
    if stop == "pass" and not size:
        return None
    if (stop == "end" and size < 36) or (stop == "limit" and size == 36):
        return words.casefold(), stop
    raise ValueError(f"Bad stop {stop} with {size} tokens")


def completions(path: Path, part: str, pages: Pages) -> Choices:
    """Check method coverage before filtering to the two requested openings."""
    expected = {
        (address, cut): set(WRITERS)
        for address, row in pages.items()
        if ".same." in address and row.source and row.simple
        for cut in (0, 4, 8)
        if 1 + row.simple.count(" ") >= cut
    }
    results: Choices = {}
    for n, prefix, method, stop, words in ledger(path, "page cut method stop words"):
        key = f"{part}.same.{n}", int(prefix)
        if key not in expected or method not in expected[key]:
            raise ValueError(f"Unknown or repeated choice {key} {method}")
        expected[key].remove(method)
        answer = response(words, stop)
        if key[1] != 4 and pages[key[0]].clean:
            results.setdefault(key, {})[method] = answer
    if any(expected.values()):
        raise ValueError("Missing writer response")
    return results

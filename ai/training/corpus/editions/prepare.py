"""Join six English editions, keeping only comparable numbered units."""

from __future__ import annotations

from collections import Counter, defaultdict
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.editions import plain, usfm
from ai.training.corpus.editions.lookup import (
    DEST,
    EDITIONS,
    SPLITS,
    Ref,
    partition,
)

if TYPE_CHECKING:
    from collections.abc import Iterable

type Texts = dict[str, dict[Ref, usfm.Verse]]
type Issues = dict[Ref, set[str]]


def compare(
    edition: str, table: dict[Ref, usfm.Verse], vpl: dict[Ref, str]
) -> set[Ref]:
    """Require equality up to the known locations of captions and speaker labels."""
    if table.keys() != vpl.keys():
        raise ValueError(f"USFM and plain export differ in coverage for {edition}")
    different = {k for k, v in table.items() if " ".join(v.tokens) != vpl[k]}
    for ref in different:
        if ref.book == "PSA" and (ref.verse == 1 or ref.chapter == 119):
            continue
        if ref == Ref("HAB", 3, 19) and edition == "asv":
            continue
        if edition == "web" and ref in {
            Ref("SNG", 1, 4),
            Ref("SNG", 5, 1),
            Ref("SNG", 6, 13),
            Ref("SNG", 8, 5),
        }:
            continue
        raise ValueError(f"Unexpected export disagreement {edition} {ref}")
    return different


def problems(texts: Texts, mismatches: dict[str, set[Ref]]) -> Issues:
    """Identify missing or incomplete responses and incompatible verse divisions."""
    result: Issues = defaultdict(set)
    keys = {k for text in texts.values() for k in text}
    for ref in keys:
        for edition, text in texts.items():
            verse = text.get(ref)
            if verse is None:
                result[ref].add("missing-" + edition)
            elif not any(c.isalpha() for w in verse.tokens for c in w):
                result[ref].add("empty-" + edition)
            else:
                if verse.lacuna:
                    result[ref].add("ellipsis-" + edition)
                if ref in mismatches[edition]:
                    result[ref].add("caption-" + edition)
        if ref.book == "PSA" and (
            ref.verse == 1 or (ref.chapter == 119 and ref.verse % 8 == 1)
        ):
            result[ref].add("heading")
        if ref.book == "GEN" and (
            (ref.chapter == 8 and 15 <= ref.verse <= 17)
            or (ref.chapter == 18 and 10 <= ref.verse <= 14)
        ):
            result[ref].add("shift")
    gaps = [
        r
        for r, why in result.items()
        if any(w.startswith(("missing-", "empty-")) for w in why)
    ]
    for r in gaps:
        for i in (-1, 1):
            neighbor = Ref(r.book, r.chapter, r.verse + i)
            if neighbor in keys:
                result[neighbor].add("adjacent")
    return result


def write(
    split: str, refs: Iterable[Ref], texts: Texts, flags: Issues, out: Path
) -> None:
    """Preserve identities, source line numbers and position of every layout marker."""
    dropped = row = marks = 0
    totals: Counter[str] = Counter()
    with ExitStack() as files:
        suffixes = (
            "ids",
            "lines.tsv",
            "breaks.tsv",
            "excluded.tsv",
            *(e + ".txt" for e in EDITIONS),
        )
        data = {
            end: files.enter_context(
                (out / f"{split}.{end}").open("w", encoding="utf-8")
            )
            for end in suffixes
        }
        for ref in refs:
            if causes := flags.get(ref):
                print(*ref, *sorted(causes), file=data["excluded.tsv"], sep="\t")
                dropped += 1
                continue
            print(*ref, file=data["ids"], sep="\t")
            print(
                *(texts[e][ref].line for e in EDITIONS),
                file=data["lines.tsv"],
                sep="\t",
            )
            for e in EDITIONS:
                v = texts[e][ref]
                print(" ".join(v.tokens), file=data[e + ".txt"])
                totals[e] += len(v.tokens)
                for offset, line, marker in v.breaks:
                    print(
                        row, e, offset, line, marker, file=data["breaks.tsv"], sep="\t"
                    )
                    marks += 1
            row += 1
    print(
        split,
        row,
        "aligned",
        dropped,
        "excluded",
        marks,
        "markers",
        totals.total(),
        "tokens",
        dict(totals),
    )


def prepare(root: Path = DEST) -> None:
    """Verify both exports, write one record per original key, and keep the reasons for exclusions."""
    texts: Texts = {}
    mismatches: dict[str, set[Ref]] = {}
    for e in EDITIONS:
        texts[e] = usfm.verses(e, root)
        mismatches[e] = compare(e, texts[e], plain.load(e, root))
        print(e, len(texts[e]), "addresses", len(mismatches[e]), "captions", flush=True)
    flags = problems(texts, mismatches)
    refs = sorted({k for text in texts.values() for k in text}, key=Ref.key)
    with TemporaryDirectory(dir=root) as stage:
        folder = Path(stage)
        for split in SPLITS:
            part = (r for r in refs if partition(r.book) == split)
            write(split, part, texts, flags, folder)
        for path in folder.iterdir():
            path.replace(root / path.name)


if __name__ == "__main__":
    prepare()

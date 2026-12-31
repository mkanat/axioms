"""Join two new editions to the pinned six-edition address inventory."""

from __future__ import annotations

from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.corpus.editions import archive, lookup
from ai.training.corpus.editions.fresh import divisions, source
from ai.training.corpus.editions.fresh.lookup import DEST, EDITIONS, addresses
from ai.training.corpus.editions.lookup import SPLITS, Ref, partition


def original(split: str, baseline: Path) -> tuple[dict[Ref, int], set[Ref]]:
    """Recover the full original union including previously discarded numbers."""
    checks = archive.table("prepared.sha256")
    for suffix in ("ids", "excluded.tsv", *(e + ".txt" for e in divisions.WITNESSES)):
        path = baseline / f"{split}.{suffix}"
        if source.digest(path) != checks[path.name]:
            raise ValueError(f"Changed original file {path}")
    retained = {ref: i for i, ref in enumerate(addresses(split, baseline))}
    excluded: set[Ref] = set()
    with (baseline / f"{split}.excluded.tsv").open(encoding="utf-8") as data:
        for line in data:
            book, chapter, verse, *_ = line.split()
            ref = Ref(book, int(chapter), int(verse))
            if ref in retained or ref in excluded or partition(book) != split:
                raise ValueError(f"Invalid original exclusion at {ref}")
            excluded.add(ref)
    return retained, excluded


def write(
    split: str, baseline: Path, tables: dict[str, source.Verses], out: Path
) -> None:
    """Keep original keys and line numbers and give every exclusion a reason."""
    prior, omitted = original(split, baseline)
    supplied = {
        e: {r for r in table if partition(r.book) == split}
        for e, table in tables.items()
    }
    flags = divisions.inventory(prior.keys() | omitted, supplied)
    for ref in omitted:
        flags.setdefault(ref, set()).add("prior")
    suffixes = (
        "ids",
        "original.tsv",
        "lines.tsv",
        "breaks.tsv",
        "excluded.tsv",
        "drift.tsv",
        *(e + ".txt" for e in EDITIONS),
    )
    row = 0
    with ExitStack() as files:
        outputs = {
            suffix: files.enter_context(
                (out / f"{split}.{suffix}").open("w", encoding="utf-8")
            )
            for suffix in suffixes
        }
        for alert in divisions.inspect(split, baseline, tables, flags):
            ref = alert.ref
            other = Ref(ref.book, ref.chapter, alert.other)
            for endpoint in (ref, other):
                flags.setdefault(endpoint, set()).add("shift")
            print(*ref, *alert[1:], file=outputs["drift.tsv"], sep="\t")
        for ref in sorted(flags, key=Ref.key):
            print(*ref, *sorted(flags[ref]), file=outputs["excluded.tsv"], sep="\t")
        for ref, previous in prior.items():
            if ref in flags:
                continue
            print(*ref, file=outputs["ids"], sep="\t")
            print(previous, file=outputs["original.tsv"])
            print(
                *(tables[e][ref].line for e in EDITIONS),
                file=outputs["lines.tsv"],
                sep="\t",
            )
            for e in EDITIONS:
                verse = tables[e][ref]
                print(" ".join(verse.tokens), file=outputs[e + ".txt"])
                for offset, line, marker in verse.breaks:
                    print(
                        row,
                        e,
                        offset,
                        line,
                        marker,
                        file=outputs["breaks.tsv"],
                        sep="\t",
                    )
            row += 1
    print(split, row, "kept of", len(prior), "original rows")


def prepare(root: Path = DEST, baseline: Path = lookup.DEST) -> None:
    """Verify every input and result before replacing any prepared file."""
    tables = {e: source.load(e, root) for e in EDITIONS}
    with TemporaryDirectory(dir=root) as folder:
        stage = Path(folder)
        for split in SPLITS:
            write(split, baseline, tables, stage)
        observed = {p.name: source.digest(p) for p in stage.iterdir()}
        if observed != source.checksums("prepared.sha256"):
            raise ValueError("Prepared files differ from the pinned edition subset")
        for path in stage.iterdir():
            path.replace(root / path.name)


if __name__ == "__main__":
    prepare()

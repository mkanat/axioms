"""Exercise every training shard with short and long sequences of known provenance."""

from __future__ import annotations

from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.parallel.articles.words.run import WORK, alphabetic, run


def examples() -> dict[str, int]:
    """Pick the first twelve-word paragraph from three pages in each shard."""
    source = Articles("train")
    probes: dict[str, int] = {}
    for part in shards():
        for row in (part.first, (part.first + part.stop) // 2, part.stop - 1):
            page = source.by_row(row)
            for n, paragraph in enumerate(source.paragraphs(page)):
                words = alphabetic(paragraph).split()
                if len(words) >= 12:
                    for width in (2, 5, 12):
                        probes.setdefault(" ".join(words[:width]), page.first + n)
                    break
            else:
                raise ValueError(f"No long paragraph on page {page.page}")
    return probes


def check() -> None:
    """Verify every known witness is found by its source row and absent controls fail."""
    positive = examples()
    negative = {"zzxyqqaagguigxxxxx", "no such witness zzxyqqaagguigxxxxx"}
    keys = sorted(positive.keys() | negative | {"of the", "the", "that"})
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "sample.keys").write_text("\n".join(keys) + "\n", encoding="utf-8")
    run("sample")
    rows = (WORK / "sample.hits").read_text(encoding="ascii").splitlines()
    hits = dict(zip(keys, map(int, rows), strict=True))
    if any(hits[key] != -1 for key in negative) or any(
        not 0 <= hits[key] <= row for key, row in positive.items()
    ):
        raise ValueError("A control phrase failed")
    for width in (2, 5, 12):
        cases = [
            hits[k] == row for k, row in positive.items() if len(k.split()) == width
        ]
        print(width, "words,", sum(cases), "of", len(cases), "first seen at source")


if __name__ == "__main__":
    check()

"""Look for the proposed word sequences anywhere in the training paragraphs."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.parallel.articles.history.synthesis.construct import WORK, readings
from ai.training.parallel.articles.words.run import alphabetic, scan, verify

if TYPE_CHECKING:
    from ai.training.parallel.articles.history.synthesis.construct import Reading


def phrases(p: Reading) -> tuple[str, str]:
    """Compare the six-position output and the shortest two-source prefix."""
    answer = p.answers["join"]
    return alphabetic(" ".join(answer)), alphabetic(" ".join(answer[: p.winner.stop]))


def collect(split: str) -> list[str]:
    """Ask about all predictions regardless of agreement with the authors."""
    requests = sorted({text for p in readings(split) for text in phrases(p)})
    if any(len(t.split()) < 2 for t in requests):
        raise ValueError("Expected at least two words")
    return requests


def seen(split: str) -> set[str]:
    """Recheck any reported hits and require the same list of requests."""
    folder = WORK / f"{split}.training"
    requests = collect(split)
    if requests != (folder / "keys").read_text(encoding="utf-8").splitlines():
        raise ValueError("Different proposals")
    hits = folder / "hits"
    verify(requests, hits, Articles("train"))
    with hits.open(encoding="ascii") as f:
        return {t for t, r in zip(requests, f, strict=True) if int(r) >= 0}


def run(split: str) -> None:
    """Search the full case-folded corpus with punctuation and numbers omitted."""
    folder = WORK / f"{split}.training"
    folder.mkdir(parents=True, exist_ok=True)
    requests = collect(split)
    (folder / "keys").write_text("".join(t + "\n" for t in requests), encoding="utf-8")
    hits = scan(requests, shards(), folder)
    verify(requests, hits, Articles("train"))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    run(cli.parse_args().split)

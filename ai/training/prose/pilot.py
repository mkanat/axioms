"""Make a local subset of complete articles for timing and development only."""

from __future__ import annotations

from itertools import islice
from typing import TYPE_CHECKING

from ai.training.completion.index import build as index
from ai.training.prose.prepare import DATA, SOURCE, build, page_rows

if TYPE_CHECKING:
    from pathlib import Path


def subset(source: Path, dest: Path, split: str, amount: int) -> None:
    """Retain complete pages, including any without tokenized prose."""
    name = f"{split}.pages"
    dest.mkdir(parents=True, exist_ok=True)
    with (source / name).open(encoding="utf-8") as f:
        pages = list(islice(f, amount))
    (dest / name).write_text("".join(pages), encoding="utf-8")
    n = sum(z for _, _, z in page_rows(pages))
    for extension in (".txt", ".ids"):
        with (
            (source / (split + extension)).open(encoding="utf-8") as f,
            (dest / (split + extension)).open("w", encoding="utf-8") as out,
        ):
            out.writelines(islice(f, n))


def run() -> None:
    """Use the first 6,000 and 500 complete articles for the two roles."""
    root = DATA / "pilot"
    mini = root / "links"
    subset(SOURCE, mini, "train", 6000)
    subset(SOURCE, mini, "dev", 500)
    index(mini / "train.txt", mini / "index")
    for s in ("train", "dev"):
        print(s, build(s, mini, root / "prose"))


if __name__ == "__main__":
    run()

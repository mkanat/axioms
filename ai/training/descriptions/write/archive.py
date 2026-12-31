"""Keep aggregate counts and exact replay digests without source text or replies."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.descriptions.write.direction.novel import RULES
from ai.training.descriptions.write.encode import HERE, root
from ai.training.descriptions.write.run import CHECKS, digest
from ai.training.descriptions.write.score import verify

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


def manifests(base: Path, split: str) -> Iterator[Path]:
    """Include the common requests and all decisions, including those with no label."""
    for mode in ("blank", "prefix"):
        for folder in (CHECKS, base, base / "breadth"):
            yield folder / f"{split}.{mode}.sha256"
        yield base / f"{split}.selected.{mode}.sha256"
    for folder in ("again", "direction", "combine", "scale/10", "scale/100"):
        yield base / folder / f"{split}.blank.sha256"
    for name in RULES:
        yield CHECKS / f"{split}.{name}.exposure.sha256"


def summaries(base: Path, split: str) -> Iterator[tuple[str, Path]]:
    """Use descriptive filenames for each paired question."""
    for mode in ("blank", "prefix"):
        yield f"{mode}.tsv", base / f"{split}.{mode}.scores.tsv"
        for measure in ("scores", "contrasts"):
            yield (
                f"breadth.{mode}.{measure}.tsv",
                base / "breadth" / f"{split}.{mode}.{measure}.tsv",
            )
    for panel in ("moves", "concentration"):
        yield f"{panel}.tsv", base / f"{split}.{panel}.tsv"
    for area, study in (
        ("scale", "scores"),
        ("again", "effects"),
        ("direction", "direction"),
        ("support", "support"),
        ("combine", "combine"),
    ):
        yield f"{area}.tsv", base / area / f"{split}.{study}.tsv"
    yield "novel.tsv", base / "direction" / f"{split}.novel.tsv"
    yield "proof.tsv", base / "combine" / f"{split}.proof.tsv"
    for step in (10, 100):
        yield (
            f"scale.{step}.tsv",
            base / "scale" / str(step) / f"{split}.blank.scores.tsv",
        )


def record(base: Path, split: str, *, save: bool) -> None:
    """Verify full ledgers before copying or checking the small aggregate files."""
    target = HERE / "results" / split
    sealed: dict[str, str] = {}
    for manifest in manifests(base, split):
        verify(manifest)
        for line in manifest.read_text(encoding="utf-8").splitlines():
            sha, name = line.split("  ", 1)
            if sealed.setdefault(name, sha) != sha:
                raise ValueError(f"Different copies of {name}")
    for source in (
        CHECKS / f"{split}.truth.tsv",
        base / "direction" / f"{split}.paths.tsv",
    ):
        sealed[str(source)] = digest(source)
    text = "".join(f"{sha}  {name}\n" for name, sha in sorted(sealed.items()))
    outputs = {"replies.sha256": text.encode("utf-8")}
    for name, path in summaries(base, split):
        outputs[name] = path.read_bytes()
    for name, data in outputs.items():
        out = target / name
        if save:
            target.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
        elif out.read_bytes() != data:
            raise ValueError(f"Different aggregate {out}")
    print(
        split,
        len(outputs) - 1,
        "tables",
        len(sealed),
        "verified files",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--save", action="store_true")
    args = parser.parse_args()
    record(root(pilot=False), args.split, save=args.save)

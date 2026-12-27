"""Analyze and losslessly compress a local Safetensors checkpoint."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from ai.inference.compression.analyze import analyze
from ai.inference.compression.archive import Archive, pack, unpack


def _run(args: argparse.Namespace) -> dict[str, object]:
    if args.action == "analyze":
        return analyze(args.source, structural=args.structural, detail=args.detail)
    if args.action == "pack":
        return pack(args.source, args.destination)
    if args.action == "unpack":
        return unpack(args.source, args.destination)
    if args.action == "run":
        from ai.inference.compression.runtime import complete  # ruff: ignore[import-outside-top-level] - inference only

        return {
            "continuation": complete(
                args.directory, args.archive, args.prompt, args.tokens
            )
        }
    with args.archive.open("rb") as stream:
        archive = Archive(stream)
        if args.original is not None:
            with args.original.open("rb") as source:
                archive.verify(original=source)
        else:
            archive.verify()
        return {
            "verified": "byte comparison" if args.original else "internal checksum",
            **archive.summary(),
        }


def main() -> None:
    """Execute one operation. All output file paths must be new."""
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(required=True, dest="action")
    scan = actions.add_parser(
        "analyze", help="measure achievable storage, including a full verification"
    )
    scan.add_argument("source", type=Path)
    scan.add_argument(
        "--structural",
        action="store_true",
        help="also check recognized Transformer feedforward units under exact real arithmetic",
    )
    scan.add_argument(
        "--detail", action="store_true", help="include per-tensor and per-layer results"
    )
    for cmd, doc in (
        ("pack", "create an archive after byte-for-byte verification"),
        ("unpack", "restore and validate a complete Safetensors file"),
    ):
        task = actions.add_parser(cmd, help=doc)
        task.add_argument("source", type=Path)
        task.add_argument("destination", type=Path)
    check = actions.add_parser(
        "verify", help="validate an archive, optionally against its original checkpoint"
    )
    check.add_argument("archive", type=Path)
    check.add_argument("original", type=Path, nargs="?")
    run = actions.add_parser(
        "run", help="stream a supported language model from the archive on CPU"
    )
    run.add_argument(
        "directory",
        type=Path,
        help="directory containing matching config.json and tokenizer.json",
    )
    run.add_argument("archive", type=Path)
    run.add_argument("prompt")
    run.add_argument("--tokens", type=int, default=1)
    args = parser.parse_args()
    try:
        print(json.dumps(_run(args), indent=2))
    except (ValueError, OSError, KeyError, ImportError, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

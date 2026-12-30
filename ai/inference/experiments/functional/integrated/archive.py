"""Choose the smallest verified rank archive and dispatch its decoder."""

from __future__ import annotations

import argparse
import csv
import struct
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

# The order is both the file format and the tie-breaking priority.
METHODS = ("packed", "tree", "adaptive", "graph", "ordinal")
HEADER = struct.Struct("<4sIBB")


def check_table(data: bytes) -> None:
    """Require the four-bit SR01 input shared by the two general compressors."""
    if len(data) < HEADER.size:
        raise ValueError("Truncated table")
    magic, n, cap, width = HEADER.unpack_from(data)
    if magic != b"SR01" or (cap, width) != (16, 4) or not 2 <= n <= 6500:
        raise ValueError("Expected four-bit SR01 with 2 to 6,500 Entities")
    count = n * (n - 1) // 2
    if len(data) != HEADER.size + (count + 1) // 2 or (count % 2 and data[-1] >> 4):
        raise ValueError("Incorrect table size or nonzero padding")


def _run(directory: Path, method: str, action: str, src: Path, dst: Path) -> None:
    executable = directory / ("search" if method == "tree" else method)
    command = f"--{action}" if method == "adaptive" else action
    subprocess.run(
        [executable, command, src, dst],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    if not dst.is_file():
        raise ValueError(f"{method} produced no output")


def decode(directory: Path, archive: bytes) -> bytes:
    """Decode using only the tagged archive and its corresponding executable."""
    if len(archive) < 2 or archive[0] >= len(METHODS):
        raise ValueError("Missing payload or unknown method tag")
    method = METHODS[archive[0]]
    if method == "packed":
        data = archive[1:]
    else:
        with TemporaryDirectory() as temp:
            payload = Path(temp) / "payload"
            output = Path(temp) / "decoded"
            payload.write_bytes(archive[1:])
            _run(directory, method, "decode", payload, output)
            data = output.read_bytes()
    check_table(data)
    return data


def encode(args: argparse.Namespace) -> None:
    """Check all candidates, including prebuilt ones, before publishing a winner."""
    source: Path = args.input
    output: Path = args.output
    directory: Path = args.bin_dir
    original = source.read_bytes()
    check_table(original)
    best = b"\x00" + original
    sizes = {"packed": len(original)}
    with TemporaryDirectory() as temp:
        for tag, method in enumerate(METHODS[1:], start=1):
            supplied: Path | None = getattr(args, method)
            if supplied is not None:
                if output.resolve() == supplied.resolve():
                    raise ValueError("Use a separate output path for the archive")
                path = supplied
            elif method in {"tree", "adaptive"} and not args.only_supplied:
                path = Path(temp) / method
                _run(directory, method, "encode", source, path)
            else:
                continue
            candidate = bytes([tag]) + path.read_bytes()
            if decode(directory, candidate) != original:
                raise ValueError(f"{method} failed to reproduce {source}")
            sizes[method] = len(candidate) - 1
            if len(candidate) < len(best):
                best = candidate
    output.write_bytes(best)
    # This is exactly the tagged stream verified by the reader above.
    if output.read_bytes() != best:
        raise ValueError("Written archive differs from the selected stream")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if not args.no_header:
        writer.writerow(["input", *METHODS, "method", "bytes"])
    writer.writerow(
        [source, *(sizes.get(m) for m in METHODS), METHODS[best[0]], len(best)]
    )


def main() -> None:
    """Parse paths and select the archive operation."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    pack = commands.add_parser("encode")
    unpack = commands.add_parser("decode")
    for command in (pack, unpack):
        command.add_argument("input", type=Path)
        command.add_argument("output", type=Path)
        command.add_argument("--bin-dir", type=Path, default=Path(__file__).parent)
    for method in METHODS[1:]:
        pack.add_argument(f"--{method}", type=Path, help="Prebuilt payload")
    pack.add_argument(
        "--only-supplied", action="store_true", help="Skip missing encoders"
    )
    pack.add_argument("--no-header", action="store_true", help="Omit the CSV header")
    args = parser.parse_args()
    args.bin_dir = args.bin_dir.resolve()
    if args.input.resolve() == args.output.resolve():
        parser.error("Use different input and output paths")
    try:
        if args.action == "encode":
            encode(args)
        else:
            args.output.write_bytes(decode(args.bin_dir, args.input.read_bytes()))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

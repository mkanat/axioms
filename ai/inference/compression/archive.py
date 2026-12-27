"""Store a Safetensors checkpoint losslessly, with independent tensor access."""

from __future__ import annotations

import hashlib
import json
import os
from collections import Counter
from contextlib import contextmanager
from dataclasses import dataclass
from math import prod
from struct import Struct
from tempfile import NamedTemporaryFile
from typing import TYPE_CHECKING, cast
from zlib import crc32

from ai.inference.compression import codec
from numpy import count_nonzero, frombuffer, uint8

if TYPE_CHECKING:
    from collections.abc import Generator, Iterator
    from pathlib import Path
    from typing import IO

_MAGIC = b"AXWT\x01\r\n\x00"
_LENGTH = Struct("<Q")
_RECORD = Struct("<BII")
_REFERENCE = 3
_DIGEST = 32
_MAX_HEADER = 100_000_000
_WIDTH = {
    name: width
    for width, names in (
        (1, "BOOL U8 I8 F8_E4M3 F8_E5M2 F8_E8M0"),
        (2, "F16 BF16 U16 I16"),
        (4, "F32 U32 I32"),
        (8, "F64 U64 I64"),
    )
    for name in names.split()
}


@dataclass(frozen=True)
class TensorInfo:
    """A tensor's layout in the original checkpoint, excluding the header."""

    dtype: str
    shape: tuple[int, ...]
    start: int
    size: int

    @property
    def width(self) -> int:
        """Width of each scalar in bytes."""
        return _WIDTH[self.dtype]

    def sizes(self) -> Iterator[int]:
        """Yield the exact sizes of consecutive uncompressed blocks."""
        for i in range(0, self.size, codec.BLOCK):
            yield min(self.size - i, codec.BLOCK)


def _get(file: IO[bytes], n: int) -> bytes:
    data = file.read(n)
    if len(data) != n:
        raise ValueError("Unexpected end of file")
    return data


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    mapping = dict(pairs)
    if len(mapping) != len(pairs):
        raise ValueError("Repeated JSON key")
    return mapping


def _numbers(value: object) -> tuple[int, ...]:
    if isinstance(value, list):
        numbers: list[int] = []
        for number in cast("list[object]", value):
            if type(number) is int and 0 <= number < 2**63:
                numbers.append(number)
            else:
                raise ValueError("Bad shape or offsets")
        return tuple(numbers)
    raise ValueError("Missing shape or offsets")


def _object(value: object) -> dict[str, object]:
    if isinstance(value, dict):
        return cast("dict[str,object]", value)
    raise ValueError("Expected a JSON object")


def read_header(file: IO[bytes]) -> tuple[bytes, dict[str, TensorInfo]]:
    """Parse a bounded dense Safetensors layout, preserving all header bytes."""
    prefix = _get(file, 8)
    (length,) = _LENGTH.unpack(prefix)
    if length > _MAX_HEADER:
        raise ValueError("Safetensors header too large or invalid format")
    raw = _get(file, length)
    if not raw.startswith(b"{"):
        raise ValueError("Expected a Safetensors object")
    data = _object(json.loads(raw.decode("utf-8"), object_pairs_hook=_unique))
    info: dict[str, TensorInfo] = {}
    metadata = _object(data.pop("__metadata__", {}))
    if not all(isinstance(v, str) for v in metadata.values()):
        raise ValueError("Invalid Safetensors metadata")
    for key, value in metadata.items():
        key.encode("utf-8")
        cast("str", value).encode("utf-8")
    for name, value in data.items():
        name.encode("utf-8")
        entry = _object(value)
        if entry.keys() != {"dtype", "shape", "data_offsets"}:
            raise ValueError(f"Unexpected tensor fields for {name!r}")
        dtype = entry.get("dtype")
        if not isinstance(dtype, str) or dtype not in _WIDTH:
            raise ValueError(f"Unsupported dtype for {name!r}")
        shape = _numbers(entry.get("shape"))
        start, end = _numbers(entry.get("data_offsets"))
        if len(shape) > 128 or prod(shape) * _WIDTH[dtype] != end - start:
            raise ValueError(f"Bad size for {name!r}")
        info[name] = TensorInfo(dtype, shape, start, end - start)
    ordered = dict(sorted(info.items(), key=lambda pair: (pair[1].start, pair[1].size)))
    cursor = 0
    for tensor in ordered.values():
        if cursor != tensor.start:
            raise ValueError("Overlapping tensors or holes in checkpoint")
        cursor += tensor.size
    return prefix + raw, ordered


@dataclass(frozen=True)
class _Block:
    method: int
    offset: int
    packed: int
    size: int
    width: int
    checksum: int


def _describe(method: int, n: int, size: int, dtype: str) -> str:
    if method not in codec.METHODS or not 0 < n <= size:
        raise ValueError("Bad block record")
    if method & codec.NARROW:
        if dtype != "F32":
            raise ValueError("Narrowing requires a float32 tensor")
        kind = "binary16" if method & codec.HALF else "bfloat16"
        return kind + "_predicted" if method & codec.SIGNS else kind
    if method & codec.SIGNS:
        return "predicted_signs"
    return ("literal", "deflate", "byte_planes")[method]


class Archive:
    """Single-reader index. Keep the input file open during tensor access."""

    def __init__(self, file: IO[bytes]) -> None:
        """Validate the layout before allocating buffers for individual tensors."""
        self._file = file
        if _get(file, len(_MAGIC)) != _MAGIC:
            raise ValueError("Expected an AXWT v1 archive")
        self.header, self.info = read_header(file)
        if _get(file, 4) != crc32(self.header).to_bytes(4, "little"):
            raise ValueError("Damaged header")
        self._index: dict[str, list[_Block]] = {}
        self._predictions: dict[str, list[int]] = {}
        self.packed_sizes: dict[str, int] = {}
        blocks: list[_Block] = []
        self.methods: Counter[str] = Counter()
        for name, t in self.info.items():
            start = file.tell()
            tensor_blocks: list[_Block] = []
            for size in t.sizes():
                record: tuple[int, int, int] = _RECORD.unpack(_get(file, _RECORD.size))
                method, n, checksum = record
                if method == _REFERENCE:
                    self.methods["reused"] += size
                    if n >= len(blocks):
                        raise ValueError("Invalid block reference")
                    block = blocks[n]
                    if (block.width, block.size, block.checksum) != (
                        t.width,
                        size,
                        checksum,
                    ):
                        raise ValueError("Inconsistent block reference")
                else:
                    action = _describe(method, n, size, t.dtype)
                    self.methods[action] += size
                    block = _Block(method, file.tell(), n, size, t.width, checksum)
                    if method & codec.SIGNS:
                        self._predictions.setdefault(name, []).append(
                            len(tensor_blocks)
                        )
                    file.seek(n, os.SEEK_CUR)
                blocks.append(block)
                tensor_blocks.append(block)
            self._index[name] = tensor_blocks
            self.packed_sizes[name] = file.tell() - start
        self.digest = _get(file, _DIGEST)
        self.size = file.tell()
        if file.read(1):
            raise ValueError("Unexpected trailing bytes")

    def _read(self, name: str, block: _Block) -> bytes:
        self._file.seek(block.offset)
        data = codec.decode(
            block.method, _get(self._file, block.packed), block.size, block.width
        )
        if crc32(data) != block.checksum:
            raise ValueError(f"Corrupt block for {name!r}")
        return data

    def chunks(self, name: str) -> Iterator[bytes]:
        """Read one tensor in bounded pieces, checking every reconstructed block."""
        for block in self._index[name]:
            yield self._read(name, block)

    def predictions(self, name: str) -> Iterator[tuple[int, bytes]]:
        """Yield (first scalar index, predicted signs) for masks stored here.

        Each sign occupies one byte, 0 for positive and 128 for negative.
        Blocks reusing another payload have no sign template of their own.
        """
        width = self.info[name].width
        for index in self._predictions.get(name, ()):
            block = self._index[name][index]
            self._file.seek(block.offset)
            payload = _get(self._file, block.packed)
            signs = codec.predicted_signs(block.method, payload, block.size // width)
            yield index * codec.BLOCK // width, signs

    def sign_stats(self, name: str) -> dict[str, int]:
        """Measure corrections and the net savings against the same encoder without masks."""
        t = self.info[name]
        values = corrections = saved = 0
        for start, signs in self.predictions(name):
            block = self._index[name][start * t.width // codec.BLOCK]
            data = self._read(name, block)
            high = frombuffer(data, dtype=uint8)[t.width - 1 :: t.width]
            values += len(signs)
            corrections += int(
                count_nonzero((high & 128) ^ frombuffer(signs, dtype=uint8))
            )
            _, ordinary = codec.encode(data, t.width, fp32=t.dtype == "F32")
            saved += len(ordinary) - block.packed
        return {"values": values, "corrections": corrections, "saved_bytes": saved}

    def rows(self, name: str, ids: list[int]) -> bytearray:
        """Gather matrix rows in request order, decompressing only touched blocks."""
        t = self.info[name]
        if len(t.shape) != 2:
            raise ValueError("Expected a matrix")
        width = t.shape[1] * t.width
        if any(i < 0 or i >= t.shape[0] for i in ids):
            raise IndexError("Embedding index out of bounds")
        result = bytearray(len(ids) * width)
        # Sort the copies by source offset to keep just the last block alive.
        # Rows may cross block boundaries. Copy duplicates from the result.
        previous = current = -1
        previous_dest = 0
        data = b""
        for pos in sorted(range(len(ids)), key=ids.__getitem__):
            row, dest = ids[pos], pos * width
            if row == previous:
                result[dest : dest + width] = result[
                    previous_dest : previous_dest + width
                ]
                continue
            previous, previous_dest = row, dest
            start = row * width
            end = start + width
            while start < end:
                index, offset = divmod(start, codec.BLOCK)
                if index != current:
                    data = self._read(name, self._index[name][index])
                    current = index
                n = min(end - start, len(data) - offset)
                result[dest : dest + n] = data[offset : offset + n]
                dest += n
                start += n
        return result

    def tensor(self, name: str) -> bytearray:
        """Return a writable, contiguous copy for e.g. torch.frombuffer."""
        result = bytearray()
        for block in self.chunks(name):
            result.extend(block)
        return result

    def verify(
        self, original: IO[bytes] | None = None, output: IO[bytes] | None = None
    ) -> None:
        """Check the entire digest and optionally compare every original byte."""
        digest = hashlib.sha256()

        def consume(data: bytes) -> None:
            if original is not None and _get(original, len(data)) != data:
                raise ValueError("Archive differs from original")
            digest.update(data)
            if output is not None:
                output.write(data)

        consume(self.header)
        for name in self.info:
            for chunk in self.chunks(name):
                consume(chunk)
        if original is not None and original.read(1):
            raise ValueError("Trailing data in original")
        if digest.digest() != self.digest:
            raise ValueError("Incorrect checkpoint digest")

    def summary(self) -> dict[str, object]:
        """Count all bytes, including framing, and report storage by dtype."""
        original: Counter[str] = Counter()
        packed: Counter[str] = Counter()
        for name, t in self.info.items():
            original[t.dtype] += t.size
            packed[t.dtype] += self.packed_sizes[name]
        size = len(self.header) + original.total()
        return {
            "tensors": len(self.info),
            "sha256": self.digest.hex(),
            "original_bytes": size,
            "archive_bytes": self.size,
            "saved_percent": round(100 * (1 - self.size / size), 4),
            "source_bytes_by_method": dict(self.methods),
            "original_by_dtype": dict(original),
            "packed_by_dtype": dict(packed),
        }


@contextmanager
def new_file(path: Path) -> Generator[IO[bytes]]:
    """Only publish complete files and never replace a pre-existing destination."""
    if path.exists():
        raise FileExistsError(path)
    with NamedTemporaryFile(dir=path.parent) as file:
        yield file.file  # ruff: ignore[fallible-context-manager] - publish only on success
        file.flush()
        os.link(file.name, path)


def _write(source: IO[bytes], output: IO[bytes]) -> None:
    header, info = read_header(source)
    digest = hashlib.sha256(header)
    output.write(_MAGIC + header + crc32(header).to_bytes(4, "little"))
    seen: dict[tuple[int, bytes], int] = {}
    index = 0
    for tensor in info.values():
        for size in tensor.sizes():
            data = _get(source, size)
            digest.update(data)
            key = (tensor.width, hashlib.sha256(data).digest())
            checksum = crc32(data)
            if key in seen:
                output.write(_RECORD.pack(_REFERENCE, seen[key], checksum))
            else:
                method, encoded = codec.encode(
                    data,
                    tensor.width,
                    fp32=tensor.dtype == "F32",
                    columns=tensor.shape[1] if len(tensor.shape) == 2 else 0,
                )
                output.write(_RECORD.pack(method, len(encoded), checksum))
                output.write(encoded)
                seen[key] = index
            index += 1
    if source.read(1):
        raise ValueError("Trailing data in input checkpoint")
    output.write(digest.digest())


def pack(source: Path, destination: Path) -> dict[str, object]:
    """Compress, then decode and compare to source before publishing."""
    with source.open("rb") as file, new_file(destination) as output:
        _write(file, output)
        file.seek(0)
        output.seek(0)
        archive = Archive(output)
        archive.verify(original=file)
        return archive.summary()


def unpack(source: Path, destination: Path) -> dict[str, object]:
    """Restore a verified checkpoint, preserving metadata and tensor order."""
    with source.open("rb") as file, new_file(destination) as output:
        archive = Archive(file)
        archive.verify(output=output)
        return archive.summary()

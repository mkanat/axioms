"""Byte-for-byte contracts and malformed inputs for the AXWT archive."""

# Standard-library unittest.
# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

import json
import zlib
from io import BytesIO
from math import isnan
from pathlib import Path
from random import Random
from struct import iter_unpack
from struct import pack as binary
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, override
from unittest import TestCase

from ai.inference.compression import codec
from ai.inference.compression.archive import Archive, pack, read_header, unpack
from numpy import asarray, errstate, frombuffer

if TYPE_CHECKING:
    from collections.abc import Mapping


def _prefix(raw: bytes) -> bytes:
    return binary("<Q", len(raw)) + raw


def _header(entries: Mapping[str, object]) -> bytes:
    # Keep the UTF-8, unusual spacing and padding to exercise header preservation.
    raw = json.dumps(entries, ensure_ascii=False, indent=1).encode()
    return _prefix(raw + b" " * (-len(raw) % 8))


def _tensor(dtype: str, shape: list[int], start: int, end: int) -> dict[str, object]:
    return {"dtype": dtype, "shape": shape, "data_offsets": [start, end]}


class CodecTests(TestCase):
    """Compare reconstructed bytes, including NaN payloads and signed zeros."""

    def _check(self, data: bytes, width: int, *, fp32: bool = False) -> int:
        method, payload = codec.encode(data, width, fp32=fp32)
        self.assertLessEqual(len(payload), len(data))
        self.assertEqual(codec.decode(method, payload, len(data), width), data)
        return method

    def test_boundaries(self) -> None:
        """Cover incompressible inputs, pilot sizes and complete blocks."""
        rng = Random(945)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - fixed samples for tests
        for width in (1, 2, 4, 8):
            for size in (width, 64 - width, 64, 4096 - width, 4096, codec.BLOCK):
                self._check(rng.randbytes(size), width, fp32=width == 4)
            self._check(bytes(8192), width)
            if width > 1:
                planes = bytearray(rng.randbytes(8192 * width))
                planes[width - 1 :: width] = bytes(8192)
                self.assertEqual(self._check(bytes(planes), width), codec.PLANES)

    def test_float_patterns(self) -> None:
        """Visit every FP16 and BF16 word, then test exact widening to FP32."""
        half = binary("<65536H", *range(65536))
        self._check(half, 2)
        bfloat_bits = b"".join(binary("<I", i << 16) for i in range(65536))
        self.assertGreaterEqual(self._check(bfloat_bits, 4, fp32=True), codec.BFLOAT)
        wide = b"".join(
            binary("<f", v) for (v,) in iter_unpack("<e", half) if not isnan(v)
        )
        self.assertEqual(self._check(wide, 4, fp32=True) // 4, codec.HALF // 4)
        # A single trailing bit after the pilot defeats exact narrowing.
        self.assertLess(
            self._check(wide + binary("<I", 0x3F800001), 4, fp32=True), codec.HALF
        )

    def test_special_float32(self) -> None:
        """Handle payloads, signs, extreme exponents, and strict NumPy settings."""
        with errstate(all="raise"):
            for word in (
                0,
                0x80000000,
                1,
                0x7F800000,
                0xFF800000,
                0x7F802000,
                0xFFC02000,
                0x00802000,
                0x7F7FE000,
            ):
                data = binary("<I", 0x3F800000) * 300 + binary("<I", word)
                self._check(data, 4, fp32=True)

    def test_predictions(self) -> None:
        """Check both exception layouts including narrowing, padding and tails."""
        rng = Random(428)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - synthetic data
        n, columns = 188825, 517
        mask = rng.randbytes(columns * 2) * (n // columns + 1)
        signs = frombuffer(mask, dtype="<u2", count=n) & 32768
        signs[::37] ^= 32768
        words = frombuffer(rng.randbytes(2 * n), dtype="<u2")
        half = signs | 0x3400 | (words & 1023)
        bf = signs | 0x3D00 | (words & 127)
        wide = asarray(bf, dtype="<u4") << 16
        extra = frombuffer(rng.randbytes(2 * n), dtype="<u2")
        for values, flag in (
            (half, 0),
            (bf, 0),
            (asarray(frombuffer(half, dtype="<f2"), dtype="<f4"), codec.HALF),
            (wide, codec.BFLOAT),
            (wide | extra, 0),
        ):
            data, width = values.tobytes(), values.itemsize
            method, packed = codec.encode(data, width, fp32=width == 4, columns=columns)
            self.assertEqual(method & (codec.NARROW | codec.SIGNS), flag | codec.SIGNS)
            self.assertLess(len(packed), len(codec.encode(data, width, fp32=True)[1]))
            self.assertEqual(codec.decode(method, packed, len(data), width), data)
            corrupt = bytearray(packed)
            corrupt[4 + columns // 8] |= 1
            with self.assertRaisesRegex(ValueError, "padding"):
                codec.decode(method, bytes(corrupt), len(data), width)

    def test_invalid_blocks(self) -> None:
        """Reject malformed widths, streams, per-plane sizes and excess inflation."""
        for n, w in ((0, 1), (3, 2), (6, 3), (codec.BLOCK + 1, 1)):
            with self.assertRaises(ValueError):
                codec.encode(bytes(n), w)
        stream = zlib.compress(bytes(256))
        for method, data, size, width in (
            (99, b"x", 1, 1),
            (codec.RAW, b"x", 2, 1),
            (codec.RAW, b"x", 1, 2),
            (codec.HALF, b"zz", 4, 2),
            (codec.BFLOAT, b"z", 3, 4),
            (codec.DEFLATE, b"broken", 128, 1),
            (codec.DEFLATE, stream, 128, 1),
            (codec.DEFLATE, stream[:-1], 256, 1),
            (codec.DEFLATE, stream + b"x", 256, 1),
            (codec.PLANES, bytes(32), 32, 1),
            (codec.SIGNS, bytes(4), 32, 2),
            (codec.SIGNS, bytes(20), 32, 2),
            (codec.SIGNS, binary("<I", 2**32 - 1) + bytes(20), 32, 2),
            (codec.PLANES, bytes(32), 64, 2),
            (codec.PLANES, binary("<I", 33) + bytes(8), 64, 2),
            (codec.PLANES, binary("<I", 32) + bytes(8), 64, 2),
        ):
            with self.assertRaises(ValueError):
                codec.decode(method, data, size, width)


class ArchiveTests(TestCase):
    """Exercise the public file API and the individual tensor reader."""

    @override
    def setUp(self) -> None:
        """Give each test a clean local workspace."""
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "weights.safetensors"
        self.archive = self.root / "weights.axwt"
        self.destination = self.root / "restored.safetensors"

    def _roundtrip(self, data: bytes) -> bytes:
        self.source.write_bytes(data)
        summary = pack(self.source, self.archive)
        blob = self.archive.read_bytes()
        self.assertEqual(summary["original_bytes"], len(data))
        self.assertEqual(summary["archive_bytes"], len(blob))
        self.assertEqual(unpack(self.archive, self.destination), summary)
        self.assertEqual(self.destination.read_bytes(), data)
        return blob

    def test_empty(self) -> None:
        """An archive may have no tensors."""
        archive = Archive(BytesIO(self._roundtrip(_header({}))))
        self.assertEqual(archive.info, {})

    def test_gather(self) -> None:
        """Gather out-of-order, repeated and straddling rows without truncation."""
        width = codec.BLOCK // 2 + 6
        rows = [bytes([i]) * (width - 4) + b"tail" for i in range(6)]
        data = _header({"w": _tensor("F16", [6, width // 2], 0, 6 * width)})
        archive = Archive(BytesIO(self._roundtrip(data + b"".join(rows))))
        cases: list[list[int]] = [[5, 1, 1, 3, 0], [4, 3, 1, 4], []]
        for ids in cases:
            self.assertEqual(archive.rows("w", ids), b"".join(rows[i] for i in ids))
        for i in (-1, len(rows)):
            with self.assertRaises(IndexError):
                archive.rows("w", [i])

    def test_sign_report(self) -> None:
        """Account for every exception and avoid billing repeated blocks twice."""
        rng = Random(1341)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - synthetic weights
        rows, columns = 257, 321
        n = rows * columns * 2
        signs = frombuffer(rng.randbytes(2 * columns) * rows, dtype="<u2") & 32768
        signs[::37] ^= 32768
        bits = (frombuffer(rng.randbytes(n), dtype="<u2") & 1023) | 0x3400 | signs
        payload = bits.tobytes()
        header = _header(
            {
                "one": _tensor("F16", [rows, columns], 0, n),
                "two": _tensor("F16", [rows, columns], n, 2 * n),
            }
        )
        archive = Archive(BytesIO(self._roundtrip(header + payload + payload)))
        stats = archive.sign_stats("one")
        self.assertEqual(stats["values"], rows * columns)
        self.assertEqual(stats["corrections"], len(signs[::37]))
        ordinary = len(codec.encode(payload, 2)[1]) + 9
        self.assertEqual(stats["saved_bytes"], ordinary - archive.packed_sizes["one"])
        self.assertGreater(stats["saved_bytes"], 0)
        self.assertFalse(any(archive.sign_stats("two").values()))

    def test_order(self) -> None:
        """Recover physical order regardless of JSON order or zero-size ties."""
        data = (
            _header(
                {
                    "scalar": _tensor("I32", [], 4, 8),
                    "empty": _tensor("BF16", [2, 0], 4, 4),
                    "__metadata__": {"author": "筒"},
                    "δ": _tensor("F16", [2], 0, 4),
                    "last": _tensor("U8", [0], 8, 8),
                }
            )
            + b"abcdefgh"
        )
        archive = Archive(BytesIO(self._roundtrip(data)))
        self.assertEqual(list(archive.info), ["δ", "empty", "scalar", "last"])
        self.assertEqual(archive.tensor("last"), b"")
        self.assertEqual(archive.tensor("scalar"), b"efgh")
        self.assertEqual(archive.tensor("δ"), b"abcd")
        for wrong in (data[:-1], data + b"z", data[:-1] + b"x"):
            with self.assertRaises(ValueError):
                archive.verify(original=BytesIO(wrong))

    def test_repeated_blocks(self) -> None:
        """Read references across tensors and inside one tensor in reverse order."""
        n = codec.BLOCK
        chunk = bytes(range(256)) * (n // 256)
        header = _header(
            {
                "twice": _tensor("U8", [2 * n + 4], 0, 2 * n + 4),
                "same": _tensor("I8", [n], 2 * n + 4, 3 * n + 4),
                "wide": _tensor("I32", [n // 4], 3 * n + 4, 4 * n + 4),
            }
        )
        blob = self._roundtrip(header + chunk * 2 + b"tail" + chunk * 2)
        archive = Archive(BytesIO(blob))
        self.assertEqual(archive.packed_sizes["same"], 9)
        self.assertGreater(archive.packed_sizes["wide"], 9)
        self.assertEqual(archive.tensor("wide"), chunk)
        copy = archive.tensor("same")
        copy[0] = 1
        self.assertEqual(archive.tensor("same"), chunk)
        self.assertEqual(list(archive.chunks("twice")), [chunk, chunk, b"tail"])

    def test_corruption(self) -> None:
        """A small literal + reference archive tolerates no truncation or trailing data."""
        header = _header({"x": _tensor("U8", [4], 0, 4), "y": _tensor("U8", [4], 4, 8)})
        blob = self._roundtrip(header + b"abcdabcd")
        for stop in range(len(blob)):
            with self.assertRaises(ValueError):
                Archive(BytesIO(blob[:stop])).verify()
        with self.assertRaises(ValueError):
            Archive(BytesIO(blob + b"!"))
        record = 8 + len(header) + 4
        ref = record + 9 + 4
        self.assertEqual(blob[ref], 3)
        for offset in (
            0,
            9,
            record - 1,
            record,
            record + 1,
            record + 5,
            record + 9,
            ref,
            ref + 1,
            ref + 5,
            len(blob) - 1,
        ):
            changed = bytearray(blob)
            changed[offset] ^= 1
            with self.assertRaises(ValueError):
                Archive(BytesIO(changed)).verify()

    def test_invalid_layouts(self) -> None:
        """Reject duplicate keys, malformed metadata, holes, overlaps and bad shapes."""
        tensor = _tensor("U8", [1], 0, 1)
        for raw in (
            b"[]",
            b'{"x":1,"x":2}',
            b'{"__metadata__":{"k":"v","k":"w"}}',
            b'{"\\ud800":{"dtype":"U8","shape":[0],"data_offsets":[0,0]}}',
            b'{"__metadata__":{"k":"\\ud800"}}',
        ):
            with self.assertRaises(ValueError):
                read_header(BytesIO(_prefix(raw)))
        for entries in (
            {"__metadata__": {"author": 1}},
            {"x": _tensor("bad", [1], 0, 1)},
            {"x": {**tensor, "unknown": 1}},
            {"x": {**tensor, "shape": [True]}},
            {"x": {**tensor, "shape": [-1]}},
            {"x": {**tensor, "data_offsets": [0]}},
            {"x": _tensor("I32", [], 0, 2)},
            {"x": _tensor("U8", [1], 1, 2)},
            {"x": tensor, "y": tensor},
        ):
            with self.assertRaises(ValueError):
                read_header(BytesIO(_header(entries)))
        with self.assertRaises(ValueError):
            read_header(BytesIO(binary("<Q", 100_000_001)))

    def test_no_clobber(self) -> None:
        """Both directions leave existing destinations untouched on failure."""
        self.source.write_bytes(_header({}))
        pack(self.source, self.archive)
        before = self.archive.read_bytes()
        with self.assertRaises(FileExistsError):
            pack(self.source, self.archive)
        with self.assertRaises(FileExistsError):
            unpack(self.archive, self.source)
        self.assertEqual(self.archive.read_bytes(), before)
        self.assertEqual(self.source.read_bytes(), _header({}))

    def test_no_partial_output(self) -> None:
        """An inconsistent source or a failed digest cannot publish a file."""
        header = _header({"x": _tensor("U8", [4], 0, 4)})
        for payload in (b"abc", b"abcde"):
            self.source.write_bytes(header + payload)
            with self.assertRaises(ValueError):
                pack(self.source, self.archive)
            self.assertEqual(set(self.root.iterdir()), {self.source})
        self.source.write_bytes(header + b"abcd")
        pack(self.source, self.archive)
        blob = self.archive.read_bytes()
        self.archive.write_bytes(blob[:-1] + bytes([blob[-1] ^ 1]))
        with self.assertRaises(ValueError):
            unpack(self.archive, self.destination)
        self.assertEqual(set(self.root.iterdir()), {self.source, self.archive})

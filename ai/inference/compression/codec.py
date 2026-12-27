"""Reversible byte transforms for one bounded block of weights.

For the byte transform, the sign bit and the high bit of the next
byte trade places. In BF16 and F32 this puts all eight exponent bits in
one byte. For F16 it also groups the top three fraction bits with them.
"""

from __future__ import annotations

import zlib
from struct import Struct

from numpy import (
    asarray,
    count_nonzero,
    errstate,
    frombuffer,
    isnan,
    minimum,
    packbits,
    uint8,
    unpackbits,
)

BLOCK = 2**20
_LENGTH = Struct("<I")
RAW = 0
DEFLATE = 1
PLANES = 2
HALF = 4
BFLOAT = 8
SIGNS = 16
NARROW = HALF | BFLOAT
METHODS = {
    kind | base
    for kind in (0, HALF, BFLOAT)
    for base in (RAW, DEFLATE, PLANES, SIGNS, SIGNS | PLANES)
}


def _swap(planes: list[bytes]) -> None:
    """Exchange the top bits of two byte streams. This is its own inverse."""
    high = frombuffer(planes[-1], dtype=uint8)
    low = frombuffer(planes[-2], dtype=uint8)
    changes = (high ^ low) & 128
    planes[-1] = (high ^ changes).tobytes()
    planes[-2] = (low ^ changes).tobytes()


def _prediction(high: bytes, columns: int) -> bytes:
    """Fit a majority sign per column using complete periods within the block."""
    if not 0 < columns <= len(high) // 16:
        return b""
    rows = len(high) // columns
    sample = frombuffer(high, dtype=uint8, count=rows * columns).reshape(rows, columns)
    negative = count_nonzero(sample & 128, axis=0)
    # Skip costly trials for blocks where sign prediction barely beats chance.
    if sum(minimum(negative, rows - negative)) > 0.45 * sample.size:
        return b""
    return _LENGTH.pack(columns) + packbits(negative > rows // 2).tobytes()


def _flip(high: bytes, header: bytes) -> bytes:
    """XOR a cyclic sign template. Even blocks starting mid-row are independent."""
    (columns,) = _LENGTH.unpack_from(header)
    signs = unpackbits(frombuffer(header, dtype=uint8, offset=4), count=columns) << 7
    result = frombuffer(high, dtype=uint8).copy()
    split = len(high) - len(high) % columns
    result[:split].reshape(-1, columns)[:] ^= signs
    result[split:] ^= signs[: len(high) - split]
    return result.tobytes()


def _huffman(data: bytes) -> bytes:
    encoder = zlib.compressobj(1, strategy=zlib.Z_HUFFMAN_ONLY)
    return encoder.compress(data) + encoder.flush()


def _inflate(data: bytes, size: int) -> bytes:
    decoder = zlib.decompressobj()
    try:
        output = decoder.decompress(data, size + 1)
    except zlib.error as exc:
        raise ValueError("Invalid compressed stream") from exc
    if not decoder.eof or decoder.unused_data or len(output) != size:
        raise ValueError("Invalid inflated length or trailing data")
    return output


def _lane(data: bytes, *, high: bool) -> bytes:
    # A pilot keeps us from trying LZ77 across millions of random fraction bits.
    sample = data[:4096]
    choices = [data]
    if high:
        choices.append(_huffman(data))
    if len(zlib.compress(sample, 1)) < len(sample) * 0.94:
        choices.append(zlib.compress(data, 1))
    return min(choices, key=len)


def _join(parts: list[bytes]) -> bytes:
    return b"".join(_LENGTH.pack(len(p)) for p in parts[:-1]) + b"".join(parts)


def _planes(planes: list[bytes], columns: int) -> list[tuple[int, bytes]]:
    header = _prediction(planes[-1], columns)
    ordinary = planes.copy()
    _swap(ordinary)
    parts = [_lane(p, high=i == len(ordinary) - 1) for i, p in enumerate(ordinary)]
    choices = [(PLANES, _join(parts))]
    if header:
        # Test both placements of the exception bit. Including it with the
        # exponent works well on binary16. BF16 needs all eight exponent bits.
        planes[-1] = _flip(planes[-1], header)
        predicted = [*parts[:-2], planes[-2], _lane(planes[-1], high=True)]
        choices.append((SIGNS, header + _join(predicted)))
        _swap(planes)
        parts[-2] = _lane(planes[-2], high=True)
        choices.append((SIGNS | PLANES, header + _join(parts)))
    return choices


def _encode(data: bytes, width: int, columns: int) -> tuple[int, bytes]:
    """Pick the smallest tested representation, with a literal fallback."""
    if not 0 < len(data) <= BLOCK or width not in {1, 2, 4, 8} or len(data) % width:
        raise ValueError("Bad block length or width")
    choices = [(RAW, data)]
    if width == 1 or len(data) < 4096 or len(zlib.compress(data[:4096], 1)) < 3000:
        choices.append((DEFLATE, zlib.compress(data, 1)))
    if width > 1 and len(data) >= 64:
        planes = [data[i::width] for i in range(width)]
        choices.extend(_planes(planes, columns))
    return min(choices, key=lambda pair: len(pair[1]))


def _split(data: bytes, length: int) -> tuple[bytes, bytes]:
    if len(data) <= 4:
        raise ValueError("Missing sign prediction")
    (columns,) = _LENGTH.unpack_from(data)
    n = 4 + (columns + 7) // 8
    if not 0 < columns <= length // 16 or n >= len(data):
        raise ValueError("Invalid sign prediction")
    if data[n - 1] & ((1 << (-columns % 8)) - 1):
        raise ValueError("Nonzero sign padding")
    return data[:n], data[n:]


def predicted_signs(method: int, payload: bytes, count: int) -> bytes:
    """Expand an encoded sign template to one 0 or 128 byte per scalar."""
    if not method & SIGNS:
        return b""
    if method not in METHODS or not 0 < count <= BLOCK // 2:
        raise ValueError("Invalid sign method or count")
    header, _ = _split(payload, count)
    return _flip(bytes(count), header)


def _decode(method: int, data: bytes, size: int, width: int) -> bytes:
    """Recover a block, capping the output of each individual stream."""
    if not 0 < len(data) <= size <= BLOCK or width not in {1, 2, 4, 8} or size % width:
        raise ValueError("Bad block length or width")
    if method == RAW and len(data) == size:
        return data
    if method == DEFLATE:
        return _inflate(data, size)
    header = b""
    length = size // width
    if method & SIGNS:
        header, data = _split(data, length)
    offset = (width - 1) * _LENGTH.size
    if (
        method not in {PLANES, SIGNS, SIGNS | PLANES}
        or width == 1
        or len(data) <= offset
    ):
        raise ValueError("Bad compression method or block")
    lengths: list[int] = [x for (x,) in _LENGTH.iter_unpack(data[:offset])]
    lengths.append(len(data) - offset - sum(lengths))
    planes: list[bytes] = []
    for n in lengths:
        if n <= 0 or n > length:
            raise ValueError("Invalid byte plane length")
        plane = data[offset : offset + n]
        offset += n
        planes.append(plane if n == length else _inflate(plane, length))
    if method & PLANES:
        _swap(planes)
    if header:
        planes[-1] = _flip(planes[-1], header)
    result = bytearray(size)
    for i, plane in enumerate(planes):
        result[i::width] = plane
    return bytes(result)


def encode(
    data: bytes, width: int, *, fp32: bool = False, columns: int = 0
) -> tuple[int, bytes]:
    """Also try narrower storage when *every* binary32 bit is recoverable."""
    ordinary = _encode(data, width, columns)
    if not fp32 or width != 4 or len(data) < 64:
        return ordinary
    words = frombuffer(data, dtype="<u4")
    if not (words & 65535).any():
        method, payload = _encode(
            asarray(words >> 16, dtype="<u2").tobytes(), 2, columns
        )
        return min(ordinary, (BFLOAT + method, payload), key=lambda pair: len(pair[1]))
    # All finite binary16 values widened to binary32 have 13 low zero bits.
    if (words[:256] & 8191).any():
        return ordinary
    with errstate(over="ignore", under="ignore", invalid="ignore"):
        half = asarray(frombuffer(data, dtype="<f4"), dtype="<f2")
    if isnan(half).any() or asarray(half, dtype="<f4").tobytes() != data:
        return ordinary
    method, payload = _encode(half.tobytes(), 2, columns)
    return min(ordinary, (HALF + method, payload), key=lambda pair: len(pair[1]))


def decode(method: int, data: bytes, size: int, width: int) -> bytes:
    """Restore the original bit patterns including signed zeros."""
    if method not in METHODS:
        raise ValueError("Unknown block method")
    if not method & NARROW:
        return _decode(method, data, size, width)
    if width != 4 or size % 4 or not 0 < size <= BLOCK:
        raise ValueError("Invalid narrowed block")
    half = _decode(method & ~NARROW, data, size // 2, 2)
    if method & BFLOAT:
        full = bytearray(size)
        full[2::4] = half[0::2]
        full[3::4] = half[1::2]
        return bytes(full)
    return asarray(frombuffer(half, dtype="<f2"), dtype="<f4").tobytes()

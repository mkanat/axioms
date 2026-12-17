"""Check recurring Boolean cells, including complements and idle clock slots."""

from __future__ import annotations

from .check import equal, require

MAX_WIDTH = 3


def approved(m: int, accepted: int, level: int, word: int) -> bool:
    """Give every false test its own finite first failure and all true tests none."""
    for k in range(level + 1):
        prefix = word & ((1 << k) - 1)
        keep = k < m or (k == m and (accepted >> prefix) & 1)
        if keep or level < m + 1 + prefix % 2:
            continue
        if not any(s == m or level < s + 2 for s in range(k)):
            return False
    return True


def slots(m: int, accepted: int) -> list[int]:
    """Delay, reorder, and interleave the emissions. Keep the last label in gaps."""
    events = []
    # All rejections have taken effect starting at level m+2.
    for level in range(m + 5):
        for word in range(1 << level):
            if approved(m, accepted, level, word):
                delay = (word * 41 + 7 * level) % 19
                events.append((level + delay, level, word))
    trace = []
    last = 0
    cutoff = 0
    transient = True
    seen: set[int] = set()
    for _, level, word in sorted(events):
        # Gaps may occur on either side of a transient label.
        trace.extend([last] * (word % 3 + 1))
        if transient:
            cutoff = len(trace)
        last = word % (1 << m)
        trace.append(last)
        transient = level < m + 2
        if level == m + 4:
            seen.add(last)
    # Repeat a full settled level after every possible transient event.
    for word in range(1 << (m + 5)):
        if approved(m, accepted, m + 5, word):
            trace.extend([last, last])
            if transient:
                cutoff = len(trace)
                transient = False
            last = word % (1 << m)
            trace.append(last)
    tail = trace[cutoff:]
    equal(set(tail), seen, m, accepted)
    equal(sum(1 << u for u in seen), accepted)
    return tail


def verify(m: int, support: int) -> int:
    """Compare every pair of truth tables over the trace and the prescribed cells."""
    trace = slots(m, support)
    # Collect occurrences by truth assignment once for each trace.
    at = [0] * (1 << m)
    for i, cell in enumerate(trace):
        at[cell] |= 1 << i
    answers = [0]
    for bit in at:
        answers += [mask | bit for mask in answers]
    # A failed implication is a nonempty difference on both interpretations.
    for left, a in enumerate(answers):
        for right, b in enumerate(answers):
            if bool(a & ~b) != bool(support & left & ~right):
                raise AssertionError((m, support, left, right))
    return len(answers) ** 2


def main() -> None:
    """Exercise every nonempty support on up to three coordinates."""
    count = tests = 0
    for width in range(MAX_WIDTH + 1):
        for support in range(1, 1 << (1 << width)):
            tests += verify(width, support)
            count += 1
    equal(count, 274)
    print("Supports checked", count, "truth-table implications", tests)
    # The third variable may require the union of the other two.
    x, y, z = 0b10101010, 0b11001100, 0b11110000
    support = (1 << 5) | (1 << 6)
    require(bool(support & z & ~x) and bool(support & z & ~y))
    equal(support & z & ~(x | y), 0)


if __name__ == "__main__":
    main()

"""64-Maze Blitz solver: bitset BFS over Python big integers.

Each maze becomes one big integer with one bit per cell.  The grid
bytes are translated to '0'/'1' (open cells '.', 'S', 'E' -> '1';
walls and the newline ending each row -> '0') and parsed as a binary
integer, both in C.  The zero newline bit at each row end is the wall
that stops a left/right step wrapping into the neighbouring row, and
the row stride is C + 1 bits.

Breadth-first search runs layer by layer on the frontier bitset: one
expansion is four big-int shifts and a few AND/ORs, all in C, however
many cells the frontier holds.  That wins whenever the frontier is
wide, but a one-cell-wide corridor (serpentine or perfect maze) pays
a full-width big-int operation per step.  So if the frontier is still
only a few cells wide after 64 layers, the search hands over to a
plain flat-array BFS seeded with the current frontier and distance,
which costs per visited cell instead of per layer.
"""

import os
import sys

# '.' (46), 'S' (83), 'E' (69) -> '1' (49); everything else -> '0' (48).
_TBL = bytes(49 if i in (46, 83, 69) else 48 for i in range(256))
_BITS_TO_GRID = str.maketrans("01", "#.")


def _flat_finish(size, stride, unseen, frontier, dist, target_bit):
    """Continue BFS on a bytearray.  Frontier cells sit at distance
    `dist`; `unseen` holds the open cells not yet reached.  Returns
    the distance to the target, or -1."""
    bits = format(unseen, "b").zfill(size)
    grid = bytearray(b"#" * stride)
    grid += bits.translate(_BITS_TO_GRID).encode()
    grid += b"#" * stride
    grid[size - 1 - target_bit + stride] = 69  # mark 'E' itself

    queue = []
    f = frontier
    while f:
        lsb = f & -f
        queue.append(size - lsb.bit_length() + stride)
        f ^= lsb

    append = queue.append
    head = 0
    level_end = len(queue)
    while head < len(queue):
        if head == level_end:
            dist += 1
            level_end = len(queue)
        p = queue[head]
        head += 1
        q = p - 1
        v = grid[q]
        if v != 35:  # not '#': open and unvisited
            if v == 69:
                return dist + 1
            grid[q] = 35
            append(q)
        q = p + 1
        v = grid[q]
        if v != 35:
            if v == 69:
                return dist + 1
            grid[q] = 35
            append(q)
        q = p - stride
        v = grid[q]
        if v != 35:
            if v == 69:
                return dist + 1
            grid[q] = 35
            append(q)
        q = p + stride
        v = grid[q]
        if v != 35:
            if v == 69:
                return dist + 1
            grid[q] = 35
            append(q)
    return -1


def solve(data):
    """data: whole input file as bytes. Returns list of answers."""
    n = len(data)
    pos = 0

    # Parse T, then each "R C", by scanning digits directly.  Every
    # number is followed by exactly one separator (space or newline).
    def read_int():
        nonlocal pos
        v = 0
        while pos < n and 48 <= data[pos] <= 57:
            v = v * 10 + (data[pos] - 48)
            pos += 1
        pos += 1  # skip the separator
        return v

    t = read_int()
    answers = []
    append = answers.append
    tbl = _TBL

    for _ in range(t):
        rows = read_int()
        cols = read_int()
        stride = cols + 1              # bits per row, newline included
        size = rows * stride           # bytes of grid text = bits
        grid = data[pos:pos + size]
        pos += size

        unseen = int(grid.translate(tbl), 2)
        # Byte offset i in the grid text is bit (size - 1 - i).
        start = 1 << (size - 1 - grid.find(83))        # 'S'
        target_bit = size - 1 - grid.find(69)          # 'E'
        target = 1 << target_bit

        frontier = start
        unseen ^= start
        dist = 0
        while frontier:
            dist += 1
            frontier = (
                (frontier << 1) | (frontier >> 1)
                | (frontier << stride) | (frontier >> stride)
            ) & unseen
            if frontier & target:
                append(dist)
                break
            unseen ^= frontier
            if dist == 64 and frontier and frontier.bit_count() * 3000 < size:
                # Narrow corridor: per-cell BFS is cheaper from here.
                append(_flat_finish(size, stride, unseen, frontier,
                                     dist, target_bit))
                break
        else:
            append(-1)

    return answers


def main():
    try:
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        out = ("\n".join(map(str, solve(data))) + "\n").encode()
        with open("/output/" + name[:-3] + ".out", "wb") as fh:
            fh.write(out)
    else:
        # No grader files (e.g. the listing's sample check): stdin/stdout.
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.write("\n".join(map(str, solve(data))) + "\n")


if __name__ == "__main__":
    main()

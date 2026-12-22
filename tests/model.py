"""Signed INT8 matrix product and a clocked nearest-neighbor model."""
import argparse
from itertools import product
from pathlib import Path
from random import Random


def dimension(a, b):
    n = len(a)
    if n not in (2, 4, 8) or len(b) != n:
        raise ValueError("choose two 2x2, 4x4 or 8x8 matrices")
    for matrix in (a, b):
        for row in matrix:
            if len(row) != n or any(type(x) is not int or not -128 <= x <= 127 for x in row):
                raise ValueError("expected a square signed INT8 matrix")
    return n


def gemm(a, b):
    n = dimension(a, b)
    return [[sum(a[i][k] * b[k][j] for k in range(n)) for j in range(n)]
            for i in range(n)]


def matrix(n, value):
    return [[value] * n for _ in range(n)]


def wavefront(a, b, *, skew=True):
    """One yielded frame per MAC edge. None on a link is a bubble."""
    n = dimension(a, b)
    east, south, acc = matrix(n, None), matrix(n, None), matrix(n, 0)
    for t in range(3 * n - 2):
        x, y = matrix(n, None), matrix(n, None)
        active = []
        for i, j in product(range(n), repeat=2):
            row_time = t - i if skew else t
            col_time = t - j if skew else t
            if j:
                x[i][j] = east[i][j - 1]
            elif 0 <= row_time < n:
                x[i][j] = a[i][row_time]
            if i:
                y[i][j] = south[i - 1][j]
            elif 0 <= col_time < n:
                y[i][j] = b[col_time][j]
            if x[i][j] is not None and y[i][j] is not None:
                acc[i][j] += x[i][j] * y[i][j]
                active.append((i, j))
        east, south = x, y
        yield active, [row[:] for row in acc]


def pack(matrix, width):
    fields = [x for row in matrix for x in row]
    return sum((x & ((1 << width) - 1)) << (width * i) for i, x in enumerate(fields))


def cases(n):
    ident = [[int(i == j) for j in range(n)] for i in range(n)]
    ramp = [[i * n + j - 2 for j in range(n)] for i in range(n)]
    yield matrix(n, -128), matrix(n, -128)
    yield matrix(n, 127), matrix(n, -128)
    yield matrix(n, 0), ramp
    yield ramp, matrix(n, 0)
    yield ident, ramp
    yield ramp, ident
    yield ramp, ramp
    if n == 2:
        yield [[1, -2], [3, 4]], [[-5, 6], [7, -8]]
        for i, j, k in product(range(n), repeat=3):
            a, b = matrix(n, 0), matrix(n, 0)
            a[i][k], b[k][j] = -3, 5
            yield a, b
    rng = Random(151 + n)
    for _ in range(128 if n == 2 else 16):
        yield tuple([[rng.randint(-128, 127) for _ in range(n)] for _ in range(n)]
                    for _ in range(2))


def check(n):
    if not __debug__:
        raise SystemExit("run with Python assertions enabled")
    assert pack([[1, -2], [3, 4]], 8) == 0x0403fe01
    assert gemm([[1, -2], [3, 4]], [[-5, 6], [7, -8]]) == [[-19, 22], [13, -14]]
    for bad in ([[1]], matrix(2, 128), matrix(2, -129), matrix(2, 0.0)):
        try:
            gemm(bad, matrix(2, 1))
        except ValueError:
            continue
        raise AssertionError(f"invalid input accepted {bad}")
    vectors = []
    killed = set()
    latency = 3 * n - 2
    for a, b in cases(n):
        expected = gemm(a, b)
        frames = list(wavefront(a, b))
        assert len(frames) == latency
        for t, (active, _) in enumerate(frames):
            assert active == [(i, j) for i, j in product(range(n), repeat=2)
                              if 0 <= t - i - j < n]
        assert frames[-1][1] == expected
        assert all(-(1 << 23) <= x < (1 << 23) for row in expected for x in row)
        mutants = {
            "no skew": list(wavefront(a, b, skew=False))[-1][1],
            "missing drain edge": frames[-2][1],
            "transposed B": gemm(a, list(zip(*b))),
            "narrow output": [[((x + 32768) % 65536) - 32768 for x in row]
                              for row in expected],
        }
        killed.update(name for name, value in mutants.items() if value != expected)
        request = pack(a, 8) | (pack(b, 8) << (n * n * 8))
        vectors.append(f"{request:x} {pack(expected, 24):x} {latency} {latency}")
    assert len(killed) == 4
    print(f"PASS {n}x{n} GEMM and forwarding models, {len(vectors)} cases, "
          f"{latency} MAC edges, four mutations detected")
    return vectors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vectors", type=Path)
    parser.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    if args.trace:
        for index, (active, acc) in enumerate(wavefront([[1, -2], [3, 4]], [[-5, 6], [7, -8]])):
            print(f"t={index} active={active} accumulators={acc}")
    else:
        rows = check(2)
        for size in (4, 8):
            check(size)
        if args.vectors:
            args.vectors.write_text("\n".join(rows) + "\n")

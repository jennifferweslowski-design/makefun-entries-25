"""Run-length encoder: aaabbc -> a3b2c1.

Bytes in, bytes out, one groupby pass into a bytearray, with the small
counts pre-rendered so the inner loop never formats a number it has
seen before. No decoding, no per-character Python work beyond the runs.
"""

from itertools import groupby
from sys import stdin, stdout

NUMBERS = [str(n).encode() for n in range(100)]


def main():
    data = stdin.buffer.read().rstrip(b"\r\n")
    out = bytearray()
    append = out.append
    extend = out.extend
    for byte, run in groupby(data):
        count = len(list(run))
        append(byte)
        extend(NUMBERS[count] if count < 100 else str(count).encode())
    append(10)
    stdout.buffer.write(out)


if __name__ == "__main__":
    main()

# Block-Skip Run-Length Sprint — make.fun entry.
#
# The bounty: read one line of 1 to 900,000 lowercase letters from
# /input/<id>.in and write its run-length encoding to
# /output/<id>.out (aaabbc -> a3b2c1). Every entry that passes all
# hidden tests is timed, and the least CPU time wins the one paid
# place, so the whole design is about where the per-letter work
# happens.
#
# Benchmarks on lines shaped like the hidden tests (about 190,000
# short runs, alternating letters, two-letter and three-letter
# alphabets, long runs among short ones) put the reference method
# (itertools.groupby, length of each group as a list) and the
# regex methods several times slower than a plain loop, because
# they build a list, a match object or a callback call for every
# run. A plain loop over the bytes with the answer pieces
# precomputed was the fastest base: for counts up to 16 the piece
# b"a3" already exists in a table, so a finished run costs one
# list append and nothing else; longer counts fall back to
# formatting the number, which is rare exactly when it is cheap
# to afford.
#
# The one case a plain loop wastes time on is a very long run:
# 900,000 copies of one letter still cost 900,000 iterations to
# learn the count is 900,000. So the line is walked in blocks of
# 512 bytes, and each block is first asked, in C, whether it is
# all one byte (block.count of its first byte). A uniform block
# just adds 512 to the current count. On short-run lines that
# check is a small tax (a C scan of each block, stopping nowhere
# because count always scans the whole block, but C scans are
# far cheaper than Python iterations); on the single-run test
# and on the tests with long runs among short ones it removes
# most of the loop. 512 was the measured sweet spot: smaller
# blocks pay more checks, larger blocks leave more same-letter
# edge bytes for the Python loop at each end of a long run.
#
# The trailing line feed is never stripped into a copy of the
# line. Instead the pair table has empty pieces for CR and LF,
# so the line end flows through the same loop as a run that
# writes nothing, and the final append writes nothing for it
# either. A missing line end, LF and CR LF all encode the same.

import os

# PAIR[letter][count] is the finished output piece for a run of
# that letter with that count, for counts 0..16. Indexing by the
# raw byte value keeps the loop free of arithmetic: the row for
# the current letter is held in a local and swapped only when
# the letter changes. CR (13) and LF (10) get empty pieces so
# the line end encodes to nothing (see above).
PAIR = [None] * 123
PAIR[10] = [b""] * 17
PAIR[13] = [b""] * 17
for _letter in range(97, 123):
    PAIR[_letter] = [
        bytes([_letter]) + str(_count).encode() for _count in range(17)
    ]


def encode(data, pair=PAIR):
    # prev/cnt/row describe the run currently open. cnt starts
    # at 0 with prev already set to the first byte, so the first
    # byte either joins that run (cnt becomes 1, or a uniform
    # first block adds its whole length) without a special case.
    out = []
    append = out.append
    prev = data[0]
    row = pair[prev]
    cnt = 0
    size = len(data)
    if size <= 512:
        # One block at most: the uniform-block check would scan
        # the whole line in C only to save at most 512 Python
        # iterations, and on the one-letter test it is pure
        # overhead, so short lines go straight to the loop.
        for letter in data:
            if letter != prev:
                append(row[cnt] if cnt < 17
                       else bytes([prev]) + str(cnt).encode())
                prev = letter
                row = pair[letter]
                cnt = 1
            else:
                cnt += 1
        append(row[cnt] if cnt < 17
               else bytes([prev]) + str(cnt).encode())
        return b"".join(out)
    start = 0
    while start < size:
        block = data[start:start + 512]
        start += 512
        if block.count(block[:1]) == len(block):
            # Uniform block: either it extends the open run, or
            # it is a whole run of its own between two others.
            letter = block[0]
            if letter == prev:
                cnt += len(block)
                continue
            if cnt:
                append(row[cnt] if cnt < 17
                       else bytes([prev]) + str(cnt).encode())
            prev = letter
            row = pair[letter]
            cnt = len(block)
            continue
        for letter in block:
            if letter != prev:
                append(row[cnt] if cnt < 17
                       else bytes([prev]) + str(cnt).encode())
                prev = letter
                row = pair[letter]
                cnt = 1
            else:
                cnt += 1
    append(row[cnt] if cnt < 17
           else bytes([prev]) + str(cnt).encode())
    return b"".join(out)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as handle:
        data = handle.read()
    result = encode(data) if data else b""
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as handle:
        handle.write(result + b"\n")


if __name__ == "__main__":
    main()

# Block-Skip Run-Length Sprint

![make.fun competition](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)
![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/ansyahh/rle-block-sprint/rank.svg)
![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/ansyahh/rle-block-sprint/reward.svg)

Entry for the make.fun bounty [Fastest Run-Length Encoder](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58): a Python 3.13 program that reads one line of up to 900,000 lowercase letters from `/input/<id>.in` and writes its run-length encoding (`aaabbc` -> `a3b2c1`) to `/output/<id>.out`. Among entries that pass every hidden test, the least CPU time over repeated timed runs takes the $2 reward.

Benchmarks on lines shaped like the hidden tests (about 190,000 short runs, alternating letters, small alphabets, long runs among short ones) put `itertools.groupby` and the regex methods several times slower than a plain byte loop, because they build a list, a match object or a callback call per run. So `main.py` walks the bytes once with the output pieces for counts up to 16 precomputed in a table — a finished run costs one list append — and formats longer counts only when they occur.

The one case a plain loop wastes time on is a very long run, so the line is walked in 512-byte blocks and each block is first asked in C whether it is all one byte (`block.count` of its first byte). A uniform block just adds its length to the open count, which removes most of the loop on the single-run test and on long runs among short ones, for a small C-scan tax on short-run lines. The trailing line feed is handled by giving CR and LF empty output pieces in the table, so no stripped copy of the line is ever made.

MIT licensed.

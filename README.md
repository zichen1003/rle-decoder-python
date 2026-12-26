# Fastest Run-Length Decoder in Python 3.13

![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)
![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/zichen1003/rle-decoder-python/rank.svg)
![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/zichen1003/rle-decoder-python/reward.svg)

Bounty: [make.fun bounty](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

Decodes one run-length line (pairs of a lowercase letter and its count, e.g. `a3b2c1` -> `aaabbc`) reading `/input/<id>.in` and writing the decoded string plus one LF to `/output/<id>.out`.

Approach: two C-level `bytes.translate` passes split the letters from the counts (digits deleted / letters blanked, then `split`), each letter is repeated its count of times from a precomputed table of single bytes, and the pieces are joined once. No regex import, no per-character Python loop.

Run: `python3 main.py`. Tests: `python3 test_main.py`.

make.fun bounty: https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8

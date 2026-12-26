"""Run-length decoder.

Input contract: the single file in INPUT_DIR (default /input) holds one
line made of (lowercase letter, decimal count) pairs, e.g. b"a3b2c1".
Output contract: OUTPUT_DIR (default /output) gets the same stem with a
.out suffix, containing each letter repeated count times, plus one LF.

Speed notes: instead of scanning pair by pair in Python, the letters
and the counts are separated by two bulk bytes.translate calls (both
run in C). Counts below 100 -- the overwhelming majority in practice --
are resolved through a prebuilt dict instead of int(), which measured
faster than map(int, ...) on the large practice inputs, and expansions
for counts below 20 are prebuilt objects reused for every pair. The
expansion is a single join.
"""

import os

# One immutable bytes object per letter a..z, reused for every repeat so
# the hot loop never allocates a fresh single-character bytes.
_LETTER_BYTES = [bytes([code]) for code in range(ord("a"), ord("z") + 1)]

# translate() table that turns every letter into a space. Applied to the
# input it leaves only the digit runs, which bytes.split() then returns
# as the list of count strings, in order. (bytes.translate wants a
# 256-byte table; the dict form only works for str.translate.)
_table = bytearray(range(256))
for _code in range(ord("a"), ord("z") + 1):
    _table[_code] = 0x20
_LETTERS_TO_SPACES = bytes(_table)
del _table, _code

# Deleting digits and whitespace from the input leaves exactly the
# letters, in pair order. Folding the whitespace (including the final
# LF) into this delete set means decode() needs no strip() copy of the
# whole input first; bytes.split() already ignores whitespace around
# the counts on the other pass.
_DIGITS_AND_SPACE = b"0123456789 \t\r\n"

# Prebuilt expansions for counts below 20 (single digits plus the teens,
# which are common in the large inputs): reusing these avoids allocating
# a fresh repeated-bytes object for every pair. Index 0 is b"" so a zero
# count expands to nothing, as letter * 0 would.
_SMALL_REPEATS = [
    [bytes([code]) * n for n in range(20)]
    for code in range(ord("a"), ord("z") + 1)
]

# Count-string -> int for every count below 100, looked up with the
# bound dict.get method. A miss (a count of 100 or more, or one with
# leading zeros) falls back to int() in decode().
_COUNT_VALUES = {str(n).encode(): n for n in range(100)}


def decode(raw):
    """Expand b'a3b2c1' (optional surrounding whitespace) to b'aaabbc'."""
    letters = raw.translate(None, _DIGITS_AND_SPACE)
    if not letters:
        return b""
    counts = raw.translate(_LETTERS_TO_SPACES).split()
    table = _LETTER_BYTES
    small = _SMALL_REPEATS
    cached = _COUNT_VALUES.get
    # The walrus in the condition resolves each count exactly once:
    # a cache hit (including 0, hence "is not None") is used as-is,
    # a miss is parsed by int(). The condition is always true for a
    # well-formed pair, so no pair is ever filtered out.
    pieces = [
        small[letter - 97][count] if count < 20
        else table[letter - 97] * count
        for letter, text in zip(letters, counts)
        if (count := cached(text)) is not None or (count := int(text)) is not None
    ]
    return b"".join(pieces)


def main():
    input_dir = os.environ.get("INPUT_DIR", "/input")
    output_dir = os.environ.get("OUTPUT_DIR", "/output")

    entries = os.listdir(input_dir)
    source_name = entries[0]
    with open(os.path.join(input_dir, source_name), "rb") as handle:
        payload = handle.read()

    if source_name.endswith(".in"):
        target_name = source_name[: -len(".in")] + ".out"
    else:
        target_name = source_name + ".out"

    # One write for the decoded bytes plus their trailing LF, and no
    # makedirs() stat on the common path where the output directory
    # already exists: only create it if the open proves it missing.
    result = decode(payload) + b"\n"
    target_path = os.path.join(output_dir, target_name)
    try:
        with open(target_path, "wb") as handle:
            handle.write(result)
    except FileNotFoundError:
        os.makedirs(output_dir, exist_ok=True)
        with open(target_path, "wb") as handle:
            handle.write(result)


if __name__ == "__main__":
    main()

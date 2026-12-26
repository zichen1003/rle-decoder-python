import random, time
from main import decode

assert decode(b"a3b2c1\n") == b"aaabbc"
assert decode(b"x10y1z3\n") == b"x" * 10 + b"yz" * 0 + b"y" + b"z" * 3
assert decode(b"k1000000\n") == b"k" * 1000000
assert decode(b"a2a3\n") == b"aaaaa"
assert decode(b"a1b1z1z1z10c9c99c999d100e101f110g1000h1001i10y9999x1a12b21w5\n") == (
    b"ab" + b"z" * 12 + b"c" * (9 + 99 + 999) + b"d" * 100 + b"e" * 101
    + b"f" * 110 + b"g" * 1000 + b"h" * 1001 + b"i" * 10 + b"y" * 9999
    + b"x" + b"a" * 12 + b"b" * 21 + b"w" * 5)
rng = random.Random(42)
for _ in range(200):
    pairs = [(rng.choice("abcdefghijklmnopqrstuvwxyz"), rng.choice([1,2,9,10,99,100,101,1000,5000])) for _ in range(rng.randint(1,200))]
    enc = "".join(f"{c}{n}" for c, n in pairs).encode() + b"\n"
    assert decode(enc) == "".join(c * n for c, n in pairs).encode()
# benchmark: 100k pairs, ~500k decoded
pairs = [(rng.choice("abcdefghijklmnopqrstuvwxyz"), rng.randint(1,9)) for _ in range(100000)]
enc = "".join(f"{c}{n}" for c, n in pairs).encode() + b"\n"
t0 = time.perf_counter()
for _ in range(20):
    out = decode(enc)
print("ok, decoded", len(out), "bytes; 20 runs in %.3fs" % (time.perf_counter() - t0))

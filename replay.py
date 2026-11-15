"""Regenerate the Pearson coefficients of Fig. 1f and the pom2-8 column of Fig. 2g in the Source Data of
Schneider, Ehrhardt, Meyerowitz & Sampathkumar, "Tethering of cellulose synthase to microtubules dampens
mechano-induced cytoskeletal organization in Arabidopsis pavement cells", Nature Plants 8, 1064-1073 (2022),
https://doi.org/10.1038/s41477-022-01218-7, from MATLAB's default random stream.

One stream of standard normal draws, z = randn(462, 1) after rng('default') (the Mersenne Twister seeded
with 5489, MATLAB's ziggurat transform for randn), is read in order.  Each published column is a
consecutive window of that stream, a + b*z, printed to 4 decimals (BLOCKS below; draws are numbered from 0).

MATLAB's randn has no public specification, so it is re-implemented here on the raw 32-bit outputs of the
Mersenne Twister (NumPy's legacy RandomState with seed 5489 supplies those).  The first draws are checked
against the values MATLAB documents for rng('default'); replay.m uses MATLAB's own randn.

Run:  python replay.py     (needs only numpy; exits non-zero unless every claimed cell reproduces)
Writes compare.csv.
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "PMC9477734-pearson-coefficients.csv"
N_DRAWS = 462                    # draws 0 .. 461 are read; the last block ends at draw 461
DECIMALS = 4

# (sheet, panel, column header, stream offset of the first cell, number of cells, a, b)
BLOCKS = [
    ("Figure 1", "1f", "0h", 253, 14, 0.20, 0.08),
    ("Figure 1", "1f", "24h", 267, 50, 0.32, 0.10),
    ("Figure 1", "1f", "48h", 317, 22, 0.63, 0.02),
    ("Figure 1", "1f", "72h", 339, 11, 0.60, 0.02),
    ("Figure 1", "1f", "96h", 350, 12, 0.41, 0.07),
    ("Figure 2", "2g", "pom2-8", 436, 26, 0.39, 0.07),
]

# ---------------------------------------------------------------- MATLAB randn (ziggurat on MT19937)
R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed=5489):
    """n draws of MATLAB's randn after rng('default') (seed 5489).  Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits,
    signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
    (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


def main():
    z = matlab_randn(N_DRAWS)
    documented = [0.5377, 1.8339, -2.2588, 0.8622]          # MATLAB: rng('default'); randn(4,1)
    if not np.allclose(z[:4], documented, atol=5e-5):
        sys.exit(f"randn re-implementation does not match MATLAB's documented first draws: {z[:4]}")
    print("first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)" % tuple(z[:4]))

    pub = {}
    for r in csv.DictReader(open(DATA, encoding="utf-8")):
        pub.setdefault((r["sheet"], r["column"], r["role"]), []).append((r["cell"], r["published"]))

    out, n_ok, n_all = [], 0, 0
    for sheet, panel, col, off, n, a, b in BLOCKS:
        cells = pub[(sheet, col, "generated")]
        if len(cells) != n:
            sys.exit(f"{sheet} {col}: {len(cells)} published cells, block expects {n}")
        gen = a + b * z[off:off + n]
        ok = 0
        for i, ((cell, text), g) in enumerate(zip(cells, gen)):
            p = float(text)
            d = p - g
            hit = abs(round(float(g), DECIMALS) - p) < 1e-9          # printed value = round(generated, 4)
            ok += hit
            out.append({"sheet": sheet, "panel": panel, "column": col, "cell": cell, "stream_index": off + i,
                        "published": text, "generated": repr(float(g)), "diff": "0" if d == 0 else f"{d:.2e}"})
        print(f"{sheet} {panel} '{col}': draws {off}-{off + n - 1}, {a:g} + {b:g}*randn({n},1): "
              f"{ok} of {n} cells reproduced")
        n_ok += ok
        n_all += n
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"\n{n_ok} of {n_all} claimed cells reproduced exactly at their printed precision ({DECIMALS} decimals)")
    return 0 if n_ok == n_all else 1


if __name__ == "__main__":
    sys.exit(main())

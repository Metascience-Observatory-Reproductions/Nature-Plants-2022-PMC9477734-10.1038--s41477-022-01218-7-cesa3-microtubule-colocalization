"""Search every numeric column of the paper's Source Data workbooks for windows that are an affine image
(a + b*z) of MATLAB's default randn stream, z = randn(8000,1) after rng('default').

    python window_search.py <file.xlsx> [<file.xlsx> ...]

For each run of at least W = 10 consecutive numeric cells in a column, every window of W cells is correlated
with every window of W draws; pairs with |r| > 0.995 are listed and then extended (least-squares a, b fitted
on the window, applied to the whole run of cells that follow) so that a hit can be judged by its residual.
Needs numpy and openpyxl.  The workbooks are the paper's supplementary files 9-16 (see README, "Run"); the
output of the run reported in the README is saved in screen/window_search.txt.
"""
import os
import sys
from pathlib import Path

import numpy as np
import openpyxl
from numpy.lib.stride_tricks import sliding_window_view as swv

from replay import matlab_randn

W = 10
THRESH = 0.995
N_STREAM = 8000


def main(files):
    z = matlab_randn(N_STREAM)
    sw = swv(z, W)
    sz = sw - sw.mean(1, keepdims=True)
    sz /= np.linalg.norm(sz, axis=1, keepdims=True)
    total = 0
    for f in files:
        wb = openpyxl.load_workbook(f, data_only=True, read_only=True)
        for ws in wb:
            rows = list(ws.iter_rows(values_only=True))
            ncol = max((len(r) for r in rows), default=0)
            runs_seen = hits = 0
            for c in range(ncol):
                col = [(i, r[c]) for i, r in enumerate(rows)
                       if c < len(r) and isinstance(r[c], (int, float)) and not isinstance(r[c], bool)]
                runs, cur = [], []
                for i, v in col:
                    if cur and i == cur[-1][0] + 1:
                        cur.append((i, v))
                    else:
                        if cur:
                            runs.append(cur)
                        cur = [(i, v)]
                if cur:
                    runs.append(cur)
                for run in runs:
                    if len(run) < W:
                        continue
                    runs_seen += 1
                    y = np.array([v for _, v in run], float)
                    yw = swv(y, W)
                    yz = yw - yw.mean(1, keepdims=True)
                    nrm = np.linalg.norm(yz, axis=1)
                    keep = nrm > 0
                    if not keep.any():
                        continue
                    yz = yz[keep] / nrm[keep, None]
                    idx = np.nonzero(keep)[0]
                    C = yz @ sz.T
                    best = {}
                    for a_, b_ in np.argwhere(np.abs(C) > THRESH):
                        s0 = int(idx[a_])
                        if s0 not in best or abs(C[a_, b_]) > abs(best[s0][1]):
                            best[s0] = (int(b_), float(C[a_, b_]))
                    # keep the best window per run start; report only first of consecutive starts
                    last = -99
                    for s0 in sorted(best):
                        off, r = best[s0]
                        if s0 == last + 1:
                            last = s0
                            continue
                        last = s0
                        n_ext = len(run) - s0
                        n_ext = min(n_ext, N_STREAM - off)
                        A = np.vstack([np.ones(n_ext), z[off:off + n_ext]]).T
                        co = np.linalg.lstsq(A, y[s0:s0 + n_ext], rcond=None)[0]
                        res = np.abs(y[s0:s0 + n_ext] - A @ co).max()
                        hits += 1
                        print(f"{os.path.basename(f)} [{ws.title}] col {openpyxl.utils.get_column_letter(c + 1)} "
                              f"row {run[s0][0] + 1} (+{n_ext} cells): draws {off}.. r={r:.6f}, "
                              f"a={co[0]:.5f} b={co[1]:.5f}, max residual {res:.2e} "
                              f"(spread of the cells {np.ptp(y[s0:s0 + n_ext]):.3g})")
            print(f"-- {os.path.basename(f)} [{ws.title}]: {runs_seen} runs of >= {W} cells searched, {hits} window(s) with |r| > {THRESH}")
            total += hits
    print(f"total windows listed: {total}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])

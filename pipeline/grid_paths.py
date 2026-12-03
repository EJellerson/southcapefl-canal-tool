"""Least-cost paths over a grid from many start cells, in about 13 bytes per cell.

The model is scikit-image's MCP_Geometric with fully_connected=True: 8 neighbors, and a step between two cells
costs the mean of their costs times the step length (1 or the square root of 2), so a path's cost is its travel
time when each cell holds seconds per cell. MCP needs about 75 bytes per cell, which a 110-million-cell grid like
Lee County's can't afford in 7 GB; this needs the float32 costs, a float64 running total and an int8 traceback.

    cum, tb = find_costs(cost, starts)       # cost: 2-D float32/float64, inf where impassable

tb[r, c] = k means the path to (r, c) came from (r - OFFSETS[k][0], c - OFFSETS[k][1]); -1 marks a start
cell and -2 a cell no path reaches. Needs numba.
"""
import numpy as np
from numba import njit

OFFSETS = np.array([(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)], np.int64)


@njit(cache=True)
def _push(hk, hv, size, key, val):
    if size == hk.shape[0]:                     # grow the heap
        nk = np.empty(hk.shape[0] * 2, hk.dtype)
        nv = np.empty(hv.shape[0] * 2, hv.dtype)
        nk[:size] = hk[:size]
        nv[:size] = hv[:size]
        hk, hv = nk, nv
    i = size
    while i > 0:
        p = (i - 1) >> 1
        if hk[p] <= key:
            break
        hk[i] = hk[p]
        hv[i] = hv[p]
        i = p
    hk[i] = key
    hv[i] = val
    return hk, hv, size + 1


@njit(cache=True)
def _run(cost, H, W, starts, offs, cum, tb):
    hk = np.empty(1 << 20, np.float64)
    hv = np.empty(1 << 20, np.int64)
    size = 0
    lens = np.empty(8, np.float64)
    for k in range(8):
        lens[k] = np.sqrt(float(offs[k, 0] * offs[k, 0] + offs[k, 1] * offs[k, 1]))
    for i in range(starts.shape[0]):
        s = starts[i]
        if tb[s] != -1:
            cum[s] = 0.0
            tb[s] = -1
            hk, hv, size = _push(hk, hv, size, 0.0, s)
    while size > 0:
        d = hk[0]
        u = hv[0]
        size -= 1                                  # pop: move the last item down from the root
        if size > 0:
            key = hk[size]
            val = hv[size]
            i = 0
            while True:
                c1 = 2 * i + 1
                if c1 >= size:
                    break
                c2 = c1 + 1
                m = c2 if (c2 < size and hk[c2] < hk[c1]) else c1
                if hk[m] >= key:
                    break
                hk[i] = hk[m]
                hv[i] = hv[m]
                i = m
            hk[i] = key
            hv[i] = val
        if d > cum[u]:
            continue                               # a stale entry
        r = u // W
        c = u - r * W
        cu = cost[u]
        for k in range(8):
            rr = r + offs[k, 0]
            cc = c + offs[k, 1]
            if rr < 0 or rr >= H or cc < 0 or cc >= W:
                continue
            v = rr * W + cc
            cv = cost[v]
            if not (cv >= 0.0 and cv < np.inf):    # impassable: inf, nan or negative
                continue
            nd = d + lens[k] * 0.5 * (cu + cv)
            if nd < cum[v]:
                cum[v] = nd
                tb[v] = k
                hk, hv, size = _push(hk, hv, size, nd, v)


def find_costs(cost, starts):
    """Cumulative cost (float64) and traceback (int8) from the nearest start, for every cell."""
    cost = np.ascontiguousarray(cost)
    H, W = cost.shape
    flat = cost.reshape(-1)
    st = np.asarray(starts, np.int64).reshape(-1, 2)
    if ((st[:, 0] < 0) | (st[:, 0] >= H) | (st[:, 1] < 0) | (st[:, 1] >= W)).any():
        raise ValueError("start points must all be within the cost array")
    cum = np.full(H * W, np.inf)
    tb = np.full(H * W, -2, np.int8)
    _run(flat, H, W, st[:, 0] * W + st[:, 1], OFFSETS, cum, tb)
    return cum.reshape(H, W), tb.reshape(H, W)

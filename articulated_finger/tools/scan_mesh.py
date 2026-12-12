"""STL loading, dense surface sampling, exact point-triangle distance and overlap depth (numpy / scipy only).

Used by scan_v5.py (dense collision scan with play). Ported from the v5b collision analysis (2026-12-11,
.agent-state/20261211-v5b-collision-scan/meshes.py). The winding-number test runs in chunks of <= 1500 triangles:
an unchunked run went past 9 GB and systemd-oomd killed it.
"""
import os
import struct

import numpy as np
from scipy.spatial import cKDTree


def read_stl(path):
    with open(path, 'rb') as fh:
        data = fh.read()
    if data[:5] == b'solid' and b'facet' in data[:400]:
        v = [list(map(float, l.split()[1:4])) for l in data.decode().splitlines() if l.strip().startswith('vertex')]
        return np.array(v).reshape(-1, 3, 3)
    n = struct.unpack('<I', data[80:84])[0]
    a = np.frombuffer(data, dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), count=n, offset=84)
    return a['v'].astype(float)


def sample(tri, h):
    """Points on every triangle on a barycentric grid with spacing <= h (vertices included); returns pts, tri index."""
    e = np.maximum(np.linalg.norm(tri[:, 1] - tri[:, 0], axis=1),
                   np.maximum(np.linalg.norm(tri[:, 2] - tri[:, 1], axis=1), np.linalg.norm(tri[:, 0] - tri[:, 2], axis=1)))
    nseg = np.maximum(1, np.ceil(e / h).astype(int))
    pts, idx = [], []
    for n in np.unique(nseg):
        sel = np.where(nseg == n)[0]
        ij = np.array([(i, j) for i in range(n + 1) for j in range(n + 1 - i)], float) / n
        w = np.column_stack([1 - ij.sum(1), ij[:, 0], ij[:, 1]])           # (m, 3)
        p = np.einsum('mk,tkd->tmd', w, tri[sel])                            # (t, m, 3)
        pts.append(p.reshape(-1, 3))
        idx.append(np.repeat(sel, len(w)))
    return np.concatenate(pts), np.concatenate(idx)


def pt_tri(p, a, b, c):
    """Closest points on triangles (a, b, c) to points p (all (n, 3)); Ericson's region test, vectorised."""
    ab, ac, ap = b - a, c - a, p - a
    d1, d2 = (ab * ap).sum(1), (ac * ap).sum(1)
    bp = p - b
    d3, d4 = (ab * bp).sum(1), (ac * bp).sum(1)
    cp = p - c
    d5, d6 = (ab * cp).sum(1), (ac * cp).sum(1)
    va = d3 * d6 - d5 * d4
    vb = d5 * d2 - d1 * d6
    vc = d1 * d4 - d3 * d2
    den = va + vb + vc
    den = np.where(np.abs(den) < 1e-30, 1e-30, den)
    v = vb / den
    w = vc / den
    res = a + ab * v[:, None] + ac * w[:, None]                             # interior
    # edges
    m = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    t = np.where(m, d1 / np.where(d1 - d3 == 0, 1e-30, d1 - d3), 0)
    res = np.where(m[:, None], a + ab * t[:, None], res)
    m2 = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    t = np.where(m2, d2 / np.where(d2 - d6 == 0, 1e-30, d2 - d6), 0)
    res = np.where(m2[:, None], a + ac * t[:, None], res)
    m3 = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
    t = np.where(m3, (d4 - d3) / np.where((d4 - d3) + (d5 - d6) == 0, 1e-30, (d4 - d3) + (d5 - d6)), 0)
    res = np.where(m3[:, None], b + (c - b) * t[:, None], res)
    # vertices
    res = np.where(((d1 <= 0) & (d2 <= 0))[:, None], a, res)
    res = np.where(((d3 >= 0) & (d4 <= d3))[:, None], b, res)
    res = np.where(((d6 >= 0) & (d5 <= d6))[:, None], c, res)
    return res


class Body:
    def __init__(self, name, path, h=0.25, tri=None):
        self.name = name
        self.tri = read_stl(path) if tri is None else np.asarray(tri, float)
        self.n = np.cross(self.tri[:, 1] - self.tri[:, 0], self.tri[:, 2] - self.tri[:, 0])
        self.n /= np.maximum(np.linalg.norm(self.n, axis=1), 1e-30)[:, None]
        self.pts, self.pidx = sample(self.tri, h)
        self.kd = cKDTree(self.pts)
        self.cpts, _ = sample(self.tri, 1.0)
        self.cpts = np.unique(np.round(self.cpts, 3), axis=0)
        self.ckd = cKDTree(self.cpts)
        _, self.parent = self.ckd.query(self.pts)                         # fine point -> nearest coarse point
        order = np.argsort(self.parent, kind='stable')
        self._order, self._starts = order, np.searchsorted(self.parent[order], np.arange(len(self.cpts) + 1))
        self.lo, self.hi = self.tri.reshape(-1, 3).min(0), self.tri.reshape(-1, 3).max(0)
        self.vol = abs(np.einsum('ij,ij->i', self.tri[:, 0], np.cross(self.tri[:, 1], self.tri[:, 2])).sum()) / 6

    def exact(self, q, k=12):
        """Exact distance from points q (local frame) to this surface, + sign (-1 inside by the nearest face normal)."""
        _, ii = self.kd.query(q, k=k)
        best = np.full(len(q), np.inf)
        sgn = np.ones(len(q))
        for j in range(ii.shape[1]):
            t = self.pidx[ii[:, j]]
            cpt = pt_tri(q, self.tri[t, 0], self.tri[t, 1], self.tri[t, 2])
            d = np.linalg.norm(q - cpt, axis=1)
            s = np.sign(((q - cpt) * self.n[t]).sum(1))
            better = d < best - 1e-12
            best = np.where(better, d, best)
            sgn = np.where(better, np.where(s == 0, 1, s), sgn)
        return best, sgn


def winding(p, tri):
    """Generalised winding number of points p (n, 3) for a closed mesh tri (m, 3, 3): ~1 inside, ~0 outside."""
    out = np.zeros(len(p))
    for i0 in range(0, len(tri), 1500):
        t = tri[i0:i0 + 1500]
        A = t[None, :, 0] - p[:, None]
        B = t[None, :, 1] - p[:, None]
        C = t[None, :, 2] - p[:, None]
        la, lb, lc = (np.linalg.norm(X, axis=2) for X in (A, B, C))
        det = np.einsum('ijk,ijk->ij', A, np.cross(B, C))
        den = la * lb * lc + np.einsum('ijk,ijk->ij', A, B) * lc + np.einsum('ijk,ijk->ij', A, C) * lb + np.einsum('ijk,ijk->ij', B, C) * la
        out += 2 * np.arctan2(det, den).sum(1)
    return out / (4 * np.pi)


def pair_distance(A, B, TA, TB, margin=1.0, refine=0.6):
    """Approximate-then-exact minimum surface distance between body A at world TA and B at TB (4x4).
    Returns (dmin, depth, worst point world) where depth > 0 = the deepest A point inside B (overlap estimate),
    or (None, 0, None) if the bounding boxes are farther apart than margin."""
    Rl = np.linalg.inv(TB) @ TA                                             # A local -> B local
    corners = np.array([[x, y, z] for x in (A.lo[0], A.hi[0]) for y in (A.lo[1], A.hi[1]) for z in (A.lo[2], A.hi[2])])
    cb = corners @ Rl[:3, :3].T + Rl[:3, 3]
    if np.any(cb.min(0) > B.hi + margin) or np.any(cb.max(0) < B.lo - margin):
        return None, 0.0, None
    qc = A.cpts @ Rl[:3, :3].T + Rl[:3, 3]
    dc, _ = B.ckd.query(qc)
    # coarse samples are <= ~0.75 mm from any surface point (h 1.0): fine work only near the closest coarse points
    if dc.min() > margin + 1.6:
        return float(dc.min()), 0.0, None
    sel = np.where(dc < dc.min() + 1.6)[0]
    fi = np.concatenate([A._order[A._starts[j]:A._starts[j + 1]] for j in sel])
    qa = A.pts[fi] @ Rl[:3, :3].T + Rl[:3, 3]
    d0, _ = B.kd.query(qa, distance_upper_bound=margin + 1.0)
    near = d0 < refine + 0.3
    if not near.any():
        return float(d0.min()), 0.0, None
    qn = qa[near]
    d, _ = B.exact(qn)
    i = int(np.argmin(d))
    dmin, depth, wpt = float(d[i]), 0.0, qn[i]
    if dmin < 0.12:
        # refine: resample A's triangles under the closest points at 0.03 and take exact distances; then the
        # winding number of the closest dense points in B decides overlap (depth = deepest inside point's distance)
        fsel = fi[np.where(near)[0][np.argsort(d)[:300]]]
        tris = np.unique(A.pidx[fsel])
        dp, _ = sample(A.tri[tris], 0.03)
        dq = dp @ Rl[:3, :3].T + Rl[:3, 3]
        dd, _ = B.exact(dq, k=16)
        j = int(np.argmin(dd))
        dmin, wpt = float(dd[j]), dq[j]
        cand = np.argsort(dd)[:400]
        ins = np.zeros(len(cand), bool)
        if dmin < 0.03:
            ins = winding(dq[cand], B.tri) > 0.5
        if ins.any():
            depth = float(dd[cand][ins].max())
            wpt = dq[cand][ins][np.argmax(dd[cand][ins])]
            dmin = 0.0
    wpt = (TB @ np.append(wpt, 1.0))[:3]
    return dmin, depth, wpt

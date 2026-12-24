"""Projection for the 3D close-up (camera exported by shot.py) and wheel geometry helpers."""
import json, math, os
import numpy as np
K = json.load(open(os.environ.get('TD_B3D', '/home/claude/b3d/out') + '/slow_proj.json')); C = K['cam']
c, r, u, d = (np.array(C[k], float) for k in 'crud'); F, CW, CH = C['f_px'], C['W'], C['H']


def proj(p):
    q = np.asarray(p, float) - c; z = q @ d
    return (CW / 2 + F * (q @ r) / z, CH / 2 - F * (q @ u) / z, z)


def le_point(j, s, phi_deg, x=-66.0):
    """leading edge of main blade j (0..5) at span s (0 hub .. 1 tip) with the wheel turned phi degrees."""
    rho = 6 + 12 * s; th = 2 * math.pi * j / 6 - 0.05 * s + math.radians(phi_deg)
    return (x, rho * math.cos(th), rho * math.sin(th))


def px_per_mm(p): return F / proj(p)[2]

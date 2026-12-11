"""Coordinates of the three generalization topologies (meters; index 0 = root).  [PROPOSED]

Radio rule as in tree16_v3: UDGM, communication range 50 m, interference range 100 m. Every layout is
built so that each non-root node has exactly one min-hop neighbour towards the root (checked by
gen_topologies.py); the dedicated_static schedule generator requires this.
"""
import math


def polar(r, deg):
    return (round(r * math.cos(math.radians(deg)), 2), round(r * math.sin(math.radians(deg)), 2))


# T_small_10n: 3 branches at 120 deg; depth 1-3, sparse (no comm links between branches)
T_SMALL_10N = [(0, 0),
               polar(45, 0), polar(45, 120), polar(45, 240),                       # depth 1
               polar(90, 0), polar(90, 120), polar(90, 240),                       # depth 2 (radial)
               (45.0, 45.0),                                                       # depth 2 (side of branch 0)
               polar(135, 0), polar(135, 120)]                                     # depth 3

# T_dense_24n: 8-node ring at 40 m around the root (ring neighbours hear each other, every ring node is
# within interference range of the others) -> high neighbour density near the root; radial spokes outward.
_ANG = [i * 45 for i in range(8)]
T_DENSE_24N = ([(0, 0)] + [polar(40, a) for a in _ANG] + [polar(80, a) for a in _ANG]
               + [polar(120, a) for a in (0, 90, 180, 270, 45)] + [polar(160, 0), polar(160, 180)])

# T_deep_20n: two long chains (6 and 5 hops, 45 m spacing) with side nodes on alternate chain nodes
T_DEEP_20N = ([(0, 0)] + [(45.0 * k, 0.0) for k in range(1, 7)] + [(-45.0 * k, 0.0) for k in range(1, 6)]
              + [(45.0, 45.0), (135.0, 45.0), (225.0, 45.0), (90.0, -45.0), (180.0, -45.0),
                 (-90.0, 45.0), (-180.0, 45.0), (-135.0, -45.0)])

LAYOUTS = {"t_small_10n": T_SMALL_10N, "t_dense_24n": T_DENSE_24N, "t_deep_20n": T_DEEP_20N}

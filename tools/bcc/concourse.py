"""Shared visible and physical datum for the four ground level slabs, metres."""

SLABS = [
    (-3.5, 64.7, 27.15, 49.54),
    (87.86, 123.5, 27.15, 49.54),
    (108.1, 123.49, 49.54, 78.91),
    (108, 134, 100.71, 172),
]
CENTRE = -0.041
THICKNESS = 0.097
FINISH = CENTRE + THICKNESS / 2

# East garden deck, between the existing level two slab edges.
DECK = (128.70, 190.12, 31.29, 45.24)
# Planted benches in the timber inlay. Centre, length and yaw in degrees.
ISLANDS = [
    (138.4, 38.35, 8.65, 78),
    (144.1, 42.56, 7.1, -9),
    (148.6, 34.22, 8.3, 12),
    (153.8, 39.97, 6.6, 54),
    (159.4, 43.06, 6.1, -6),
    (162.6, 34.35, 7.8, 19),
    (168.9, 39.24, 7.3, 75),
]

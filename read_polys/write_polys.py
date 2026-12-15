#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from itertools import chain


import struct

PointType = tuple[float, float]
PolyType = list[PointType]
PolysType = list[PolyType]
POLYS = [
    [(1.0, 2.5), (3.5, 4.0), (2.5, 1.5)],
    [(7.0, 1.2), (5.1, 3.0), (0.5, 7.5), (0.8, 9.0)],
    [(3.4, 6.3), (1.2, 0.5), (4.6, 9.2)],
]


class Point:
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"{type(self).__name__}({repr(self.x)}, {repr(self.y)})"


class Bbox:
    def __init__(self, p1: Point, p2: Point):
        self.p1 = p1
        self.p2 = p2


def get_bbox(polys: PolysType = POLYS) -> Bbox:
    x1 = min(x for x, _ in chain(*POLYS))
    y1 = min(y for _, y in chain(*POLYS))
    x2 = max(x for x, _ in chain(*POLYS))
    y2 = max(y for _, y in chain(*POLYS))
    return Bbox(Point(x1, y1), Point(x2, y2))

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from typing import BinaryIO
import struct
from itertools import chain
from read_polys.fieldmeta import Header, Bbox, Point

PointType = tuple[float, float]
PolyType = list[PointType]
PolysType = list[PolyType]
POLYS = [
    [(1.0, 2.5), (3.5, 4.0), (2.5, 1.5)],
    [(7.0, 1.2), (5.1, 3.0), (0.5, 7.5), (0.8, 9.0)],
    [(3.4, 6.3), (1.2, 0.5), (4.6, 9.2)],
]


def get_bbox(polys: PolysType = POLYS) -> Bbox:
    x1 = min(x for x, _ in chain(*POLYS))
    y1 = min(y for _, y in chain(*POLYS))
    x2 = max(x for x, _ in chain(*POLYS))
    y2 = max(y for _, y in chain(*POLYS))
    return Bbox(Point(x1, y1), Point(x2, y2))


def write_polys(f: BinaryIO) -> None:
    hdr = Header(0x1234, get_bbox(POLYS), len(POLYS))
    f.write(hdr._buf)
    for poly in POLYS:
        size = struct.calcsize("<i") + len(poly)
        f.write(struct.pack("<i", size))
        for pt in poly:
            f.write(struct.pack("<dd", *pt))


def read_polys(f: BinaryIO) -> PolysType:
    hdr = Header.from_file(f)
    polys: PolysType = []
    for poly_index in range(hdr.num_polys):
        poly_len = struct.unpack("<i", f.read(struct.calcsize("<i")))[0]
        poly_len -= 4
        poly: PolyType = []
        for pt_index in range(poly_len):
            pt: PointType = struct.unpack("<dd", f.read(struct.calcsize("<dd")))
            poly.append(pt)
        polys.append(poly)
    return polys


def test_write_read_polys():
    with open("polys.dat", "wb") as f:
        write_polys(f)
    with open("polys.dat", "rb") as f:
        polys = read_polys(f)
    assert POLYS == polys


if __name__ == "__main__":
    test_write_read_polys()

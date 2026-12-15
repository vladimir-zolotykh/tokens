#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from typing import BinaryIO, Self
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

    def __eq__(self, other):
        if isinstance(other, type(self)):
            return self.__dict__ == other.__dict__
        else:
            return NotImplemented

    @property
    def size(self):
        return struct.calcsize("<dd")

    def pack(self) -> bytes:
        return struct.pack("<dd", self.x, self.y)

    @classmethod
    def from_buf(cls, buf: memoryview | bytes) -> Self:
        return cls(*struct.unpack_from("<dd", buf[0:16]))


class Bbox:
    def __init__(self, p1: Point, p2: Point):
        self.p1 = p1
        self.p2 = p2

    def __eq__(self, other):
        if isinstance(other, type(self)):
            return self.__dict__ == other.__dict__
        else:
            return NotImplemented

    def __repr__(self):
        return f"{type(self).__name__}({repr(self.p1)}, {repr(self.p2)})"

    @property
    def size(self):
        return self.p1.size + self.p2.size

    def pack(self) -> bytes:
        return self.p1.pack() + self.p2.pack()

    @classmethod
    def from_buf(cls, buf: memoryview | bytes) -> Self:
        return cls(Point.from_buf(buf[0:16]), Point.from_buf(buf[16:32]))


def get_bbox(polys: PolysType = POLYS) -> Bbox:
    x1 = min(x for x, _ in chain(*POLYS))
    y1 = min(y for _, y in chain(*POLYS))
    x2 = max(x for x, _ in chain(*POLYS))
    y2 = max(y for _, y in chain(*POLYS))
    return Bbox(Point(x1, y1), Point(x2, y2))


def test_get_bbox():
    p1 = Point(0.5, 0.5)
    p2 = Point(7.0, 9.2)
    assert Bbox(p1, p2) == get_bbox(POLYS)


class Header:
    def __init__(self, magic: int, bbox: Bbox, num_polys: int):
        self.magic = magic
        self.bbox = bbox
        self.num_polys = num_polys

    @property
    def size(self):
        return struct.calcsize("<i") + self.bbox.size + struct.calcsize("<i")

    def pack(self) -> bytes:
        return (
            struct.pack("<i", self.magic)
            + self.bbox.pack()
            + struct.pack("<i", self.num_polys)
        )

    @classmethod
    def from_file(cls, f: BinaryIO) -> Self:
        buf = memoryview(f.read(cls.size))
        magic = struct.unpack_from("<i", buf[0:4])
        bbox = Bbox.from_buf(buf[4:36])
        num_polys = struct.unpack_from("<i", buf[36:40])
        return Bbox(magic, bbox, num_polys)


if __name__ == "__main__":
    hdr = Header(0x1234, get_bbox(POLYS), len(POLYS))
    with open("polys.dat", "wb") as f:
        f.write(hdr.pack())
    del hdr
    with open("polys.dat", "rb") as f:
        hdr = Header.from_file(f)
        print(hdr)

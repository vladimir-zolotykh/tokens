#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from typing import BinaryIO, Self, Iterator
import struct
from itertools import chain


if __package__:
    from .fieldmeta import BufLike, Header, Bbox, Point
else:
    from fieldmeta import BufLike, Header, Bbox, Point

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


class PolyMeta(type):
    def __new__(mcls, clsname, bases, clsdict):
        clsdict["_I"] = struct.Struct("<i")
        clsdict["_DD"] = struct.Struct("<dd")
        return super().__new__(mcls, clsname, bases, clsdict)


class Polygon(metaclass=PolyMeta):
    def __init__(self, bytesdata: bytes | memoryview):
        self.buf = memoryview(bytesdata)

    def iter_as(self, fmt) -> Iterator[tuple[float, float]]:
        if isinstance(fmt, str):
            size = struct.calcsize(fmt)
            get_obj = lambda buf: struct.unpack(fmt, buf)  # noqa: E731
        elif issubclass(fmt, BufLike):
            size = fmt.size
            get_obj = lambda buf: fmt.from_buf(buf)  # noqa: E731
        else:
            raise ValueError(f"{fmt}: must be str or BufLike")

        for off in range(0, len(self.buf), size):
            _slice = slice(off, off + size)
            yield get_obj(self.buf[_slice])

    def __repr__(self) -> str:
        args = ", ".join(repr(pt) for pt in self.iter_as(Point))
        return f"{type(self).__name__}({args})"

    @classmethod
    def from_file(cls, f: BinaryIO) -> Self:
        num_points = struct.unpack(cls._I.format, f.read(cls._I.size))[0] - 4
        poly_bytes = num_points * cls._DD.size
        return Polygon(f.read(poly_bytes))

    @classmethod
    def from_buf(cls, bytesdata: bytes | memoryview) -> Self:
        num_points = (
            struct.unpack_from(cls._I.format, bytesdata[slice(0, cls._I.size)])[0]
            - cls._I.size
        )
        poly_bytes = num_points * cls._DD.size
        _slice = slice(cls._I.size, cls._I.size + poly_bytes)
        return Polygon(bytesdata[_slice])


class Polygons(metaclass=PolyMeta):
    def __init__(self, bytesdata: bytes | memoryview):
        self.buf = memoryview(bytesdata)
        self.num_polys = None
        self.ptr: int = 0

    def __iter__(self):
        for k in range(self.num_polys):
            _slice = slice(self.ptr, None)
            poly = Polygon.from_buf(self.buf[_slice])
            self.ptr += len(poly.buf) + self._I.size
            yield poly

    @classmethod
    def from_file(cls, f: BinaryIO) -> Self:
        polys = Polygons(f.read())
        return polys


if __name__ == "__main__":
    with open("polys.dat", "rb") as f:
        hdr = Header.from_file(f)
        for _ in range(hdr.num_polys):
            poly = Polygon.from_file(f)
            # for t in poly.iter_as("<dd"):
            for t in poly.iter_as(Point):
                print(t)

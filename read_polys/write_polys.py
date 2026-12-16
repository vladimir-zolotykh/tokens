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


class Field:
    def __init__(self, offset: int):
        self.offset = offset

    def __set_name__(self, owner, name):
        self._name = name

    def __get__(self, instance, owner=None):
        if instance is None:
            return self
        return self.fetch(instance)

    def __set__(self, instance, val):
        self.drop(instance, val)


class FieldFmt(Field):
    def __init__(self, offset: int, fmt: str):
        super().__init__(offset)
        self.fmt = fmt

    def uu(self, instance):
        return slice(self.offset, self.offset + struct.calcsize(self.fmt))

    def fetch(self, instance):
        t = struct.unpack_from(self.fmt, instance._buf[self.uu(instance)])
        return t[0] if len(t) == 1 else t

    def drop(self, instance, val):
        instance._buf[self.uu(instance)] = struct.pack(self.fmt, val)


class FieldTyp(Field):
    def __init__(self, offset: int, typ: type):
        super().__init__(offset)
        self.typ = typ

    def uu(self, instance):
        return slice(self.offset, self.offset + instance._size)

    def fetch(self, instance):
        # return self.typ(instance._buf[self.uu(instance)])
        obj = self.typ.__new__(self.typ)
        obj._buf = instance._buf[self.uu(instance)]
        return obj

    def drop(self, instance, val):
        instance._buf[self.uu(instance)] = val._buf


class FieldMeta(type):
    def __new__(mcls, clsname, bases, clsdict):
        off: int = 0
        for key, val in clsdict.items():
            if key[:2] == "__" and key[-2:] == "__":
                continue
            if isinstance(val, FieldFmt):
                val.offset = off
                off += struct.calcsize(val.fmt)
            elif isinstance(val, FieldTyp):
                val.offset = off
                off += val.typ.size
            else:
                # raise TypeError("Must be FieldFmt or FieldTyp")
                pass

        clsdict["_size"] = off
        return super().__new__(mcls, clsname, bases, clsdict)

    @property
    def size(cls):
        return cls._size


class BufLike:
    def __init__(self, bytedata: bytes | memoryview):
        self._buf = bytedata


class Point(BufLike, metaclass=FieldMeta):
    _size = struct.calcsize("<dd")
    x = FieldFmt(0, "<d")
    y = FieldFmt(8, "<d")

    def __init__(self, x: float, y: float):
        super().__init__(bytearray(type(self).size))
        self.x = x
        self.y = y

    def __repr__(self):
        return f"{type(self).__name__}({repr(self.x)}, {repr(self.y)})"

    def __eq__(self, other):
        if isinstance(other, type(self)):
            return self.__dict__ == other.__dict__
        else:
            return NotImplemented

    def pack(self) -> bytes:
        return struct.pack("<dd", self.x, self.y)

    @classmethod
    def from_buf(cls, buf: memoryview | bytes) -> Self:
        return cls(*struct.unpack_from("<dd", buf[0:16]))


class Bbox(BufLike, metaclass=FieldMeta):
    # _size = 2 * Point._size
    _size = 2 * Point.size

    p1 = FieldTyp(0, Point)
    p2 = FieldTyp(16, Point)

    def __init__(self, p1: Point, p2: Point):
        super().__init__(bytearray(type(self).size))
        self.p1 = p1
        self.p2 = p2

    def __eq__(self, other):
        if isinstance(other, type(self)):
            return self.__dict__ == other.__dict__
        else:
            return NotImplemented

    def __repr__(self):
        return f"{type(self).__name__}({repr(self.p1)}, {repr(self.p2)})"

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


class Header(BufLike, metaclass=FieldMeta):
    _size = 2 * struct.calcsize("<i") + Bbox.size
    magic = FieldFmt(0, "<i")
    bbox = FieldTyp(4, Bbox)
    num_polys = FieldFmt(4 + Bbox.size, "<i")

    def __init__(self, magic: int, bbox: Bbox, num_polys: int):
        super().__init__(bytearray(type(self).size))
        self.magic = magic
        self.bbox = bbox
        self.num_polys = num_polys

    def __repr__(self):
        return f"{type(self).__name__}({repr(self.magic)}, {repr(self.bbox)}, {repr(self.num_polys)})"

    def pack(self) -> bytes:
        return (
            struct.pack("<i", self.magic)
            + self.bbox.pack()
            + struct.pack("<i", self.num_polys)
        )

    @classmethod
    def from_file(cls, f: BinaryIO) -> Self:
        buf = memoryview(f.read(cls.size))
        magic = struct.unpack_from("<i", buf[0:4])[0]
        bbox = Bbox.from_buf(buf[4:36])
        num_polys = struct.unpack_from("<i", buf[36:40])[0]
        return Header(magic, bbox, num_polys)


if __name__ == "__main__":
    hdr1 = Header(0x1234, get_bbox(POLYS), len(POLYS))
    with open("polys.dat", "wb") as f:
        f.write(hdr1.pack())
    with open("polys.dat", "rb") as f:
        hdr2 = Header.from_file(f)
    assert str(hdr1) == str(hdr2)

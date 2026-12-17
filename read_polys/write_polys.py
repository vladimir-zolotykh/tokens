#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from typing import BinaryIO, Self
from itertools import chain
import os
import io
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
        def __eq__(self, other) -> bool:
            if isinstance(other, type(self)):
                return self.__dict__ == other.__dict__
            else:
                return NotImplemented

        off: int = 0
        for key, val in clsdict.items():
            if key[:2] == "__" and key[-2:] == "__":
                continue
            if isinstance(val, str):
                fld = FieldFmt(off, val)
                clsdict[key] = fld
                off += struct.calcsize(val)
            elif isinstance(val, FieldMeta):
                fld = FieldTyp(off, val)
                clsdict[key] = fld
                off += val.size
            else:
                pass

        clsdict["_size"] = off
        clsdict["__eq__"] = __eq__
        return super().__new__(mcls, clsname, bases, clsdict)

    @property
    def size(cls):
        return cls._size


class BufLike:
    def __init__(self, bytedata: bytes | memoryview):
        self._buf = bytedata


class Point(BufLike, metaclass=FieldMeta):
    _fields = ["x", "y"]
    x = "<d"
    y = "<d"

    def __init__(self, x: float, y: float):
        super().__init__(bytearray(type(self).size))
        self.x = x
        self.y = y

    def __repr__(self):
        args = ", ".join(f"{repr(getattr(self, f))}" for f in self._fields)
        return f"{type(self).__name__}({args})"

    @classmethod
    def from_file(cls, f: BinaryIO) -> Self:
        obj = cls.__new__(cls)
        obj._buf = f.read(cls.size)
        return obj


class Bbox(BufLike, metaclass=FieldMeta):
    _fields = ["p1", "p2"]
    p1 = Point
    p2 = Point

    def __init__(self, p1: Point, p2: Point):
        super().__init__(bytearray(type(self).size))
        self.p1 = p1
        self.p2 = p2

    def __repr__(self):
        args = ", ".join(f"{repr(getattr(self, f))}" for f in self._fields)
        return f"{type(self).__name__}({args})"

    @classmethod
    def from_file(cls, f: BinaryIO) -> Self:
        obj = cls.__new__(cls)
        obj._buf = f.read(cls.size)
        return obj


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
    _fields = ["magic", "bbox", "num_polys"]
    magic = "<i"
    bbox = Bbox
    num_polys = "<i"

    def __init__(self, magic: int, bbox: Bbox, num_polys: int):
        super().__init__(bytearray(type(self).size))
        self.magic = magic
        self.bbox = bbox
        self.num_polys = num_polys

    def __repr__(self):
        args = ", ".join(f"{repr(getattr(self, f))}" for f in self._fields)
        return f"{type(self).__name__}({args})"

    @classmethod
    def from_file(cls, f: BinaryIO) -> Self:
        obj = cls.__new__(cls)
        obj._buf = f.read(cls.size)
        return obj


if __name__ == "__main__":
    hdr1 = Header(0x1234, get_bbox(POLYS), len(POLYS))
    with open("polys.dat", "wb") as f:
        f.write(hdr1._buf)
    with open("polys.dat", "rb") as f:
        hdr2 = Header.from_file(f)
    assert str(hdr1) == str(hdr2)


def test_point():
    p1 = Point(12.3, 24.2)
    with open("point.dat", "wb") as f:
        f.write(p1._buf)
    with open("point.dat", "rb") as f:
        p2 = Point.from_file(f)
    os.remove("point.dat")
    assert p1 == p2


def test_bbox():
    p1 = Point(12.3, 24.2)
    p2 = Point(25.6, 31.2)
    b = Bbox(p1, p2)
    b2 = Bbox.from_file(io.BytesIO(b._buf))
    assert b == b2


def test_header():
    hdr1 = Header(0x1234, get_bbox(POLYS), len(POLYS))
    hdr2 = Header.from_file(io.BytesIO(hdr1._buf))
    assert hdr1 == hdr2


def test_point_repr():
    p1 = Point(*(a1 := (23.3, 48.1)))
    assert repr(p1) == f"Point{a1}"
    p2 = Point(*(a2 := (51.2, 93.3)))
    bbox = Bbox(p1, p2)
    assert repr(bbox) == f"Bbox(Point{a1}, Point{a2})"
    hdr = Header(*(a := (int(0x1234), get_bbox(POLYS), len(POLYS))))
    assert repr(hdr) == f"Header{a}"

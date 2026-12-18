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

    def __get__(self, instance, owner=None):
        if instance is None:
            return self
        return self.fetch(instance)

    def __set__(self, instance, val):
        self.drop(instance, val)

    @property
    def _slice(self):
        return slice(self.offset, self.offset + self.size)


class FieldFmt(Field):
    def __init__(self, offset: int, fmt: str):
        super().__init__(offset)
        self.fmt = fmt

    @property
    def size(self):
        return struct.calcsize(self.fmt)

    def fetch(self, instance):
        t = struct.unpack_from(self.fmt, instance._buf[self._slice])
        return t[0] if len(t) == 1 else t

    def drop(self, instance, val):
        instance._buf[self._slice] = struct.pack(self.fmt, val)


class FieldTyp(Field):
    def __init__(self, offset: int, typ: type):
        super().__init__(offset)
        self.typ = typ

    @property
    def size(self):
        return self.typ.size

    def fetch(self, instance):
        obj = self.typ.__new__(self.typ)
        obj._buf = instance._buf[self._slice]
        return obj

    def drop(self, instance, val):
        instance._buf[self._slice] = val._buf


class FieldMeta(type):
    def __new__(mcls, clsname, bases, clsdict):
        def __init__(self, *args):
            super(type(self), self).__init__(bytearray(type(self).size))
            for name, val in zip(self._fields, args):
                setattr(self, name, val)

        def __eq__(self, other) -> bool:
            if isinstance(other, type(self)):
                return self.__dict__ == other.__dict__
            else:
                return NotImplemented

        def __repr__(self):
            args = ", ".join(f"{repr(getattr(self, f))}" for f in self._fields)
            return f"{type(self).__name__}({args})"

        @classmethod
        def from_file(cls, f: BinaryIO) -> Self:
            obj = cls.__new__(cls)
            obj._buf = f.read(cls.size)
            return obj

        off: int = 0
        fields: list[str] = []
        for key, val in clsdict.items():
            if key[:2] == "__" and key[-2:] == "__":
                continue
            if isinstance(val, (str, FieldMeta)):
                if isinstance(val, str):
                    fld = FieldFmt(off, val)
                    off += struct.calcsize(val)
                elif isinstance(val, FieldMeta):
                    fld = FieldTyp(off, val)
                    off += val.size
                clsdict[key] = fld
                fields.append(key)

            else:
                pass

        clsdict["_size"] = off
        clsdict["_fields"] = fields
        clsdict["__init__"] = __init__
        clsdict["__eq__"] = __eq__
        clsdict["__repr__"] = __repr__
        clsdict["from_file"] = from_file
        return super().__new__(mcls, clsname, bases, clsdict)

    @property
    def size(cls):
        return cls._size


class BufLike:
    def __init__(self, bytedata: bytes | memoryview):
        self._buf = bytedata


class Point(BufLike, metaclass=FieldMeta):
    x = "<d"
    y = "<d"


class Bbox(BufLike, metaclass=FieldMeta):
    p1 = Point
    p2 = Point


def get_bbox(polys: PolysType = POLYS) -> Bbox:
    x1 = min(x for x, _ in chain(*POLYS))
    y1 = min(y for _, y in chain(*POLYS))
    x2 = max(x for x, _ in chain(*POLYS))
    y2 = max(y for _, y in chain(*POLYS))
    return Bbox(Point(x1, y1), Point(x2, y2))


class Header(BufLike, metaclass=FieldMeta):
    magic = "<i"
    bbox = Bbox
    num_polys = "<i"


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
    for _ in range(hdr.num_polys):
        poly_len = struct.unpack(f.read(struct.calcsize("<i")))
        poly_len -= 4
        poly: PolyType = []
        for _ in range(poly_len // struct.calcsize("<dd")):
            pt: PointType = struct.unpack("<dd")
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
    hdr1 = Header(0x1234, get_bbox(POLYS), len(POLYS))
    with open("polys.dat", "wb") as f:
        f.write(hdr1._buf)
    with open("polys.dat", "rb") as f:
        hdr2 = Header.from_file(f)
    assert str(hdr1) == str(hdr2)

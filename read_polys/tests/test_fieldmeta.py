import io
import os
from read_polys.fieldmeta import Header, Bbox, Point
from read_polys.write_polys import POLYS, get_bbox


def test_get_bbox():
    p1 = Point(0.5, 0.5)
    p2 = Point(7.0, 9.2)
    assert Bbox(p1, p2) == get_bbox(POLYS)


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


def test_point_repr():
    p1 = Point(*(a1 := (23.3, 48.1)))
    assert repr(p1) == f"Point{a1}"
    p2 = Point(*(a2 := (51.2, 93.3)))
    bbox = Bbox(p1, p2)
    assert repr(bbox) == f"Bbox(Point{a1}, Point{a2})"
    hdr = Header(*(a := (int(0x1234), get_bbox(POLYS), len(POLYS))))
    assert repr(hdr) == f"Header{a}"


def test_header():
    hdr1 = Header(0x1234, get_bbox(POLYS), len(POLYS))
    hdr2 = Header.from_file(io.BytesIO(hdr1._buf))
    assert hdr1 == hdr2


def test_header_write_read():
    hdr1 = Header(0x1234, get_bbox(POLYS), len(POLYS))
    with open("polys.dat", "wb") as f:
        f.write(hdr1._buf)
    with open("polys.dat", "rb") as f:
        hdr2 = Header.from_file(f)
    assert str(hdr1) == str(hdr2)

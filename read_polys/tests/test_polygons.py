from textwrap import dedent
import pytest
from read_polys.fieldmeta import Point, Header
from read_polys.write_polys import Polygon, Polygons


def test_polygon_fmt(capsys):
    with open("polys.dat", "rb") as f:
        hdr = Header.from_file(f)
        for _ in range(hdr.num_polys):
            poly = Polygon.from_file(f)
            for t in poly.iter_as("<dd"):
                print(t)
    assert capsys.readouterr().out == dedent(
        """\
(1.0, 2.5)
(3.5, 4.0)
(2.5, 1.5)
(7.0, 1.2)
(5.1, 3.0)
(0.5, 7.5)
(0.8, 9.0)
(3.4, 6.3)
(1.2, 0.5)
(4.6, 9.2)
"""
    )


def test_polygon_point(capsys):
    with open("polys.dat", "rb") as f:
        hdr = Header.from_file(f)
        for _ in range(hdr.num_polys):
            poly = Polygon.from_file(f)
            for t in poly.iter_as(Point):
                print(t)
    assert capsys.readouterr().out == dedent(
        """\
Point(1.0, 2.5)
Point(3.5, 4.0)
Point(2.5, 1.5)
Point(7.0, 1.2)
Point(5.1, 3.0)
Point(0.5, 7.5)
Point(0.8, 9.0)
Point(3.4, 6.3)
Point(1.2, 0.5)
Point(4.6, 9.2)
"""
    )


@pytest.mark.parametrize(
    "func",
    [
        test_polygon_fmt,
        test_polygon_point,
    ],
)
def test_polygon(capsys, func):
    func(capsys)


def test_polygons_iter(capsys):
    with open("polys.dat", "rb") as f:
        hdr = Header.from_file(f)
        polys = Polygons.from_file(f)
        polys.num_polys = hdr.num_polys
        poly: Polygon
        for poly in polys:
            print(poly)
    assert capsys.readouterr().out == dedent(
        """\
Polygon(Point(1.0, 2.5), Point(3.5, 4.0), Point(2.5, 1.5))
Polygon(Point(7.0, 1.2), Point(5.1, 3.0), Point(0.5, 7.5), Point(0.8, 9.0))
Polygon(Point(3.4, 6.3), Point(1.2, 0.5), Point(4.6, 9.2))
"""
    )

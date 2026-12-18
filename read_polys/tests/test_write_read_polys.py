from read_polys.write_polys import POLYS, write_polys, read_polys


def test_write_read_polys():
    with open("polys.dat", "wb") as f:
        write_polys(f)
    with open("polys.dat", "rb") as f:
        polys = read_polys(f)
    assert POLYS == polys

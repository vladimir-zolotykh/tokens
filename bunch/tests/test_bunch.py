import pytest
from bunch.bunch import Bunch, Point


def test_bunch_slots():
    p = Point()
    with pytest.raises(AttributeError, match="'Point' object has no attribute 'z'"):
        p.z = 10.0


def test_bunch_methods_not_supported():
    with pytest.raises(UserWarning, match="methods are not supported"):

        class P(Bunch):
            def sum(self):
                return self.x + self.y


def test_bunch_generated_init():
    with pytest.raises(UserWarning, match="'z': was never used"):
        Point(z=12)


def test_bunch_cannot_overwrite():
    with pytest.raises(TypeError, match="Cannot overwrite '__init__'"):

        class P(Bunch):
            def __init__():
                pass


def test_bunch_point():
    p = Point()
    assert str(p) == "Point()"
    p = Point(color="red")
    assert str(p) == "Point(color='red')"

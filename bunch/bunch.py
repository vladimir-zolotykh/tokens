#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
import warnings
import pytest


class BunchMeta(type):
    def __new__(mcls, clsname, bases, clsdict):
        defaults = {}

        def __init__(self, **kwargs):
            for key, val in defaults.items():
                setattr(self, key, kwargs.pop(key) if key in kwargs else defaults[key])
            if kwargs:
                kw = ", ".join(f"{a!r}" for a in kwargs)
                warnings.warn(f"{kw}: was never used")

        def __repr__(self) -> str:
            args = [
                f"{key}={val2!r}"
                for key, val in defaults.items()
                if (val2 := getattr(self, key)) != val
            ]
            return f'{type(self).__name__}({", ".join(args)})'

        newdict = {"__slots__": [], "__init__": __init__, "__repr__": __repr__}
        for key, val in clsdict.items():
            if key[:2] == "__" and key[-2:] == "__":
                if key in newdict:
                    raise TypeError(f"Cannot overwrite {key!r}")
                else:
                    newdict[key] = val
            elif callable(val):
                warnings.warn(f"{key!r}: methods are not supported")
            else:
                defaults[key] = val
        newdict["__slots__"] = defaults

        return super().__new__(mcls, clsname, bases, newdict)


class Bunch(metaclass=BunchMeta):
    pass


class Point(Bunch):
    x = 0.0
    y = 0.0
    color = "yellow"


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


if __name__ == "__main__":
    p = Point(color="red")
    print(p)

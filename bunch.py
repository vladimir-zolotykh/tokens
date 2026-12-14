#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
import re
import warnings
from textwrap import dedent
import pytest


class BunchMeta(type):
    def __new__(mcls, clsname, bases, clsdict):
        defaults = {}

        def __init__(self, **kwargs):
            for key, val in defaults.items():
                setattr(self, key, kwargs.pop(key) if key in kwargs else val)
            if kwargs:
                kws = ", ".join(f"{k!r}" for k in kwargs.values())
                warnings.warn(f"No slots left for {kws}")

        def __repr__(self):
            kws = ", ".join(
                f"{k}={v2}"
                for k, v in defaults.items()
                if v != (v2 := getattr(self, k))
            )
            return f"{type(self).__name__}({kws})"

        newdict = {"__slots__": [], "__init__": __init__, "__repr__": __repr__}
        for key, val in clsdict.items():
            if key[:2] == "__" and key[-2:] == "__":
                if key in newdict:
                    raise TypeError(f"cannot overwrite {key}")
                newdict[key] = val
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


def test_bunch_def_dunder():
    class Exercise(Bunch):
        name = "squat"
        weight = 82.5

        def __str__(self):
            return f"{type(self).__name__}({self.name!r}, {self.weight})"

    e = Exercise()
    assert str(e) == "Exercise('squat', 82.5)"


def test_bunch_no_slots_left():
    class Point(Bunch):
        x = 0.0

    p = Point()
    with pytest.raises(
        AttributeError, match=re.escape("'Point' object has no attribute 'z'")
    ):
        p.z = 2


def test_bunch_extra_arguments():
    class Point(Bunch):
        x = 0.0
        y = 0.0
        color = "yellow"

    with pytest.raises(
        UserWarning,
        match="No slots left for 'circle'",
    ):
        Point(x=1.0, shape="circle")


def test_bunch_cannot_overwrite():

    with pytest.raises(TypeError, match="cannot overwrite __init__"):

        class Point(Bunch):
            def __init__(self, *args):
                pass


def test_bunch_base(capsys):
    print(Point())
    print(Point(color="red"))
    assert capsys.readouterr().out == dedent(
        """\
Point()
Point(color=red)
"""
    )


if __name__ == "__main__":
    p1 = Point()
    print(p1)  # Point()
    p2 = Point(color="red")
    print(p2)  # Point(color='red')

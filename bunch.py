#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK


class BunchMeta(type):
    def __new__(mcls, clsname, bases, clsdict):

        return super().__new__(mcls, clsdict, bases, clsdict)


class Bunch(metaclass=BunchMeta):
    pass


class Point(Bunch):
    x = 0.0
    y = 0.0
    color = "yellow"


if __name__ == "__main__":
    p1 = Point()
    print(p1)  # Point()
    p2 = Point(color="red")
    print(p2)  # Point(color='red')

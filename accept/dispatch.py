#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from types import MethodType
from functools import wraps
from inspect import signature, _empty


class MultiDict(dict):
    def __setitem__(self, key, val):
        if key[:2] == "__" and key[-2:] == "__":
            super().__setitem__(key, val)
        else:
            mm = self.setdefault(key, MultiMethod())
            mm.register(val)
            super().__setitem__(key, mm)


class MultiMethod:
    def __init__(self):
        self.methods = {}

    def register(self, func):
        sig = signature(func)
        typ = tuple()
        for name, parm in sig.parameters.items():
            if name == "self":
                continue
            if parm.annotation is _empty:
                raise TypeError(f"{parm.name}: all parameters must be annotated")
            if parm.default is not _empty:
                self.methods[typ] = func
            typ = typ + (parm.annotation,)
        self.methods[typ] = func

    def __get__(self, instance, owner=None):
        if instance is None:
            return self
        return MethodType(self, instance)

    def __call__(self, *args):
        typ = tuple(type(a) for a in args[1:])
        return self.methods[typ](*args)


class MultiMeta(type):
    @classmethod
    def __prepare__(mcls, clsname, bases, **kwargs):
        return MultiDict()


def show_types(func):
    sig = signature(func)
    typ = []

    @wraps(func)
    def wrapper(*args):
        bound = sig.bind(*args)
        for name, parm in sig.parameters.items():
            if name == "self":
                continue
            if parm.default is not _empty and name not in bound.arguments:
                typ.append(f"{parm.annotation.__name__}[{parm.default}]")
            else:
                typ.append(parm.annotation.__name__)

        print(f"{func.__name__}-{'-'.join(typ)}{args[1:]}")
        res = func(*args)
        return res

    return wrapper


class Box(metaclass=MultiMeta):
    @show_types
    def add(self, x: int, y: int) -> int:
        return x + y

    @show_types
    def add(self, x: float, y: float = 3.2) -> float:  # noqa: F811
        return x + y

    @show_types
    def add(self, x: str, y: str) -> str:  # noqa: F811
        return x + y


if __name__ == "__main__":
    box = Box()
    box.add(3, 4)
    box.add(3.14, 7.17)
    box.add(3.14)
    box.add("foo", "bar")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from itertools import islice
from inspect import signature
from node import Node, Num, Plus, Minus, Mul, Div
from parser import Parser


class UnderDict(dict):
    def __setitem__(self, key, val):
        if key[:2] == "__" and key[-2:] == "__":
            super().__setitem__(key, val)
        elif key == "_":
            sig = signature(val)
            parm = next(islice(iter(sig.parameters.values()), 1, None))
            super().__setitem__(parm.annotation.__name__, val)
        else:
            super().__setitem__(key, val)  # pass `visitor' unchanged


class UnderMeta(type):
    @classmethod
    def __prepare__(mcls, bases, clsdict, **kwds):
        return UnderDict()


class Evaluator(metaclass=UnderMeta):
    def visit(self, n: Node) -> float:
        name = type(n).__name__

        def visit_generic(n: Node):
            raise TypeError(f"Method {name} not found")

        method = getattr(self, name, visit_generic)
        return method(n)

    def _(self, n: Num) -> float:
        return n.val

    def _(self, n: Plus) -> float:
        return self.visit(n.left) + self.visit(n.right)

    def _(self, n: Minus) -> float:
        return self.visit(n.left) - self.visit(n.right)

    def _(self, n: Mul) -> float:
        return self.visit(n.left) * self.visit(n.right)

    def _(self, n: Div) -> float:
        return self.visit(n.left) / self.visit(n.right)


if __name__ == "__main__":
    n: Node = Parser().parse("2 + (3 * 4) + 5")
    print(Evaluator().visit(n))

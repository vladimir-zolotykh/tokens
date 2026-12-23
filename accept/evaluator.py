#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from itertools import islice
from inspect import signature
from parser import Parser
from node import Node, Num, Plus, Minus, Mul, Div
from dispatch import MultiMeta


class Visitor:
    def visit(self, n: Node):
        name: str = f"visit_{type(n).__name__}"

        def visit_generic(self, n: Node):
            raise TypeError(f"{name}: not found")

        method = getattr(self, name, visit_generic)
        return method(n)


class Evaluator(Visitor):
    def visit_Num(self, n: Num) -> Node:
        return float(n.val)

    def visit_Plus(self, n: Plus) -> float:
        return self.visit(n.left) + self.visit(n.right)

    def visit_Minus(self, n: Minus) -> Node:
        return self.visit(n.left) - self.visit(n.right)

    def visit_Mul(self, n: Mul) -> Node:
        return self.visit(n.left) * self.visit(n.right)

    def visit_Div(self, n: Div) -> Node:
        return self.visit(n.left) / self.visit(n.right)


class MultiDict(dict):
    def __setitem__(self, key, val):
        if key[:2] == "__" and key[-2:] == "__":
            super().__setitem__(key, val)
        else:
            sig = signature(val)
            n = next(islice(iter(sig.parameters.values()), 1, None))
            newkey = f"visit_{n.annotation.__name__}"
            super().__setitem__(newkey, val)


class RenameMeta(type):
    def __new__(mcls, clsname, bases, clsdict):
        newdict = dict(clsdict)

        def visit(self, n):
            name: str = f"visit_{type(n).__name__}"

            def visit_generic(n: Node):
                raise TypeError(f"{name}: not found")

            method = getattr(self, name, visit_generic)
            return method(n)

        newdict["visit"] = visit

        return super().__new__(mcls, clsname, bases, newdict)

    @classmethod
    def __prepare__(mcls, clsname, bases, **kwds):
        return MultiDict()


class EvaluatorX(metaclass=RenameMeta):
    def visit(self, n: Num) -> Node:
        return float(n.val)

    def visit(self, n: Plus) -> float:  # noqa: F811
        return self.visit(n.left) + self.visit(n.right)

    def visit(self, n: Minus) -> Node:  # noqa: F811
        return self.visit(n.left) - self.visit(n.right)

    def visit(self, n: Mul) -> Node:  # noqa: F811
        return self.visit(n.left) * self.visit(n.right)

    def visit(self, n: Div) -> Node:  # noqa: F811
        return self.visit(n.left) / self.visit(n.right)


class EvaluatorY(metaclass=MultiMeta):
    def visit(self, n: Num) -> Node:
        return float(n.val)

    def visit(self, n: Plus) -> float:  # noqa: F811
        return self.visit(n.left) + self.visit(n.right)

    def visit(self, n: Minus) -> Node:  # noqa: F811
        return self.visit(n.left) - self.visit(n.right)

    def visit(self, n: Mul) -> Node:  # noqa: F811
        return self.visit(n.left) * self.visit(n.right)

    def visit(self, n: Div) -> Node:  # noqa: F811
        return self.visit(n.left) / self.visit(n.right)


if __name__ == "__main__":
    n: Node = Parser().parse("2 + (3 * 4) + 5")
    print(Evaluator().visit(n))
    print(EvaluatorX().visit(n))
    print(EvaluatorY().visit(n))

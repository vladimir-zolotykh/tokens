#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from inspect import signature
from parser import Parser
from node import Node, Num, Plus, Minus, Mul, Div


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
        sig = signature(val)
        n = next(sig.parameters.values())
        newkey = f"visit_{n.annotation.__name__}"
        super().__setitem__(newkey, val)


class RenameMeta(type):
    def __new__(mcls, clsname, bases, clsdict):
        def visit(self, n):
            name: str = f"visit_{type(n).__name__}"

            def visit_generic(self, n: Node):
                raise TypeError(f"{name}: not found")

            method = getattr(self, name, visit_generic)
            return method(n)

        clsdict["visit"] = visit

        return super().__new__(mcls, clsname, bases, clsdict)

    @classmethod
    def __prepare__():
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


if __name__ == "__main__":
    n: Node = Parser().parse("2 + (3 * 4) + 5")
    print(Evaluator().visit(n))

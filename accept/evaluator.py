#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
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


if __name__ == "__main__":
    n: Node = Parser().parse("2 + (3 * 4) + 5")
    print(Evaluator().visit(n))

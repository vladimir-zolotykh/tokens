#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
import operator


class Node:
    pass


class Num(Node):
    def __init__(self, val: float):
        super().__init__()
        self.val = val

    def __float__(self) -> float:
        return self.val


class BinaryOp(Node):
    def __init__(self, left: Node, right: Node):
        super().__init__()
        self.left = left
        self.right = right

    def __float__(self) -> float:
        return self.op(float(self.left), float(self.right))


class Plus(BinaryOp):
    _op = operator.add


class Minus(BinaryOp):
    _op = operator.sub


class Mul(BinaryOp):
    _op = operator.mul


class Div(BinaryOp):
    _op = operator.truediv

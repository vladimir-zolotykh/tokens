#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from typing import Iterator
from iter_tokens import (
    Symbol,
    Token,
    iter_tokens,
    NUM,
    PLUS,
    MINUS,
    MUL,
    DIV,
    RPAREN,
    LPAREN,
)
from node import Node, Num, Plus, Minus, Mul, Div


class Parser:
    def __init__(self):
        self.tokens: Iterator[Token] = None
        self.tok: Token = None
        self.toktok: Token = None

    def parse(self, sexpr: str) -> Node:
        self.tokens = iter_tokens(sexpr)
        return self.expr()

    def expr(self) -> Node:
        res = self.term()
        while tok := self._accept(PLUS, MINUS):
            cls = Plus if tok == PLUS else Minus
            res = cls(res, self.term())
        return res

    def term(self) -> Node:
        res = self.factor()
        while tok := self._accept(MUL, DIV):
            cls = Mul if tok == MUL else Div
            res = cls(res, self.factor())
        return res

    def factor(self) -> Node:
        if self._accept(LPAREN):
            res = self.expr()
            self._expect(RPAREN)
        elif self._accept(NUM):
            res = Num(float(self.tok.val))
        else:
            raise SyntaxError(f"{self.tok!r}: expected LPAREN or NUM")
        return res

    def _advance(self) -> Token:
        self.toktok = self.tok
        self.tok = next(self.tokens, None)
        return self.tok

    def _accept(self, *expected: Symbol) -> bool:
        if self.tok in expected:
            self._advance()
            return True
        else:
            return False

    def _expect(self, expected: Symbol) -> None:
        if self.tok != expected:
            raise SyntaxError(f"{self.tok!r}: expected {expected}")


if __name__ == "__main__":
    sexpr: str = "2 + (3 * 4) + 5"
    n: Node = Parser().parse(sexpr)
    print(n)

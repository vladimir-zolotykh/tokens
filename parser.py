#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from typing import Iterator
from textwrap import dedent
from iter_tokens import iter_tokens, Symbol, Token
from node import Node, Num, Plus, Minus, Mul, Div


class Parser:
    def __init__(self):
        self.tokens: Iterator[Token] | None = None
        self.tok: None | Token = None

    def parse(self, sexpr) -> Node:
        self.tokens = iter_tokens(sexpr)
        self._advance()
        return self.expr()

    def expr(self) -> Node:
        res = self.term()
        while (tok := self.tok) and tok.sym in (Symbol("PLUS"), Symbol("MINUS")):
            self._consume()
            right = self.term()
            res = Plus(res, right) if tok.sym == Symbol("PLUS") else Minus(res, right)
        return res

    def term(self) -> Node:
        res = self.factor()
        while (tok := self.tok) and tok.sym in (Symbol("MUL"), Symbol("DIV")):
            self._consume()
            right = self.factor()
            res = Mul(res, right) if tok.sym == Symbol("MUL") else Div(res, right)
        return res

    def factor(self) -> Node:
        if self.tok.sym == Symbol("LPAREN"):
            self._consume()
            res = self.expr()
            self._expect(Symbol("RPAREN"))
        else:
            res = Num(float(self.tok.val))
            self._consume()
        return res

    def _advance(self) -> Token:
        self.tok = next(self.tokens, None)
        return self.tok

    def _consume(self) -> None:
        self.tok = next(self.tokens, None)

    def _expect(self, expected: Symbol) -> None:
        if self.tok.sym != expected:
            raise SyntaxError(f"{self.tok!r}: invalid token, expected {expected}")
        self._consume()


if __name__ == "__main__":
    n: Node = Parser().parse("2 + (3 * 4) + 5")
    print(n)


def test_parse(capsys):
    n: Node = Parser().parse("2 + (3 * 4) + 5")
    print(n)
    assert capsys.readouterr().out == dedent(
        """\
Plus(Plus(Num(2.0), Mul(Num(3.0), Num(4.0))), Num(5.0))
"""
    )

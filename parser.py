#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from typing import Iterator
from textwrap import dedent
import re
import pytest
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
        while (tok := self.tok) and tok in ("PLUS", "MINUS"):
            self._consume()
            res = (Plus if tok == "PLUS" else Minus)(res, self.term())
        return res

    def term(self) -> Node:
        res = self.factor()
        while (tok := self.tok) and tok in ("MUL", "DIV"):
            self._consume()
            res = (Mul if tok == "MUL" else Div)(res, self.factor())
        return res

    def factor(self) -> Node:
        if self.tok == "LPAREN":
            self._consume()
            res = self.expr()
            self._expect("RPAREN")
        else:
            if self.tok == "NUM":
                res = Num(float(self.tok.val))
                self._consume()
            else:
                raise SyntaxError(f"{self.tok!r}: invalid token, expected NUM")
        return res

    def _advance(self) -> Token:
        self.tok = next(self.tokens, None)
        return self.tok

    def _consume(self) -> None:
        self.tok = next(self.tokens, None)

    def _expect(self, expected: Symbol | str) -> None:
        if self.tok != expected:
            raise SyntaxError(f"{self.tok!r}: invalid token, expected {expected}")
        self._consume()


if __name__ == "__main__":
    n: Node = Parser().parse("2 + (3 * 4) + 5")
    print(n)
    print(float(n))


def test_parse(capsys):
    n: Node = Parser().parse("2 + (3 * 4) + 5")
    print(n)
    assert capsys.readouterr().out == dedent(
        """\
Plus(Plus(Num(2.0), Mul(Num(3.0), Num(4.0))), Num(5.0))
"""
    )


def test_parse_expect_rparen():
    with pytest.raises(
        SyntaxError, match=re.escape("Token(RPAREN): invalid token, expected NUM")
    ):
        Parser().parse("(2 + )")


@pytest.mark.parametrize(
    "sexpr",
    [
        "2 + (3 * 4) + 5",
        "2 + 3",
        "2",
        "3 - 1",
        "2 + (3 * 4) - 5",
        "2 + (3 * 4) / 2",
    ],
)
def test_node_float(sexpr):
    expected = eval(sexpr)
    n: Node = Parser().parse(sexpr)
    assert float(n) == expected

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from typing import Iterator
import re


class Symbol:
    _symbols = {}

    def __new__(cls, name: str, pat: str = ""):
        if name not in cls._symbols:
            sym = super().__new__(cls)
            sym.name = name
            sym.pat = pat
            cls._symbols[name] = sym
        return cls._symbols[name]

    def __eq__(self, other) -> bool:
        if isinstance(other, type(self)):
            return self.__dict__ == other.__dict__
        else:
            return NotImplemented

    def __repr__(self) -> str:
        # return f"{type(self).__name__}({self.name}, {self.pat})"
        return f"{type(self).__name__}({self.name!r})"

    @classmethod
    def masterpat(cls) -> str:
        return "|".join(rf"(?P<{name}>{sym.pat})" for name, sym in cls._symbols.items())


NUM = Symbol("NUM", r"\d+")
WS = Symbol("WS", r"\s+")
LPAREN = Symbol("LPAREN", r"\(")
RPAREN = Symbol("RPAREN", r"\)")
PLUS = Symbol("PLUS", r"\+")
MINUS = Symbol("MINUS", r"-")
MUL = Symbol("MUL", r"\*")
DIV = Symbol("DIV", r"/")


class Token:
    def __init__(self, sym: Symbol, val: str | float = ""):
        self.sym = sym
        try:
            self.val = float(val)
        except ValueError:
            self.val = None

    def __eq__(self, other) -> bool:
        if isinstance(other, type(self)):
            return self.__dict__ == other.__dict__
        elif isinstance(other, Symbol):
            return self.sym == other
        elif isinstance(other, str):
            if self.val is None and self.sym.name == other:
                return True
            else:
                return NotImplemented
        else:
            return NotImplemented

    def __repr__(self) -> str:
        x = [repr(self.sym)]
        if self.val:
            x.append(repr(self.val))
        return f"{type(self).__name__}({', '.join(x)})"


def iter_tokens(sexpr: str) -> Iterator[Token]:
    for match in re.finditer(Symbol.masterpat(), sexpr):
        if (grp := match.lastgroup) != "WS":
            yield Token(Symbol(grp), match.group(grp))


if __name__ == "__main__":
    for tok in iter_tokens("2 + (3 * 4) + 5"):
        print(tok)

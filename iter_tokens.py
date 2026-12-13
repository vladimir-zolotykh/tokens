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
        if isinstance(other, Symbol):
            return self.__dict__ == other.__dict__
        elif isinstance(other, str):
            return self.name == other
        else:
            return NotImplemented

    def __repr__(self):
        return f"{type(self).__name__}({self.name})"


class Token:
    def __init__(self, sym: Symbol, val: str | float):
        self.sym = sym
        self.val = val

    def __eq__(self, other) -> bool:
        if isinstance(other, Token):
            return self.__dict__ == other.__dict__
        elif isinstance(other, Symbol):
            return self.sym == other
        elif isinstance(other, str):
            return self.sym.name == other
        else:
            return NotImplemented

    def __repr__(self):
        s = f"{type(self).__name__}({self.sym.name}"
        return s + f", {self.val})" if self.val != self.sym.pat[-1] else s + ")"


PATTERNS = {
    "NUM": r"\d+",
    "WS": r"\s+",
    "LPAREN": r"\(",
    "RPAREN": r"\)",
    "PLUS": r"\+",
    "MIMUS": r"-",
    "MUL": r"\*",
    "DIV": r"/",
}


def get_masterpat(patterns=PATTERNS):
    return "|".join(
        rf"(?P<{sym.name}>{sym.pat})"
        for name, pat in patterns.items()
        for sym in [Symbol(name, pat)]
    )


def iter_tokens(sexpr: str) -> Iterator[Token]:
    masterpat = get_masterpat()
    for match in re.finditer(masterpat, sexpr):
        if (name := match.lastgroup) != "WS":
            yield Token(Symbol(name), match.group(name))


if __name__ == "__main__":
    for tok in iter_tokens("2 + (3 * 4) + 5"):
        print(tok)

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

    def __repr__(self):
        return f"{type(self).__name__}({self.name})"


class Token:
    def __init__(self, sym: Symbol, val: str | float):
        self.sym = sym
        self.val = val

    def __repr__(self):
        if self.val != self.sym.pat:
            return f"{type(self).__name__}({self.sym}, {self.val})"
        else:
            return f"{type(self).__name__}({self.sym.name})"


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
    return "|".join(rf"(?P<{sym}>{pat})" for sym, pat in patterns.items())


def iter_tokens(sexpr: str) -> Iterator[Token]:
    masterpat = get_masterpat()
    for match in re.finditer(masterpat, sexpr):
        if (name := match.lastgroup) != "WS":
            yield Token(Symbol(name), match.group(name))


if __name__ == "__main__":
    for tok in iter_tokens("2 + (3 * 4) + 5"):
        print(tok)

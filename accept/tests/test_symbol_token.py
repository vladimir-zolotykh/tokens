from textwrap import dedent
from accept.iter_tokens import Symbol, Token, iter_tokens


def test_symbol():
    s1 = Symbol("LPAREN", r"\(")
    s2 = Symbol("LPAREN", r"\(")
    assert s1 is s2


def test_token():
    NUM = Symbol("NUM", r"\d+")
    WS = Symbol("WS", r"\s+")
    num1 = Token(NUM, 2.3)
    num2 = Token(NUM, 2.3)
    assert num1 == num2
    ws1 = Token(WS)
    ws2 = Token(WS)
    assert ws1 == ws2
    assert ws1 == "WS"


def test_iter_tokens(capsys):
    for tok in iter_tokens("2 + (3 * 4) + 5"):
        print(tok)
    assert capsys.readouterr().out == dedent(
        """\
Token(Symbol('NUM'), 2.0)
Token(Symbol('PLUS'))
Token(Symbol('LPAREN'))
Token(Symbol('NUM'), 3.0)
Token(Symbol('NUM'), 4.0)
Token(Symbol('RPAREN'))
Token(Symbol('PLUS'))
Token(Symbol('NUM'), 5.0)
"""
    )

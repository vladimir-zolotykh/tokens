from textwrap import dedent
from iter_tokens import Symbol, get_masterpat, iter_tokens


def test_symbol_singleton():
    Symbol._symbols.clear()
    LPAREN = Symbol("LPAREN", r"\(")
    LPAREN2 = Symbol("LPAREN", r"\(")
    assert LPAREN is LPAREN2
    RPAREN = Symbol("RPAREN", r"\)")
    assert RPAREN is not LPAREN


def test_masterpat():
    assert get_masterpat() == (
        "(?P<NUM>\\d+)|(?P<WS>\\s+)|(?P<LPAREN>\\()|(?P<RPAREN>\\))|"
        "(?P<PLUS>\\+)|(?P<MINUS>-)|(?P<MUL>\\*)|(?P<DIV>/)"
    )


def test_iter_tokens(capsys):
    for tok in iter_tokens("2 + (3 * 4) + 5"):
        print(tok)
    assert capsys.readouterr().out == dedent(
        """\
Token(NUM, 2)
Token(PLUS)
Token(LPAREN)
Token(NUM, 3)
Token(MUL)
Token(NUM, 4)
Token(RPAREN)
Token(PLUS)
Token(NUM, 5)
"""
    )

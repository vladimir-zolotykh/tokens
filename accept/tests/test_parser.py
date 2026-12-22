import pytest
from accept.parser import Parser


def test_parser_syntax_error():
    sexpr = "2 + (3 *"
    with pytest.raises(SyntaxError, match="Expected LPAREN or NUM"):
        Parser().parse(sexpr)


@pytest.mark.parametrize(
    "sexpr",
    [
        "2 + (3 * 4) + 5",
        "2 + (33 / 3) + 5",
        "2 + (33 / 3) - 5",
    ],
)
def test_parser_float(sexpr):
    expected = eval(sexpr)
    assert float(Parser().parse(sexpr)) == expected

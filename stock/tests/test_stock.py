import pytest
from stock.stock import SizedString, UnsignedInteger, UnsignedFloat


class Stock:
    # Specify constraints
    name = SizedString(size=8)
    shares = UnsignedInteger()
    price = UnsignedFloat()

    def __init__(self, name, shares, price):
        self.name = name
        self.shares = shares
        self.price = price


def test_shares():
    class S:
        def __init__(self, shares):
            self.shares = shares

        shares = UnsignedInteger()

    s = S(50)
    assert s.shares == 50
    with pytest.raises(TypeError, match="must be of type <class 'int'>"):
        s.shares = "cheap"
    s = S(50)
    with pytest.raises(ValueError, match="must be unsigned"):
        s.shares = -50


def test_price():
    class S:
        def __init__(self, price):
            self.price = price

        price = UnsignedFloat()

    s = S(91.1)
    assert s.price == 91.1
    with pytest.raises(TypeError, match="must be of type <class 'float'>"):
        s.price = "too expensive"
    with pytest.raises(ValueError, match="must be unsigned"):
        s.price = -133.00


def test_name():
    class S:
        def __init__(self, name):
            self.name = name

        name = SizedString()

    s = S("ACME")
    assert s.name == "ACME"
    with pytest.raises(TypeError, match="must be of type <class 'str'>"):
        s.name = 100
    with pytest.raises(ValueError, match="must not exceed 8 characters"):
        s.name = "ABRACADABRA"

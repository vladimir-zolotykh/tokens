#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from abc import ABC, abstractmethod
import pytest


class Field(ABC):
    def __set_name__(self, owner, name):
        self.name = f"_{name}"

    def __get__(self, instance, owner=None):
        if instance is None:
            return self
        return getattr(instance, self.name)

    def __set__(self, instance, val):
        self.validate(val)
        setattr(instance, self.name, val)

    @abstractmethod
    def validate(self, val):
        pass


class Typed(Field):
    def validate(self, val):
        if not isinstance(val, self.expected):
            raise TypeError(f"{val!r}: must be of type {self.expected}")
        super().validate(val)


class Integer(Typed):
    expected = int


class Float(Typed):
    expected = float


class String(Typed):
    expected = str


class Sized(Field):
    def __init__(self, size=8):
        self.size = size

    def validate(self, val):
        if len(val) > self.size:
            raise ValueError(f"{val!r} must not exceed {self.size} characters")
        super().validate(val)


class Unsigned(Field):
    def validate(self, val):
        if val < 0:
            raise ValueError(f"{val!r}: must be unsigned")
        super().validate(val)


class SizedString(String, Sized):
    pass


class UnsignedInteger(Integer, Unsigned):
    pass


class UnsignedFloat(Float, Unsigned):
    pass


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


if __name__ == "__main__":
    s = Stock("ACME", 50, 91.1)

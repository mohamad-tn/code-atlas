from py.pkg.pricing import Pricing


def test_price():
    assert Pricing().price() == 1

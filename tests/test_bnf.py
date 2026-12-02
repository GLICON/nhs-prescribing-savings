"""Tests for the BNF code rules - pure Python, no Spark needed (these run in milliseconds)."""

# pytest finds every function whose name starts with test_ and runs it.
# `assert` = "this must be true" - if it isn't, the test fails and shows why.
from nhs_rx.bnf import generic_equivalent, is_generic


def test_generic_code_is_recognised():
    assert is_generic("0212000B0AAABAB")  # "AA" in characters 10-11


def test_branded_code_is_not_generic():
    assert not is_generic("0212000B0BBABAB")  # "BB" = a brand


def test_branded_code_maps_to_its_generic():
    # chemical + "AA" + equivalent strength (chars 14-15) twice
    assert generic_equivalent("0212000B0BBABAB") == "0212000B0AAABAB"


def test_generic_maps_to_itself():
    # A generic is already the cheapest version, so it should map to itself
    assert generic_equivalent("0212000B0AAABAB") == "0212000B0AAABAB"


def test_appliances_have_no_generic():
    # Chapter 20+ (dressings, appliances) don't use the generic convention
    assert generic_equivalent("2001010A0BBAAAA") is None


def test_short_codes_are_ignored():
    # Too short to be a real product code - return None instead of crashing
    assert generic_equivalent("0212") is None

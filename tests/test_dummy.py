"""Dummy test file for CI pipeline verification."""

from smrtup.dummy import hello


def test_hello_returns_expected_string():
    """Test that the hello function returns the expected greeting."""
    expected = "Hello, SMRTup!"
    result = hello()
    assert result == expected, f"Expected '{expected}', but got '{result}'"

# tests/test_parser.py
import pytest
from parser.query_parser import parse_query

# Test cases as (input_query, expected_output)
TEST_CASES = [
    (
        "black jeans under ₹2000",
        {'category': 'jeans', 'color': 'black', 'price_max': 2000}
    ),
    (
        "Show me blue sneakers below Rs.1500",
        {'category': 'shoes', 'color': 'blue', 'price_max': 1500}
    ),
    (
        "T-shirts under 500",
        {'category': 'tshirt', 'color': None, 'price_max': 500}
    ),
    (
        "No price here",
        {'category': None, 'color': None, 'price_max': None}
    ),
    (
        "",
        {'error': 'Invalid input'}
    )
]

@pytest.mark.parametrize("input_query,expected", TEST_CASES)
def test_parse_query(input_query, expected):
    assert parse_query(input_query) == expected

def test_color_whole_word():
    # Test "blue" doesn't match "bluetooth"
    result = parse_query("bluetooth headset")
    assert result['color'] is None
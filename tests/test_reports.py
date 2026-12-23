from reports import get_month_range

# teste de get_month_range

def test_get_month_range_leap_year():
    # Arrange
    year = 2024
    month = 2
    expected_result = ("2024-02-01", "2024-02-29")
    # Act
    year_and_month = get_month_range(year, month)
    # Assert
    assert year_and_month == expected_result


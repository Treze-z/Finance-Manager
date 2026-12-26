from reports import get_month_range, get_year_range
import pytest

# teste de get_month_range

@pytest.mark.parametrize("year, month, expected_result", [
    (2024, 2, ("2024-02-01", "2024-02-29")),
    (2025, 2, ("2025-02-01", "2025-02-28")),
    (2026, 1, ("2026-01-01", "2026-01-31")),
    (2026, 4, ("2026-04-01", "2026-04-30")),
    (2026, 12, ("2026-12-01", "2026-12-31")),
    (2000, 2, ("2000-02-01", "2000-02-29")),
    (1900, 2, ("1900-02-01", "1900-02-28")),
    (1, 1, ("0001-01-01", "0001-01-31")),
    (9999, 12, ("9999-12-01", "9999-12-31"))
])
def test_get_month_range(year, month, expected_result):
    # Act
    year_and_month = get_month_range(year, month)
    # Assert
    assert year_and_month == expected_result


# teste de invervalo entre anos

@pytest.mark.parametrize("year, expected_result", [
    (2026, ("2026-01-01", "2026-12-31")),
    (2024, ("2024-01-01", "2024-12-31")),
    (1, ("0001-01-01", "0001-12-31")),
    (9999, ("9999-01-01", "9999-12-31"))
])
def test_get_year_range(year, expected_result):
    # Act
    year_range = get_year_range(year)
    # Assert
    assert year_range == expected_result

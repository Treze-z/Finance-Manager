from reports import get_month_range, get_year_range, get_financial_summary, get_category_totals, get_category_percentages, sort_categories_by_amount
import pytest
from decimal import Decimal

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

# teste da função get_financial_summary

@pytest.mark.parametrize("start_date, end_date, expected_result", [
    (None, None, {"total_income": 350000, "total_expenses": 27050, "balance": 322950}),
    ("2026-01-05", "2026-01-05", {"total_income": 350000, "total_expenses": 0, "balance": 350000}),
    ("2026-01-10", "2026-01-15", {"total_income": 0, "total_expenses": 27050, "balance": -27050}),
    ("2026-02-01", "2026-02-28", {"total_income": 0, "total_expenses": 0, "balance": 0})
])
def test_get_financial_summary(populated_database, start_date, end_date, expected_result):
    # Arrange
    sql_connection, sql_cursor = populated_database
    # Act
    financial_summary = get_financial_summary(sql_cursor, start_date, end_date)
    # Assert
    assert financial_summary == expected_result

# teste com saldo zerado

def test_get_financial_summary_zero_balance(database_connection):
    # Arrange
    sql_connection, sql_cursor = database_connection
    sql_cursor.execute("""INSERT INTO transactions
    (description, amount, category, type, date, payment_method)
    VALUES
    ('Salário', 200000, 'Salário', 'RECEITA', '2026-01-05', 'Pix'),
    ('Aluguel', 200000, 'Moradia', 'DESPESA', '2026-01-10', 'Pix')""")
    sql_connection.commit()
    expected_result = {"total_income": 200000, "total_expenses": 200000, "balance": 0}
    # Act
    zero_test = get_financial_summary(sql_cursor)
    # Assert
    assert expected_result == zero_test

# teste de período inválido

@pytest.mark.parametrize("start_date, end_date", [
    ("2026-01-31", "2026-01-01"),
    ("2026-01-01", None),
    (None, "2026-01-31")
])
def test_get_financial_summary_invalid_period(populated_database, start_date, end_date):
    # Arrange
    sql_connection, sql_cursor = populated_database
    # Act
    period_test = get_financial_summary(sql_cursor, start_date, end_date)
    # Assert
    assert period_test is None

# teste da função get_category_totals

@pytest.mark.parametrize("transaction_type, start_date, end_date, expected_result", [
    ("RECEITA", "2026-01-01", "2026-01-31", {"Salário": 350000}),
    ("DESPESA", "2026-01-01", "2026-01-31", {"Alimentação": 20000, "Moradia": 12000}),
    ("DESPESA", "2026-01-10", "2026-01-12", {"Alimentação": 20000}),
    ("DESPESA", "2026-01-10", "2026-01-10", {"Alimentação": 15050}),
    ("DESPESA", "2026-02-01", "2026-02-28", {})
])
def test_get_category_totals(transaction_type, start_date, end_date, expected_result, populated_database):
    # Arrange
    sql_connection, sql_cursor = populated_database
    sql_cursor.execute("""INSERT INTO transactions
    (description, amount, category, type, date, payment_method)
    VALUES
    ('Padaria', 4950, 'Alimentação', 'DESPESA', '2026-01-12', 'Pix')""")
    sql_connection.commit()
    # Act
    category_totals = get_category_totals(sql_cursor, transaction_type, start_date, end_date)
    # Assert
    assert category_totals == expected_result

# teste das categorias por percentual

@pytest.mark.parametrize("category_totals, expected_result", [
    ({"Moradia": 10000}, {"Moradia": Decimal(100)}),
    ({"Moradia": 5000, "Lazer": 5000}, {"Moradia": Decimal(50), "Lazer": Decimal(50)}),
    ({"Moradia": 7500, "Lazer": 2500}, {"Moradia": Decimal(75), "Lazer": Decimal(25)}),
    ({"Moradia": 8750, "Lazer": 1250}, {"Moradia": Decimal("87.5"), "Lazer": Decimal("12.5")}),
    ({}, {}),
    ({"Moradia": 0, "Lazer": 0}, {}),
])
def test_get_category_percentages(category_totals, expected_result):
    # Act
    category_percentages = get_category_percentages(category_totals)
    # Assert
    assert category_percentages == expected_result

# teste da função sort_categories_by_amount

@pytest.mark.parametrize("category_totals, expected_result", [
    ({"Moradia": 5000}, [("Moradia", 5000)]),
    ({"Lazer": 1000, "Moradia": 5000}, [("Moradia", 5000), ("Lazer", 1000)]),
    ({"Moradia": 5000, "Lazer": 1000}, [("Moradia", 5000), ("Lazer", 1000)]),
    ({"Lazer": 2000, "Moradia": 5000, "Saúde": 1000}, [("Moradia", 5000), ("Lazer", 2000), ("Saúde", 1000)]),
    ({"Lazer": 5000, "Moradia": 5000}, [("Lazer", 5000), ("Moradia", 5000)]),
    ({}, [])
])
def test_sort_categories_by_amount(category_totals, expected_result):
    # Act
    sorted_categories = sort_categories_by_amount(category_totals)
    # Assert
    assert sorted_categories == expected_result

# testes com entradas None

def test_get_category_percentages_none(capsys):
    # Act
    percentages_none = get_category_percentages(None)
    # Assert
    captured = capsys.readouterr()
    assert "Não foi possível apresentar essa informação." in captured.out
    assert percentages_none is None

def test_sort_categories_by_amount_none(capsys):
    # Act
    sorted_none = sort_categories_by_amount(None)
    # Assert
    captured = capsys.readouterr()
    assert "Não foi possível apresentar essa informação." in captured.out
    assert sorted_none is None

def test_get_category_totals_invalid_period(populated_database, capsys):
    # Arrange
    sql_connection, sql_cursor = populated_database
    transaction_type = "DESPESA"
    start_date = "2026-01-31"
    end_date = "2026-01-01"
    # Act
    invalid_totals = get_category_totals(sql_cursor, transaction_type, start_date, end_date)
    # Assert
    captured = capsys.readouterr()
    assert "Por favor, selecione uma data válida." in captured.out
    assert invalid_totals is None
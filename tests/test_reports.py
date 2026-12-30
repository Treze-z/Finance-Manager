from reports import get_month_range, get_year_range, get_financial_summary, get_category_totals, get_category_percentages, sort_categories_by_amount, calculate_percentage_change, compare_financial_periods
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

# teste das variações percentuais

@pytest.mark.parametrize("initial_value, difference, expected_result", [
    (10000, 5000, Decimal(50)),
    (10000, -5000, Decimal(-50)),
    (10000, 0, Decimal(0)),
    (10000, 10000, Decimal(100)),
    (10000, -10000, Decimal(-100)),
    (10000, 15000, Decimal(150)),
    (8000, 1000, Decimal("12.5")),
    (0, 5000, None),
    (0, 0, None),
    (-10000, 5000, None)
])
def test_calculate_percentage_change(initial_value, difference, expected_result):
    # Act
    percentage_change = calculate_percentage_change(initial_value, difference)
    # Assert
    assert percentage_change == expected_result

# teste de comparação entre períodos com e sem movimentações

def test_compare_financial_periods_with_transactions(database_connection):
    # Arrange
    sql_connection, sql_cursor = database_connection
    sql_cursor.execute("""INSERT INTO transactions
    (description, amount, category, type, date, payment_method)
    VALUES
    ('Salário janeiro', 200000, 'Salário', 'RECEITA', '2026-01-05', 'Pix'),
    ('Aluguel janeiro', 80000, 'Moradia', 'DESPESA', '2026-01-10', 'Pix'),
    ('Salário fevereiro', 250000, 'Salário', 'RECEITA', '2026-02-05', 'Pix'),
    ('Aluguel fevereiro', 70000, 'Moradia', 'DESPESA', '2026-02-10', 'Pix')""")
    sql_connection.commit()
    first_start_date = "2026-01-01"
    first_end_date = "2026-01-31"
    second_start_date = "2026-02-01"
    second_end_date = "2026-02-28"
    expected_result = {"first_summary": {
        "total_income": 200000,
        "total_expenses": 80000,
        "balance": 120000
        },
        "second_summary": {
        "total_income": 250000,
        "total_expenses": 70000,
        "balance": 180000
        },
        "differences": {
        "total_income": 50000,
        "total_expenses": -10000,
        "balance": 60000
        },
        "percentage_changes": {
        "total_income": Decimal(25),
        "total_expenses": Decimal("-12.5"),
        "balance": Decimal(50)
        }
    }
    # Act
    period_comparison = compare_financial_periods(sql_cursor, first_start_date, first_end_date, second_start_date, second_end_date)
    # Assert
    assert period_comparison == expected_result

@pytest.mark.parametrize("first_start_date, first_end_date, second_start_date, second_end_date, expected_differences, expected_percentages", [
    ("2025-12-01", "2025-12-31", "2026-01-01", "2026-01-31", 
     {"total_income": 350000, "total_expenses": 27050, "balance": 322950},
     {"total_income": None, "total_expenses": None, "balance": None}),
    ("2026-01-01", "2026-01-31", "2026-02-01", "2026-02-28",
     {"total_income": -350000, "total_expenses": -27050, "balance": -322950},
     {"total_income": Decimal(-100), "total_expenses": Decimal(-100), "balance": Decimal(-100)}),
    ("2026-02-01", "2026-02-28", "2026-03-01", "2026-03-31",
     {"total_income": 0, "total_expenses": 0, "balance": 0},
     {"total_income": None, "total_expenses": None, "balance": None})
])
def test_compare_financial_periods_without_transactions(populated_database, first_start_date, first_end_date, second_start_date, second_end_date, expected_differences, expected_percentages):
    # Arrange
    sql_connection, sql_cursor = populated_database
    # Act
    period_comparison = compare_financial_periods(sql_cursor, first_start_date, first_end_date, second_start_date, second_end_date)
    # Assert
    assert period_comparison["differences"] == expected_differences
    assert period_comparison["percentage_changes"] == expected_percentages

# teste de comparação de saldos negativos e zerados

@pytest.mark.parametrize("first_start_date, first_end_date, second_start_date, second_end_date, expected_difference, expected_percentage", [
    ("2026-01-01", "2026-01-31", "2026-02-01", "2026-02-28", 10000, None),
    ("2026-01-01", "2026-01-31", "2026-03-01", "2026-03-31", 20000, None),
    ("2026-02-01", "2026-02-28", "2026-03-01", "2026-03-31", 10000, None),
    ("2026-03-01", "2026-03-31", "2026-04-01", "2026-04-30", -20000, Decimal(-200)),
    ("2026-01-01", "2026-01-31", "2026-04-01", "2026-04-30", 0, None),
])
def test_compare_financial_periods_balance_changes(database_connection, first_start_date, first_end_date, second_start_date, second_end_date, expected_difference, expected_percentage):
    # Arrange
    sql_connection, sql_cursor = database_connection
    sql_cursor.execute("""INSERT INTO transactions
    (description, amount, category, type, date, payment_method)
    VALUES
    ('Salário janeiro', 10000, 'Salário', 'RECEITA', '2026-01-05', 'Pix'),
    ('Aluguel janeiro', 20000, 'Moradia', 'DESPESA', '2026-01-10', 'Pix'),
    ('Salário fevereiro', 20000, 'Salário', 'RECEITA', '2026-02-05', 'Pix'),
    ('Aluguel fevereiro', 20000, 'Moradia', 'DESPESA', '2026-02-10', 'Pix'),
    ('Salário março', 30000, 'Salário', 'RECEITA', '2026-03-05', 'Pix'),
    ('Aluguel março', 20000, 'Moradia', 'DESPESA', '2026-03-10', 'Pix'),
    ('Salário abril', 10000, 'Salário', 'RECEITA', '2026-04-05', 'Pix'),
    ('Aluguel abril', 20000, 'Moradia', 'DESPESA', '2026-04-10', 'Pix')""")
    sql_connection.commit()
    # Act
    period_comparison = compare_financial_periods(sql_cursor, first_start_date, first_end_date, second_start_date, second_end_date)
    # Assert
    assert period_comparison["differences"]["balance"] == expected_difference
    assert period_comparison["percentage_changes"]["balance"] == expected_percentage

# teste de comparação de períodos inválidos

@pytest.mark.parametrize("first_start_date, first_end_date, second_start_date, second_end_date", [
    ("2026-01-31", "2026-01-01", "2026-02-01", "2026-02-28"),
    ("2026-01-01", "2026-01-31", "2026-02-28", "2026-02-01"),
    (None, "2026-01-31", "2026-02-01", "2026-02-28"),
    ("2026-01-01", "2026-01-31", "2026-02-01", None),
])
def test_compare_financial_periods_invalid_dates(populated_database, first_start_date, first_end_date, second_start_date, second_end_date):
    # Arrange
    sql_connection, sql_cursor = populated_database
    # Act
    period_comparison = compare_financial_periods(sql_cursor, first_start_date, first_end_date, second_start_date, second_end_date)
    # Assert
    assert period_comparison is None

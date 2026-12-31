import pytest
from decimal import Decimal
from budgets import get_budget_status, get_budget_spending

# teste de atualização do status do orçamento

@pytest.mark.parametrize("used_percentage, expected_status", [
    (Decimal(0), "Dentro do orçamento"),
    (Decimal(50), "Dentro do orçamento"),
    (Decimal("79.99"), "Dentro do orçamento"),
    (Decimal("79.9999"), "Dentro do orçamento"),
    (Decimal(80), "Próximo do limite"),
    (Decimal("80.01"), "Próximo do limite"),
    (Decimal("99.99"), "Próximo do limite"),
    (Decimal("99.9999"), "Próximo do limite"),
    (Decimal(100), "Limite atingido"),
    (Decimal("100.0001"), "Limite ultrapassado"),
    (Decimal("100.01"), "Limite ultrapassado"),
    (Decimal(150), "Limite ultrapassado")
])
def test_get_budget_status(used_percentage, expected_status):
    # Act
    budget_status = get_budget_status(used_percentage)
    # Assert
    assert budget_status == expected_status

# teste do cálculo dos gastos por categoria

def test_get_budget_spending(populated_budgets):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    month = 1
    year = 2026
    expected_result = [
        {
            "category": "Alimentação",
            "budget_amount": 25000,
            "spent_amount": 15050,
            "available_amount": 9950,
            "used_percentage": Decimal("60.2"),
            "budget_status": "Dentro do orçamento"
        },
        {
            "category": "Moradia",
            "budget_amount": 20000,
            "spent_amount": 12000,
            "available_amount": 8000,
            "used_percentage": Decimal(60),
            "budget_status": "Dentro do orçamento"
        },
        {
            "category": "Lazer",
            "budget_amount": 10000,
            "spent_amount": 0,
            "available_amount": 10000,
            "used_percentage": Decimal(0),
            "budget_status": "Dentro do orçamento"
        }
    ]
    # Act
    budget_spending = get_budget_spending(sql_cursor, month, year)
    # Assert
    assert budget_spending == expected_result

# teste de orçamento sem movimentação e sem orçamento

def test_get_budget_spending_without_expenses(populated_budgets):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    month = 2
    year = 2026
    expected_result = [
        {
            "category": "Moradia",
            "budget_amount": 30000,
            "spent_amount": 0,
            "available_amount": 30000,
            "used_percentage": Decimal(0),
            "budget_status": "Dentro do orçamento"
        }
    ]
    # Act
    budget_spending = get_budget_spending(sql_cursor, month, year)
    # Assert
    assert budget_spending == expected_result

def test_get_budget_spending_without_budgets(populated_budgets):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    month = 3
    year = 2026
    # Act
    budget_spending = get_budget_spending(sql_cursor, month, year)
    # Assert
    assert budget_spending == []

# teste de consumo dos limites orçamentários

@pytest.mark.parametrize("spent_amount, expected_available, expected_percentage, expected_status", [
    (8000, 2000, Decimal(80), "Próximo do limite"),
    (10000, 0, Decimal(100), "Limite atingido"),
    (12500, -2500, Decimal(125), "Limite ultrapassado")
])
def test_get_budget_spending_limits(populated_budgets, spent_amount, expected_available, expected_percentage, expected_status):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    sql_cursor.execute("""INSERT INTO transactions
    (description, amount, category, type, date, payment_method)
    VALUES ('Cinema', ?, 'Lazer', 'DESPESA', '2026-01-20', 'Pix')""", (spent_amount,))
    sql_connection.commit()
    # Act
    budget_spending = get_budget_spending(sql_cursor, 1, 2026)
    leisure_budget = budget_spending[2]
    # Assert
    assert leisure_budget["category"] == "Lazer"
    assert leisure_budget["spent_amount"] == spent_amount
    assert leisure_budget["available_amount"] == expected_available
    assert leisure_budget["used_percentage"] == expected_percentage
    assert leisure_budget["budget_status"] == expected_status
    

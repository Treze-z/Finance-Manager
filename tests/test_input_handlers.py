from input_handlers import get_transaction_amount, get_transaction_date, get_report_month, get_report_year, get_menu_option, get_transaction_description, get_search_term, get_transaction_type, get_transaction_id, select_option, get_date_range, confirm_action
import pytest

# teste do input de get_transaction_amount

@pytest.mark.parametrize("enter_value, expected_result", [
    ("92233720368547758.07", 9223372036854775807),
    ("0.01", 1),
    ("150.50", 15050),
    ("1", 100),
    ("10.5", 1050)
])
def test_get_transaction_amount_valid_value(monkeypatch, enter_value, expected_result):
    # Arrange
    monkeypatch.setattr("builtins.input", lambda message: enter_value)
    # Act
    function_return = get_transaction_amount("Digite o valor da transação: ")
    # Assert
    assert function_return == expected_result

# teste de valor inválido

@pytest.mark.parametrize("invalid_value", [
    "abc",
    "0",
    "",
    "-10.50",
    "NaN",
    "Infinity",
    "92233720368547758.08"
])
def test_get_transaction_amount_invalid_then_valid(monkeypatch, invalid_value):
    # Arrange
    all_cases = iter([invalid_value, "150.50"])
    expected_result = 15050
    monkeypatch.setattr("builtins.input", lambda message: next(all_cases))
    # Act
    function_return = get_transaction_amount("Digite o valor da transação: ")
    # Assert
    assert function_return == expected_result

# teste de data válida

@pytest.mark.parametrize("enter_date, expected_result",[
    ("01/01/2026", "2026-01-01"),
    ("31/12/2026", "2026-12-31"),
    ("29/02/2024", "2024-02-29"),
    ("30/04/2026", "2026-04-30"),
    ("01/01/0001", "0001-01-01"),
    ("31/12/9999", "9999-12-31")
])
def test_get_transaction_date_valid_value(monkeypatch, enter_date, expected_result):
    # Arrange
    monkeypatch.setattr("builtins.input", lambda message: enter_date)
    # Act
    function_return = get_transaction_date("Digite uma data: ")
    # Assert
    assert function_return == expected_result

@pytest.mark.parametrize("invalid_date",[
    "abc",
    "",
    "29/02/2025",
    "31/04/2026",
    "01/13/2026",
    "00/01/2026",
    "01/01/0000",
    "2026-01-01"
])
def test_get_transaction_date_invalid_then_valid(monkeypatch, invalid_date):
    # Arrange
    all_cases = iter([invalid_date, "15/06/2026"])
    expected_result = "2026-06-15"
    monkeypatch.setattr("builtins.input", lambda message: next(all_cases))
    # Act
    function_return = get_transaction_date("Digite uma data: ")
    # Assert
    assert function_return == expected_result

# testes do menu

@pytest.mark.parametrize("enter_option, expected_result",[
    ("1", 1),
    ("2", 2),
    ("3", 3),
    ("4", 4),
    ("5", 5),
    ("6", 6),
    ("7", 7),
    ("8", 8)
])
def test_get_menu_option_valid_value(monkeypatch, enter_option, expected_result):
    # Arrange
    monkeypatch.setattr("builtins.input", lambda message: enter_option)
    # Act
    function_return = get_menu_option()
    # Assert
    assert function_return == expected_result

@pytest.mark.parametrize("invalid_option", [
    "0",
    "9",
    "-1",
    "1.5",
    "abc",
    "",
    " "
])
def test_get_menu_option_invalid_then_valid(monkeypatch, invalid_option):
    # Arrange
    all_cases = iter([invalid_option, "3"])
    expected_result = 3
    monkeypatch.setattr("builtins.input", lambda message: next(all_cases))
    # Act
    function_return = get_menu_option()
    # Assert
    assert function_return == expected_result

# teste do mês

@pytest.mark.parametrize("enter_month, expected_result", [
    ("1", 1),
    ("6", 6),
    ("12", 12),
    ("01", 1)
])
def test_get_report_month_valid_value(monkeypatch, enter_month, expected_result):
    # Arrange
    monkeypatch.setattr("builtins.input", lambda message: enter_month)
    # Act
    function_return = get_report_month()
    # Assert
    assert function_return == expected_result

@pytest.mark.parametrize("invalid_month", [
    "0",
    "13",
    "-1",
    "1.5",
    "abc",
    "",
    " "
])
def test_get_report_month_invalid_then_valid(monkeypatch, invalid_month):
    # Arrange
    all_cases = iter([invalid_month, "6"])
    expected_result = 6
    monkeypatch.setattr("builtins.input", lambda message: next(all_cases))
    # Act
    function_return = get_report_month()
    # Assert
    assert function_return == expected_result

# teste do ano

@pytest.mark.parametrize("enter_year, expected_result", [
    ("1", 1),
    ("0001", 1),
    ("2026", 2026),
    ("9999", 9999)
])
def test_get_report_year_valid_value(monkeypatch, enter_year, expected_result):
    # Arrange
    monkeypatch.setattr("builtins.input", lambda message: enter_year)
    # Act
    function_return = get_report_year()
    # Assert
    assert function_return == expected_result

@pytest.mark.parametrize("invalid_year", [
    "0",
    "10000",
    "-1",
    "2026.5",
    "abc",
    "",
    " "
])
def test_get_report_year_invalid_then_valid(monkeypatch, invalid_year):
    # Arrange
    all_cases = iter([invalid_year, "2026"])
    expected_result = 2026
    monkeypatch.setattr("builtins.input", lambda message: next(all_cases))
    # Act
    function_return = get_report_year()
    # Assert
    assert function_return == expected_result

# teste de descrição de transação

@pytest.mark.parametrize("enter_description, expected_result", [
    ("Supermercado", "Supermercado"),
    ("Pagamento de aluguel", "Pagamento de aluguel"),
    ("Café da manhã", "Café da manhã"),
    ("Compra 123", "Compra 123")
])
def test_get_transaction_description_valid_value(monkeypatch, enter_description, expected_result):
    # Arrange
    monkeypatch.setattr("builtins.input", lambda message: enter_description)
    # Act
    function_return = get_transaction_description()
    # Assert
    assert function_return == expected_result

@pytest.mark.parametrize("invalid_description", [
    "",
    " ",
    "\t"
])
def test_get_transaction_description_invalid_then_valid(monkeypatch, invalid_description):
    # Arrange
    all_cases = iter([invalid_description, "Supermercado"])
    expected_result = "Supermercado"
    monkeypatch.setattr("builtins.input", lambda message: next(all_cases))
    # Act
    function_return = get_transaction_description()
    # Assert
    assert function_return == expected_result

# teste de termo de pesquisa

@pytest.mark.parametrize("enter_term, expected_result", [
    ("Mercado", "Mercado"),
    ("Café", "Café"),
    ("123", "123"),
    ("50%", "50%"),
    ("produto_1", "produto_1")
])
def test_get_search_term_valid_value(monkeypatch, enter_term, expected_result):
    # Arrange
    monkeypatch.setattr("builtins.input", lambda message: enter_term)
    # Act
    function_return = get_search_term()
    # Assert
    assert function_return == expected_result

@pytest.mark.parametrize("invalid_term", [
    "",
    " ",
    "\t"
])
def test_get_search_term_invalid_then_valid(monkeypatch, invalid_term):
    # Arrange
    all_cases = iter([invalid_term, "Mercado"])
    expected_result = "Mercado"
    monkeypatch.setattr("builtins.input", lambda message: next(all_cases))
    # Act
    function_return = get_search_term()
    # Assert
    assert function_return == expected_result

# teste do tipo de transação

@pytest.mark.parametrize("enter_transaction_type, expected_result", [
    ("RECEITA", "RECEITA"),
    ("DESPESA", "DESPESA"),
    ("receita", "RECEITA"),
    ("despesa", "DESPESA"),
    ("ReCeItA", "RECEITA"),
    ("DeSpEsA", "DESPESA")
])
def test_get_transaction_type_valid_value(monkeypatch, enter_transaction_type, expected_result):
    # Arrange
    monkeypatch.setattr("builtins.input", lambda message: enter_transaction_type)
    # Act
    function_return = get_transaction_type()
    # Assert
    assert function_return == expected_result

@pytest.mark.parametrize("invalid_type", [
    "Investimento",
    "123",
    "Receitas",
    "Desp",
    "",
    " "
])
def test_get_transaction_type_invalid_then_valid(monkeypatch, invalid_type):
    # Arrange
    all_cases = iter([invalid_type, "receita"])
    expected_result = "RECEITA"
    monkeypatch.setattr("builtins.input", lambda message: next(all_cases))
    # Act
    function_return = get_transaction_type()
    # Assert
    assert function_return == expected_result

# teste da transação por ID

@pytest.mark.parametrize("enter_id, expected_result", [
    ("1", 1),
    ("50", 50),
    ("0001", 1),
    (" 10 ", 10),
    ("9223372036854775807", 9223372036854775807)
])
def test_get_transaction_id_valid_value(monkeypatch, enter_id, expected_result):
    # Arrange
    monkeypatch.setattr("builtins.input", lambda message: enter_id)
    # Act
    function_return = get_transaction_id("Por favor, selecione o ID da transação: ")
    # Assert
    assert function_return == expected_result

@pytest.mark.parametrize("invalid_id", [
    "0",
    "-1",
    "9223372036854775808",
    "1.5",
    "abc",
    "",
    " "
])
def test_get_transaction_id_invalid_then_valid(monkeypatch, invalid_id):
    # Arrange
    all_cases = iter([invalid_id, "10"])
    expected_result = 10
    monkeypatch.setattr("builtins.input", lambda message: next(all_cases))
    # Act
    function_return = get_transaction_id("Por favor, selecione o ID da transação: ")
    # Assert
    assert function_return == expected_result

# teste da seleção de opções

@pytest.mark.parametrize("enter_option, expected_result", [
    ("1", "Moradia"),
    ("2", "Alimentação"),
    ("3", "Transporte")
])
def test_select_option_valid_value(monkeypatch, enter_option, expected_result):
    # Arrange
    options = [
        "Moradia",
        "Alimentação",
        "Transporte"
    ]
    monkeypatch.setattr("builtins.input", lambda: enter_option)
    # Act
    function_return = select_option(options, "Selecione uma transação")
    # Assert
    assert function_return == expected_result

@pytest.mark.parametrize("invalid_option", [
    "0",
    "4",
    "-1",
    "1.5",
    "abc",
    "",
    " "
])
def test_select_option_invalid_then_valid(monkeypatch, invalid_option):
    # Arrange
    options = [
        "Moradia",
        "Alimentação",
        "Transporte"
    ]
    all_cases = iter([invalid_option, "2"])
    expected_result = "Alimentação"
    monkeypatch.setattr("builtins.input", lambda: next(all_cases))
    # Act
    function_return = select_option(options, "Selecione uma transação")
    # Assert
    assert function_return == expected_result

# teste de confirmaçao de ações

@pytest.mark.parametrize("enter_action, expected_result", [
    ("S", True),
    ("N", False),
    ("s", True),
    ("n", False),
    (" S ", True),
    (" n ", False)
])
def test_confirm_action_valid_value(monkeypatch, enter_action, expected_result):
    # Arrange
    monkeypatch.setattr("builtins.input", lambda message: enter_action)
    # Act
    function_return = confirm_action("Deseja confirmar esta ação?")
    # Assert
    assert function_return is expected_result

@pytest.mark.parametrize("invalid_action", [
    "Sim",
    "Não",
    "1",
    "",
    " "
])
def test_confirm_action_invalid_then_valid(monkeypatch, invalid_action):
    # Arrange
    all_cases = iter([invalid_action, "S"])
    expected_result = True
    monkeypatch.setattr("builtins.input", lambda message: next(all_cases))
    # Act
    function_return = confirm_action("Deseja confirmar esta ação?")
    # Assert
    assert function_return is expected_result

# teste de datas por período

@pytest.mark.parametrize("enter_start_date, enter_end_date, expected_result", [
    ("01/01/2026", "31/01/2026", ("2026-01-01", "2026-01-31")),
    ("15/06/2026", "15/06/2026", ("2026-06-15", "2026-06-15")),
    ("31/12/2025", "01/01/2026", ("2025-12-31", "2026-01-01"))
])
def test_get_date_range_valid_value(monkeypatch, enter_start_date, enter_end_date, expected_result):
    # Arrange
    all_cases = iter([enter_start_date, enter_end_date])
    monkeypatch.setattr("builtins.input", lambda message: next(all_cases))
    # Act
    function_return = get_date_range()
    # Assert
    assert function_return == expected_result


def test_get_date_range_invalid_then_valid(monkeypatch):
    # Arrange
    all_cases = iter(["31/01/2026",
        "01/01/2026",
        "01/01/2026",
        "31/01/2026"])
    expected_result = "2026-01-01","2026-01-31"
    monkeypatch.setattr("builtins.input", lambda message: next(all_cases))
    # Act
    function_return = get_date_range()
    # Assert
    assert function_return == expected_result

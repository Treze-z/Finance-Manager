import conftest
import pytest
from database import insert_transaction, get_saved_transactions, get_transaction_by_id, update_transaction_field, update_transaction_type, delete_transaction, get_financial_totals, filter_transactions, insert_budget, get_budgets_by_period, get_budget_by_id, update_budget, delete_budget
from budgets import get_budgets_by_period, get_budget_by_id
# teste de criação do database

@pytest.mark.parametrize("table_name", [
    "transactions",
    "budgets"
])
def test_initialize_database_creates_tables(database_connection, table_name):
    # Arrange
    sql_connection, sql_cursor = database_connection
    # Act
    sql_cursor.execute("""SELECT name
    FROM sqlite_master
    WHERE type = 'table' AND name = ?""", (table_name,))
    found_table = sql_cursor.fetchone()
    # Assert
    assert found_table == (table_name,)

# teste de inserção válida para o banco


@pytest.mark.parametrize("transaction_data", [
    ("Salário mensal", 350000, "Salário", "RECEITA", "2026-01-05", "Transferência bancária"),
    ("Supermercado", 15050, "Alimentação", "DESPESA", "2026-01-10", "Pix")
])
def test_insert_transaction_valid_data(database_connection, transaction_data):
    # Arrange
    sql_connection, sql_cursor = database_connection
    # Act
    insert_transaction(sql_connection, sql_cursor, *transaction_data)
    sql_cursor.execute("""SELECT description,
        amount,
        category,
        type,
        date,
        payment_method
        FROM transactions""")
    saved_transactions = sql_cursor.fetchall()
    # Assert
    assert saved_transactions == [transaction_data]
    assert sql_connection.in_transaction is False

# teste de inserção inválida

@pytest.mark.parametrize("transaction_data", [
    (None, 15050, "Alimentação", "DESPESA", "2026-01-10", "Pix"),
    ("Supermercado", 0, "Alimentação", "DESPESA", "2026-01-10", "Pix"),
    ("Supermercado", -15050, "Alimentação", "DESPESA", "2026-01-10", "Pix"),
    ("Supermercado", None, "Alimentação", "DESPESA", "2026-01-10", "Pix"),
    ("Supermercado", 15050, None, "DESPESA", "2026-01-10", "Pix"),
    ("Supermercado", 15050, "Alimentação", "INVESTIMENTO", "2026-01-10", "Pix"),
    ("Supermercado", 15050, "Alimentação", None, "2026-01-10", "Pix"),
    ("Supermercado", 15050, "Alimentação", "DESPESA", None, "Pix"),
    ("Supermercado", 15050, "Alimentação", "DESPESA", "2026-01-10", None)
])
def test_insert_transaction_invalid_data(database_connection, transaction_data):
    # Arrange
    sql_connection, sql_cursor = database_connection
    # Act
    insert_transaction(sql_connection, sql_cursor, *transaction_data)
    sql_cursor.execute("""SELECT description,
        amount,
        category,
        type,
        date,
        payment_method
        FROM transactions""")
    saved_transactions = sql_cursor.fetchall()
    # Assert
    assert saved_transactions == []
    assert sql_connection.in_transaction is False

# teste de confirmação

@pytest.mark.parametrize("user_answers", [
    ["N"],
    ["X", "N"],
    ["S", "N"]
])
def test_insert_transaction_operational_error(database_connection, monkeypatch, user_answers):
    # Arrange
    sql_connection, sql_cursor = database_connection
    transaction_data = [
        "Supermercado", 
        15050, 
        "Alimentação", 
        "DESPESA", 
        "2026-01-10", 
        "Pix"
    ]
    sql_cursor.execute("""PRAGMA query_only = ON;""")
    all_answers = iter(user_answers)
    monkeypatch.setattr("builtins.input", lambda message : next(all_answers))
    # Act
    insert_transaction(sql_connection, sql_cursor, *transaction_data)
    sql_cursor.execute("""SELECT description,
        amount,
        category,
        type,
        date,
        payment_method
        FROM transactions""")
    saved_transactions = sql_cursor.fetchall()
    # Assert
    assert saved_transactions == []
    assert sql_connection.in_transaction is False
    assert next(all_answers, None) is None

# teste de transações vazias

def test_get_saved_transactions_empty_database(database_connection):
    # Arrange
    sql_connection, sql_cursor = database_connection
    # Act
    saved_transactions = get_saved_transactions(sql_cursor)
    # Assert
    assert saved_transactions == []

# teste de id não encontrado

def test_get_transaction_by_id_not_found(database_connection):
    # Arrange
    sql_connection, sql_cursor = database_connection
    transaction_id = 999
    # Act
    selected_transaction = get_transaction_by_id(sql_cursor, transaction_id)
    # Assert
    assert selected_transaction is None

# teste de multiplas transações 

def test_get_saved_transactions_multiple_records(populated_database):
    # Arrange
    sql_connection, sql_cursor = populated_database
    expected_result = [(10, 'Salário mensal', 350000, 'Salário', 'RECEITA', '2026-01-05', 'Transferência bancária'),
    (20, 'Supermercado', 15050, 'Alimentação', 'DESPESA', '2026-01-10', 'Pix'),
    (30, 'Conta de luz', 12000, 'Moradia', 'DESPESA', '2026-01-15', 'Pix')]
    # Act
    saved_transactions = get_saved_transactions(sql_cursor)
    # Assert
    assert saved_transactions == expected_result

# teste de busca de ID

def test_get_transaction_by_id_existing_record(populated_database):
    # Arrange
    sql_connection, sql_cursor = populated_database
    transaction_id = 20
    expected_result = (20, 'Supermercado', 15050, 'Alimentação', 'DESPESA', '2026-01-10', 'Pix')
    # Act
    selected_transaction = get_transaction_by_id(sql_cursor, transaction_id)
    # Assert
    assert selected_transaction == expected_result

# teste de recuperação de um registro

def test_get_saved_transactions_single_record(database_connection):
    # Arrange
    sql_connection, sql_cursor = database_connection
    sql_cursor.execute("""INSERT INTO transactions
    (id, description, amount, category, type, date, payment_method)
    VALUES
    (1, 'Supermercado', 15050, 'Alimentação', 'DESPESA', '2026-01-10', 'Pix')""")
    sql_connection.commit()
    expected_result = [(1, 'Supermercado', 15050, 'Alimentação', 'DESPESA', '2026-01-10', 'Pix')]
    # Act
    saved_transactions = get_saved_transactions(sql_cursor)
    # Assert
    assert saved_transactions == expected_result

# teste de recuperação geral

def test_get_saved_transactions_database_error(database_connection, capsys):
    # Arrange
    sql_connection, sql_cursor = database_connection
    sql_second_cursor = sql_connection.cursor()
    sql_second_cursor.close()
    # Act
    saved_transactions = get_saved_transactions(sql_second_cursor)
    # Assert
    captured = capsys.readouterr()
    assert saved_transactions is None
    assert "Não foi possível recuperar as transações." in captured.out
    

# teste de recuperação por ID

def test_get_transaction_by_id_database_error(database_connection, capsys):
    # Arrange
    sql_connection, sql_cursor = database_connection
    sql_second_cursor = sql_connection.cursor()
    sql_second_cursor.close()
    # Act
    selected_transaction = get_transaction_by_id(sql_second_cursor, 1)
    # Assert
    captured = capsys.readouterr()
    assert selected_transaction is None
    assert "Não foi possível consultar esta transação" in captured.out

# teste de update com campo válido

@pytest.mark.parametrize("field, new_value", [
    ("description", "Compras mensais"),
    ("amount", 25000),
    ("category", "Compras"),
    ("date", "2026-02-15"),
    ("payment_method", "Dinheiro")
])
def test_update_transaction_field_valid_data(field, new_value, populated_database):
    # Arrange
    sql_connection, sql_cursor = populated_database
    transaction_id = 20
    # Act
    success = update_transaction_field(sql_connection, sql_cursor, transaction_id, field, new_value)
    sql_cursor.execute(f"SELECT {field} FROM transactions WHERE id = ?", (transaction_id,))
    updated_field = sql_cursor.fetchone()
    # Assert
    assert success is True
    assert updated_field == (new_value,)
    assert sql_connection.in_transaction is False

# teste para verificar caso o update falhe, verifica o antes e depois

@pytest.mark.parametrize("transaction_id, field, new_value, expected_result", [
    (20, "id", 50, False),
    (999, "description", "Teste", False),
    (20, "amount", -100, None)
])
def test_update_transaction_field_invalid_data(transaction_id, field, new_value, expected_result, populated_database):
    # Arrange
    sql_connection, sql_cursor = populated_database
    sql_cursor.execute("""SELECT * FROM transactions ORDER BY id ASC""")
    transactions_before = sql_cursor.fetchall()
    # Act
    success = update_transaction_field(sql_connection, sql_cursor, transaction_id, field, new_value)
    sql_cursor.execute("""SELECT * FROM transactions ORDER BY id ASC""")
    transactions_after = sql_cursor.fetchall()
    # Assert
    assert success is expected_result
    assert transactions_before == transactions_after
    assert sql_connection.in_transaction is False

# teste do update do tipo de transação

@pytest.mark.parametrize("transaction_id, new_type, new_category", [
    (20, "RECEITA", "Salário"),
    (10, "DESPESA", "Alimentação")
])
def test_update_transaction_type_valid_data(transaction_id, new_type, new_category, populated_database):
    # Arrange
    sql_connection, sql_cursor = populated_database
    # Act
    success = update_transaction_type(sql_connection, sql_cursor, transaction_id, new_type, new_category)
    sql_cursor.execute("""SELECT type, category FROM transactions WHERE id = ?""", (transaction_id,))
    updated_transaction = sql_cursor.fetchone()
    # Assert
    assert success is True
    assert updated_transaction == (new_type, new_category)
    assert sql_connection.in_transaction is False

# teste do update com informação inválida

@pytest.mark.parametrize("transaction_id, new_type, new_category", [
    (999, "RECEITA", "Salário"),
    (20, "INVESTIMENTO", "Salário"),
    (20, None, "Salário"),
    (20, "RECEITA", None)
])
def test_update_transaction_type_invalid_data(transaction_id, new_type, new_category, populated_database):
    # Arrange
    sql_connection, sql_cursor = populated_database
    sql_cursor.execute("""SELECT * FROM transactions ORDER BY id ASC""")
    transactions_before = sql_cursor.fetchall()
    # Act
    success = update_transaction_type(sql_connection, sql_cursor, transaction_id, new_type, new_category)
    sql_cursor.execute("""SELECT * FROM transactions ORDER BY id ASC""")
    transactions_after = sql_cursor.fetchall()
    # Assert
    assert success is False
    assert transactions_before == transactions_after
    assert sql_connection.in_transaction is False

# teste de exclusão

def test_delete_transaction_existing_record(populated_database):
    # Arrange
    sql_connection, sql_cursor = populated_database
    transaction_id = 20
    # Act
    success = delete_transaction(sql_connection, sql_cursor, transaction_id)
    sql_cursor.execute("""SELECT id FROM transactions ORDER BY id ASC""")
    remaining_transactions = sql_cursor.fetchall()
    # Assert
    assert success is True
    assert remaining_transactions == [(10,), (30,)]
    assert sql_connection.in_transaction is False

# teste de transação não encontrada na exclusão

def test_delete_transaction_not_found(populated_database, capsys):
    # Arrange
    sql_connection, sql_cursor = populated_database
    transaction_id = 999
    sql_cursor.execute("""SELECT * FROM transactions ORDER BY id ASC""")
    transactions_before = sql_cursor.fetchall()
    # Act
    success = delete_transaction(sql_connection, sql_cursor, transaction_id)
    sql_cursor.execute("""SELECT * FROM transactions ORDER BY id ASC""")
    transactions_after = sql_cursor.fetchall()
    # Assert
    captured = capsys.readouterr()
    assert "Transação não encontrada." in captured.out
    assert success is False
    assert transactions_before == transactions_after
    assert sql_connection.in_transaction is False

# teste de erro no database na exclusão

def test_delete_transaction_database_error(populated_database, capsys):
    # Arrange
    transaction_id = 20
    sql_connection, sql_cursor = populated_database
    sql_cursor.execute("""SELECT * FROM transactions ORDER BY id ASC""")
    transactions_before = sql_cursor.fetchall()
    sql_cursor.execute("""PRAGMA query_only = ON;""")
    # Act
    success = delete_transaction(sql_connection, sql_cursor, transaction_id)
    sql_cursor.execute("""SELECT * FROM transactions ORDER BY id ASC""")
    transactions_after = sql_cursor.fetchall()
    # Assert
    captured = capsys.readouterr()
    assert "Não foi possível deletar a transação." in captured.out
    assert success is False
    assert transactions_before == transactions_after
    assert sql_connection.in_transaction is False

# teste de banco vazio

def test_get_financial_totals_empty_database(database_connection):
    # Arrange
    sql_connection, sql_cursor = database_connection
    # Act
    empty_database = get_financial_totals(sql_cursor)
    # Assert
    assert empty_database == (0, 0)

# teste de banco populado

def test_get_financial_totals_populated_database(populated_database):
    # Arrange
    sql_connection, sql_cursor = populated_database
    # Act
    populated_test = get_financial_totals(sql_cursor)
    # Assert
    assert populated_test == (350000, 27050)

# teste com somente receita e somente despesa

@pytest.mark.parametrize("transaction_type, amount, expected_result", [
    ("RECEITA", 250000, (250000, 0)),
    ("DESPESA", 75000, (0, 75000))
])
def test_get_financial_totals_single_transaction_type(database_connection, transaction_type, amount, expected_result):
    # Arrange
    sql_connection, sql_cursor = database_connection
    sql_cursor.execute("""INSERT INTO transactions
    (description, amount, category, type, date, payment_method)
    VALUES ('Transação de teste', ?, 'Outros', ?, '2026-01-10', 'Pix')""", (amount, transaction_type))
    sql_connection.commit()
    # Act
    financial_totals = get_financial_totals(sql_cursor)
    # Assert
    assert financial_totals == expected_result

# teste de valores altos

@pytest.mark.parametrize("transaction_type, expected_result", [
    ("RECEITA", (9223372036854775808, 0)),
    ("DESPESA", (0, 9223372036854775808))
])
def test_get_financial_totals_integer_overflow(transaction_type, expected_result, database_connection):
    # Arrange
    sql_connection, sql_cursor = database_connection
    sql_cursor.execute("""INSERT INTO transactions
    (description, amount, category, type, date, payment_method)
    VALUES
    ('Valor máximo', 9223372036854775807, 'Outros', ?, '2026-01-10', 'Pix'),
    ('Centavo adicional', 1, 'Outros', ?, '2026-01-11', 'Pix')""", (transaction_type, transaction_type))
    sql_connection.commit()
    # Act
    financial_return = get_financial_totals(sql_cursor)
    # Assert
    assert financial_return == expected_result

# teste de filtro por período e datas limite

@pytest.mark.parametrize("start_date, end_date, expected_result", [
    ("2026-01-01", "2026-01-31", (350000, 27050)),
    ("2026-01-05", "2026-01-15", (350000, 27050)),
    ("2026-01-05", "2026-01-05", (350000, 0)),
    ("2026-01-10", "2026-01-10", (0, 15050)),
    ("2026-01-10", "2026-01-15", (0, 27050)),
    ("2026-01-06", "2026-01-14", (0, 15050)),
    ("2026-02-01", "2026-02-28", (0,0))
])
def test_get_financial_totals_by_period(populated_database, start_date, end_date, expected_result):
    # Arrange
    sql_connection, sql_cursor = populated_database
    # Act
    totals_by_period = get_financial_totals(sql_cursor, start_date, end_date)
    # Assert
    assert totals_by_period == expected_result

# teste de períodos inválidos

@pytest.mark.parametrize("start_date, end_date, expected_message", [
    ("2026-01-01", None, "Não foi possível selecionar nenhum período."),
    (None, "2026-01-31", "Não foi possível selecionar nenhum período."),
    ("2026-01-31", "2026-01-01", "Por favor, selecione um período de datas válido.")
])
def test_get_financial_totals_invalid_period(populated_database, capsys, start_date, end_date, expected_message):
    # Arrange
    sql_connection, sql_cursor = populated_database
    # Act
    function_return = get_financial_totals(sql_cursor, start_date, end_date)
    captured = capsys.readouterr()
    # Assert
    assert expected_message in captured.out
    assert function_return is None

# teste de pesquisa por descrição

@pytest.mark.parametrize("search_term, expected_ids", [
    ("Supermercado", [20]),
    ("mercado", [20]),
    ("MERCADO", [20]),
    ("Salário", [10]),
    ("mensal", [10]),
    ("luz", [30]),
    ("o", [10, 20, 30]),
    ("Farmácia", [])
])
def test_filter_transactions_by_description(populated_database, search_term, expected_ids):
    # Arrange
    sql_connection, sql_cursor = populated_database
    # Act
    filtered_transactions = filter_transactions(sql_cursor, search_term)
    transaction_ids = [transaction[0] for transaction in filtered_transactions]
    # Assert
    assert transaction_ids == expected_ids

# teste de pesquisa com caracteres especiais

@pytest.mark.parametrize("search_term, expected_ids", [
    ("%", [40, 90]),
    ("_", [60, 90]),
    ("!", [80, 90]),
    ("10%", [40]),
    ("Produto_A", [60]),
    ("!%_", [90]),
    ("!!", [])
])
def test_filter_transactions_special_characters(populated_database, search_term, expected_ids):
    # Arrange
    sql_connection, sql_cursor = populated_database
    sql_cursor.execute("""INSERT INTO transactions
    (id, description, amount, category, type, date, payment_method)
    VALUES
    (40, 'Desconto 10%', 1500, 'Compras', 'DESPESA', '2026-01-16', 'Pix'),
    (50, 'Desconto 100', 2000, 'Compras', 'DESPESA', '2026-01-17', 'Pix'),
    (60, 'Produto_A', 3000, 'Compras', 'DESPESA', '2026-01-18', 'Pix'),
    (70, 'ProdutoXA', 4000, 'Compras', 'DESPESA', '2026-01-19', 'Pix'),
    (80, 'Oferta!', 5000, 'Compras', 'DESPESA', '2026-01-20', 'Pix'),
    (90, 'Cupom!%_VIP', 6000, 'Compras', 'DESPESA', '2026-01-21', 'Pix')""")
    sql_connection.commit()
    # Act
    special_search = filter_transactions(sql_cursor, search_term)
    transaction_ids = [transaction[0] for transaction in special_search]
    # Assert
    assert transaction_ids == expected_ids

# teste de filtro por tipo, categoria e método de pagamento

@pytest.mark.parametrize("filters, expected_ids", [
    ({"transaction_type": "RECEITA"}, [10]),
    ({"transaction_type": "DESPESA"}, [20, 30]),
    ({"category": "Salário"}, [10]),
    ({"category": "Alimentação"}, [20]),
    ({"category": "Moradia"}, [30]),
    ({"category": "Educação"}, []),
    ({"payment_method": "Pix"}, [20, 30]),
    ({"payment_method": "Transferência bancária"}, [10]),
    ({"payment_method": "Dinheiro"}, [])
])
def test_filter_transactions_by_field(populated_database, filters, expected_ids):
    # Arrange
    sql_connection, sql_cursor = populated_database
    # Act
    filtered_transactions = filter_transactions(sql_cursor, **filters)
    transaction_ids = [transaction[0] for transaction in filtered_transactions]
    # Assert
    assert transaction_ids == expected_ids

@pytest.mark.parametrize("filters, expected_ids", [
    ({"start_date": "2026-01-01", "end_date": "2026-01-31"}, [10, 20, 30]),
    ({"start_date": "2026-01-05", "end_date": "2026-01-15"}, [10, 20, 30]),
    ({"start_date": "2026-01-05", "end_date": "2026-01-05"}, [10]),
    ({"start_date": "2026-01-10", "end_date": "2026-01-10"}, [20]),
    ({"start_date": "2026-01-10", "end_date": "2026-01-15"}, [20, 30]),
    ({"start_date": "2026-01-06", "end_date": "2026-01-14"}, [20]),
    ({"start_date": "2026-02-01", "end_date": "2026-02-28"}, [])
])
def test_filter_transactions_by_period(populated_database, filters, expected_ids):
    # Arrange
    sql_connection, sql_cursor = populated_database
    # Act
    filtered_period = filter_transactions(sql_cursor, **filters)
    transaction_ids = [transaction[0] for transaction in filtered_period]
    # Assert
    assert transaction_ids == expected_ids

@pytest.mark.parametrize("filters, expected_ids", [
    ({"min_amount": 1, "max_amount": 350000}, [10, 20, 30]),
    ({"min_amount": 12000, "max_amount": 15050}, [20, 30]),
    ({"min_amount": 12000, "max_amount": 12000}, [30]),
    ({"min_amount": 15050, "max_amount": 15050}, [20]),
    ({"min_amount": 350000, "max_amount": 350000}, [10]),
    ({"min_amount": 12001, "max_amount": 15049}, []),
    ({"min_amount": 15051, "max_amount": 350000}, [10]),
    ({"min_amount": 1, "max_amount": 11999}, [])
])
def test_filter_transactions_by_amount(populated_database, filters, expected_ids):
    # Arrange
    sql_connection, sql_cursor = populated_database
    # Act
    filtered_amount = filter_transactions(sql_cursor, **filters)
    transaction_ids = [transaction[0] for transaction in filtered_amount]
    # Assert
    assert transaction_ids == expected_ids

# teste de múltiplos filtros

@pytest.mark.parametrize("filters, expected_ids", [
    ({"transaction_type": "DESPESA", "payment_method": "Pix"}, [20, 30]),
    ({"transaction_type": "RECEITA", "payment_method": "Pix"}, []),
    ({"transaction_type": "DESPESA", "category": "Alimentação"}, [20]),
    ({"transaction_type": "RECEITA", "category": "Salário", "payment_method": "Transferência bancária"}, [10]),
    ({"payment_method": "Pix", "min_amount": 15000, "max_amount": 350000}, [20]),
    ({"transaction_type": "DESPESA", "start_date": "2026-01-01", "end_date": "2026-01-12"}, [20]),
    ({"search_term": "luz", "category": "Moradia", "payment_method": "Pix"}, [30]),
    ({"search_term": "mercado", "transaction_type": "RECEITA"}, []),
    ({"transaction_type": "DESPESA", "payment_method": "Pix", "min_amount": 10000, "max_amount": 13000, "start_date": "2026-01-01", "end_date": "2026-01-31"}, [30]),
    ({}, [10, 20, 30])
])
def test_filter_transactions_combined_filters(populated_database, filters, expected_ids):
    # Arrange
    sql_connection, sql_cursor = populated_database
    # Act
    combined_filters = filter_transactions(sql_cursor, **filters)
    transaction_ids = [transaction[0] for transaction in combined_filters]
    # Assert
    assert transaction_ids == expected_ids

# teste de filtros inválidos

@pytest.mark.parametrize("filters, expected_message", [
    ({"start_date": "2026-01-01"}, "Por favor, selecione um período válido."),
    ({"end_date": "2026-01-31"}, "Por favor, selecione um período válido."),
    ({"start_date": "2026-01-31", "end_date": "2026-01-01"}, "Por favor, selecione um período válido."),
    ({"min_amount": 1000}, "Por favor, selecione um valor válido."),
    ({"max_amount": 5000}, "Por favor, selecione um valor válido."),
    ({"min_amount": 5000, "max_amount": 1000}, "Por favor, selecione um intervalo válido.")
])
def test_filter_transactions_invalid_filters(populated_database, capsys, filters, expected_message):
    # Arrange
    sql_connection, sql_cursor = populated_database
    # Act
    invalid_filter = filter_transactions(sql_cursor, **filters)
    captured = capsys.readouterr()
    # Assert
    assert invalid_filter is None
    assert expected_message in captured.out

# teste de erro no banco de dados

def test_filter_transactions_database_error(database_connection, capsys):
    # Arrange
    sql_connection, sql_cursor = database_connection
    new_cursor = sql_connection.cursor()
    new_cursor.close()
    # Act
    database_filter = filter_transactions(new_cursor)
    captured = capsys.readouterr()
    # Assert
    assert database_filter is None
    assert "Não foi possível aplicar esse filtro." in captured.out

# teste de cadastro de orçamentos válidos, inválidos e duplicados

@pytest.mark.parametrize("budget_data", [
    ("Moradia", 150000, 1, 2026),
    ("Alimentação", 50000, 6, 2026),
    ("Lazer", 1, 12, 2026),
    ("Transporte", 25000, 1, 1),
    ("Saúde", 30000, 12, 9999),
    ("Educação", 9223372036854775807, 5, 2026)
])
def test_insert_budget_valid_data(database_connection, budget_data):
    # Arrange
    sql_connection, sql_cursor = database_connection
    # Act
    success = insert_budget(sql_connection, sql_cursor, *budget_data)
    sql_cursor.execute("""SELECT category, amount, month, year
    FROM budgets""")
    saved_budgets = sql_cursor.fetchall()
    # Assert
    assert success is True
    assert saved_budgets == [budget_data]
    assert sql_connection.in_transaction is False

@pytest.mark.parametrize("budget_data", [
    (None, 150000, 1, 2026),
    ("Moradia", None, 1, 2026),
    ("Moradia", 0, 1, 2026),
    ("Moradia", -100, 1, 2026),
    ("Moradia", 150.50, 1, 2026),
    ("Moradia", 150000, None, 2026),
    ("Moradia", 150000, 0, 2026),
    ("Moradia", 150000, 13, 2026),
    ("Moradia", 150000, 1.5, 2026),
    ("Moradia", 150000, 1, None),
    ("Moradia", 150000, 1, 0),
    ("Moradia", 150000, 1, 10000),
    ("Moradia", 150000, 1, 2026.5)
])
def test_insert_budget_invalid_data(database_connection, budget_data, capsys):
    # Arrange
    sql_connection, sql_cursor = database_connection
    # Act
    success = insert_budget(sql_connection, sql_cursor, *budget_data)
    sql_cursor.execute("""SELECT category, amount, month, year
    FROM budgets""")
    saved_budgets = sql_cursor.fetchall()
    captured = capsys.readouterr()
    # Assert
    assert success is False
    assert saved_budgets == []
    assert sql_connection.in_transaction is False
    assert "Por favor, insira um valor válido." in captured.out

def test_insert_budget_duplicate(database_connection, capsys):
    # Arrange
    sql_connection, sql_cursor = database_connection
    sql_cursor.execute("""INSERT INTO budgets (category, amount, month, year)
    VALUES ('Moradia', 150000, 1, 2026)""")
    sql_connection.commit()
    # Act
    success = insert_budget(sql_connection, sql_cursor, "Moradia", 200000, 1, 2026)
    sql_cursor.execute("""SELECT category, amount, month, year
    FROM budgets""")
    saved_budgets = sql_cursor.fetchall()
    captured = capsys.readouterr()
    # Assert
    assert success is False
    assert saved_budgets == [("Moradia", 150000, 1, 2026)]
    assert sql_connection.in_transaction is False
    assert "Já existe um orçamento para essa categoria no mês e ano selecionados." in captured.out

# teste de recuperação de orçamentos

@pytest.mark.parametrize("month, year, expected_ids", [
    (1, 2026, [10, 20, 30]),
    (2, 2026, [40]),
    (1, 2025, [50]),
    (3, 2026, []),
])
def test_get_budgets_by_period(populated_budgets, month, year, expected_ids):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    # Act
    saved_budgets = get_budgets_by_period(sql_cursor, month, year)
    budget_ids = [budget[0] for budget in saved_budgets]
    # Assert
    assert budget_ids == expected_ids

# teste de recuperação por id válidas e inválidas

@pytest.mark.parametrize("budget_id, month, year, expected_result", [
    (10, 1, 2026, (10, "Alimentação", 25000, 1, 2026)),
    (20, 1, 2026, (20, "Moradia", 20000, 1, 2026)),
    (40, 2, 2026, (40, "Moradia", 30000, 2, 2026)),
    (999, 1, 2026, None),
    (10, 2, 2026, None),
    (10, 1, 2025, None),
])
def test_get_budget_by_id(budget_id, month, year, expected_result, populated_budgets):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    # Act
    selected_budget = get_budget_by_id(sql_cursor, budget_id, month, year)
    # Assert
    assert selected_budget == expected_result

# teste de atualização de orçamento

@pytest.mark.parametrize("budget_id, amount, month, year", [
    (10, 35000, 1, 2026),
    (20, 1, 1, 2026),
    (40, 50000, 2, 2026),
    (50, 9223372036854775807, 1, 2025),
])
def test_update_budget_valid_data(populated_budgets, budget_id, amount, month, year):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    # Act
    success = update_budget(sql_connection, sql_cursor, budget_id, amount, month, year)
    sql_cursor.execute("""SELECT amount FROM budgets WHERE id = ?""", (budget_id,))
    updated_amount = sql_cursor.fetchone()
    # Assert
    assert success is True
    assert updated_amount == (amount,)
    assert sql_connection.in_transaction is False

@pytest.mark.parametrize("budget_id, amount, month, year", [
    (999, 35000, 1, 2026),
    (10, 35000, 2, 2026),
    (10, 35000, 1, 2025),
    (10, 0, 1, 2026),
    (10, -100, 1, 2026),
    (10, 100.50, 1, 2026),
    (10, None, 1, 2026)
])
def test_update_budget_invalid_data(populated_budgets, budget_id, amount, month, year):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    sql_cursor.execute("""SELECT * FROM budgets ORDER BY id ASC""")
    budgets_before = sql_cursor.fetchall()
    # Act
    success = update_budget(sql_connection, sql_cursor, budget_id, amount, month, year)
    sql_cursor.execute("""SELECT * FROM budgets ORDER BY id ASC""")
    budgets_after = sql_cursor.fetchall()
    # Assert
    assert success is False
    assert budgets_before == budgets_after
    assert sql_connection.in_transaction is False

# teste de exclusão do orçamento

@pytest.mark.parametrize("budget_id, month, year, expected_ids", [
    (10, 1, 2026, [20, 30, 40, 50]),
    (40, 2, 2026, [10, 20, 30, 50]),
    (50, 1, 2025, [10, 20, 30, 40])
])
def test_delete_budget_valid_data(populated_budgets, budget_id, month, year, expected_ids):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    # Act
    success = delete_budget(sql_connection, sql_cursor, budget_id, month, year)
    sql_cursor.execute("""SELECT id FROM budgets ORDER BY id ASC""")
    remaining_budgets = sql_cursor.fetchall()
    budget_ids = [budget[0] for budget in remaining_budgets]
    # Assert
    assert success is True
    assert budget_ids == expected_ids
    assert sql_connection.in_transaction is False

@pytest.mark.parametrize("budget_id, month, year", [
    (999, 1, 2026),
    (10, 2, 2026),
    (10, 1, 2025)
])
def test_delete_budget_invalid_data(populated_budgets, capsys, budget_id, month, year):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    sql_cursor.execute("""SELECT * FROM budgets ORDER BY id ASC""")
    budgets_before = sql_cursor.fetchall()
    # Act
    success = delete_budget(sql_connection, sql_cursor, budget_id, month, year)
    sql_cursor.execute("""SELECT * FROM budgets ORDER BY id ASC""")
    budgets_after = sql_cursor.fetchall()
    captured = capsys.readouterr()
    # Assert
    assert success is False
    assert budgets_before == budgets_after
    assert sql_connection.in_transaction is False
    assert "Orçamento não encontrado." in captured.out

# testes de erros de leitura

def test_get_budgets_by_period_database_error(populated_budgets, capsys):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    month = 1
    year = 2026
    new_cursor = sql_connection.cursor()
    new_cursor.close()
    # Act
    period_error = get_budgets_by_period(new_cursor, month, year)
    captured = capsys.readouterr()
    # Assert
    assert period_error is None
    assert "Não foi possível recuperar seus orçamentos" in captured.out

def test_budget_by_id_database_error(populated_budgets, capsys):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    budget_id = 10
    month = 1
    year = 2026
    new_cursor = sql_connection.cursor()
    new_cursor.close()
    # Act
    id_error = get_budget_by_id(new_cursor, budget_id, month, year)
    captured = capsys.readouterr()
    # Assert
    assert id_error is None
    assert "Não foi possível localizar o orçamento." in captured.out

# testes de erros de escrita

def test_insert_budget_database_error(populated_budgets, capsys):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    sql_cursor.execute("""SELECT * FROM budgets ORDER BY id ASC""")
    budgets_before = sql_cursor.fetchall()
    sql_cursor.execute("""PRAGMA query_only = ON;""")
    # Act
    success = insert_budget(sql_connection, sql_cursor, "Educação", 50000, 1, 2026)
    sql_cursor.execute("""SELECT * FROM budgets ORDER BY id ASC""")
    budgets_after = sql_cursor.fetchall()
    # Assert
    captured = capsys.readouterr()
    assert "Falha ao cadastrar o orçamento." in captured.out
    assert success is False
    assert budgets_before == budgets_after
    assert sql_connection.in_transaction is False

def test_update_budget_database_error(populated_budgets, capsys):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    sql_cursor.execute("""SELECT * FROM budgets ORDER BY id ASC""")
    budgets_before = sql_cursor.fetchall()
    sql_cursor.execute("""PRAGMA query_only = ON;""")
    # Act
    success = update_budget(sql_connection, sql_cursor, 10, 35000, 1, 2026)
    sql_cursor.execute("""SELECT * FROM budgets ORDER BY id ASC""")
    budgets_after = sql_cursor.fetchall()
    # Assert
    captured = capsys.readouterr()
    assert "Não foi possível realizar a mudança." in captured.out
    assert success is False
    assert budgets_before == budgets_after
    assert sql_connection.in_transaction is False

def test_delete_budget_database_error(populated_budgets, capsys):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    sql_cursor.execute("""SELECT * FROM budgets ORDER BY id ASC""")
    budgets_before = sql_cursor.fetchall()
    sql_cursor.execute("""PRAGMA query_only = ON;""")
    # Act
    success = delete_budget(sql_connection, sql_cursor, 10, 1, 2026)
    sql_cursor.execute("""SELECT * FROM budgets ORDER BY id ASC""")
    budgets_after = sql_cursor.fetchall()
    # Assert
    captured = capsys.readouterr()
    assert "Não foi possível deletar o orçamento" in captured.out
    assert success is False
    assert budgets_before == budgets_after
    assert sql_connection.in_transaction is False
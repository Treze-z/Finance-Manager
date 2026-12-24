import conftest
import pytest
from database import insert_transaction, get_saved_transactions, get_transaction_by_id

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
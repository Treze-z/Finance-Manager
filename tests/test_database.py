import conftest
import pytest
from database import insert_transaction, get_saved_transactions, get_transaction_by_id, update_transaction_field, update_transaction_type, delete_transaction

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
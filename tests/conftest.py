import pytest
import database
import data_export
import backup

# fixture conexão com o database temporário

@pytest.fixture
def database_connection(monkeypatch, tmp_path):
    # Setup
    monkeypatch.setattr(database, "DATABASE_DIR", tmp_path)
    monkeypatch.setattr(database, "DATABASE_PATH", ":memory:")
    sql_connection, sql_cursor = database.initialize_database()
    # Yield
    yield sql_connection, sql_cursor
    # Teardown
    sql_cursor.close()
    sql_connection.close()

# segunda fixture para ter sempre o mesmo banco temporário

@pytest.fixture
def populated_database(database_connection):
    # Setup
    sql_connection, sql_cursor = database_connection
    sql_cursor.execute("""INSERT INTO transactions
        (id, description, amount, category, type, date, payment_method)
        VALUES
        (20, 'Supermercado', 15050, 'Alimentação', 'DESPESA', '2026-01-10', 'Pix'),
        (10, 'Salário mensal', 350000, 'Salário', 'RECEITA', '2026-01-05', 'Transferência bancária'),
        (30, 'Conta de luz', 12000, 'Moradia', 'DESPESA', '2026-01-15', 'Pix')""")
    sql_connection.commit()
    return sql_connection, sql_cursor

# terceira fixture para ter tanto transações quanto orçamentos

@pytest.fixture
def populated_budgets(populated_database):
    # Setup
    sql_connection, sql_cursor = populated_database
    sql_cursor.execute("""INSERT INTO budgets
    (id, category, amount, month, year)
    VALUES
    (20, 'Moradia', 20000, 1, 2026),
    (10, 'Alimentação', 25000, 1, 2026),
    (30, 'Lazer', 10000, 1, 2026),
    (40, 'Moradia', 30000, 2, 2026),
    (50, 'Alimentação', 40000, 1, 2025)""")
    sql_connection.commit()
    return sql_connection, sql_cursor

# quarta fixture para exportação de dados

@pytest.fixture
def temporary_exports_directory(monkeypatch, tmp_path):
    # Setup
    exports_directory = tmp_path / "Exports"
    monkeypatch.setattr(data_export, "EXPORTS_DIR", exports_directory)
    return exports_directory

# quinta fixture para backup de dados

@pytest.fixture
def temporary_backups_directory(monkeypatch, tmp_path):
    # Setup
    backups_directory = tmp_path / "Backups"
    monkeypatch.setattr(backup, "BACKUPS_DIR", backups_directory)
    return backups_directory
from backup import create_database_backup
import sqlite3
from unittest.mock import Mock
from datetime import datetime
import backup
from pathlib import Path

# teste de backup do banco de dados

def test_create_database_backup_creates_file(populated_budgets, temporary_backups_directory):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    # Act
    backup_path = create_database_backup(sql_connection)
    # Assert
    assert backup_path is not None
    assert temporary_backups_directory.exists()
    assert backup_path.exists()
    assert backup_path.is_file()
    assert backup_path.parent == temporary_backups_directory
    assert backup_path.suffix == ".db"
    assert backup_path.stat().st_size > 0

# teste de preservação dos dados no backup

def test_create_database_backup_preserves_data(populated_budgets, temporary_backups_directory):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    sql_cursor.execute("SELECT * FROM transactions ORDER BY id ASC")
    original_transactions = sql_cursor.fetchall()
    sql_cursor.execute("SELECT * FROM budgets ORDER BY id ASC")
    original_budgets = sql_cursor.fetchall()
    # Act
    backup_path = create_database_backup(sql_connection)
    backup_connection = sqlite3.connect(backup_path)
    try:
        backup_cursor = backup_connection.cursor()
        backup_cursor.execute("SELECT * FROM transactions ORDER BY id ASC")
        backup_transactions = backup_cursor.fetchall()
        backup_cursor.execute("SELECT * FROM budgets ORDER BY id ASC")
        backup_budgets = backup_cursor.fetchall()
    finally:
        backup_connection.close()
    # Assert
    assert original_transactions == backup_transactions
    assert original_budgets == backup_budgets

# teste de integridade do banco de dados

def test_create_database_backup_integrity(populated_budgets, temporary_backups_directory):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    # Act
    backup_path = create_database_backup(sql_connection)
    backup_connection = sqlite3.connect(backup_path)
    backup_cursor = backup_connection.cursor()
    try:
        backup_cursor.execute("PRAGMA integrity_check;")
        integrity_result = backup_cursor.fetchone()
    finally:
        backup_connection.close()
    # Assert
    assert integrity_result == ("ok",)

# tratamento de erros de backup

def test_create_database_backup_file_exists(populated_budgets, temporary_backups_directory, monkeypatch, capsys):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    mock_datetime = Mock()
    mock_datetime.now.return_value = datetime(2027, 1, 2, 10, 00, 00)
    monkeypatch.setattr(backup, "datetime", mock_datetime)
    first_backup_file = create_database_backup(sql_connection)
    original_backup = first_backup_file.read_bytes()
    # Act
    second_backup_file = create_database_backup(sql_connection)
    captured = capsys.readouterr()
    # Assert
    assert second_backup_file is None
    assert first_backup_file.exists()
    assert original_backup == first_backup_file.read_bytes()
    assert len(list(temporary_backups_directory.iterdir())) == 1
    assert "Já existe um arquivo ou diretório com este nome." in captured.out

# teste de erro de permissão na criação do backup

def test_create_database_backup_permission_error(populated_budgets, temporary_backups_directory, monkeypatch, capsys):
    # Arrange
    sql_connection, sql_cursor = populated_budgets
    def simulate_permission_error(*args, **kwargs):
        raise PermissionError("Erro de permissão no backup")
    monkeypatch.setattr(Path, "touch", simulate_permission_error)
    # Act
    backup_path = create_database_backup(sql_connection)
    captured = capsys.readouterr()
    # Assert
    assert backup_path is None
    assert temporary_backups_directory.exists()
    assert list(temporary_backups_directory.iterdir()) == []
    assert "Sem permissão para criar este arquivo." in captured.out

# teste de erro no SQLite durante o backup

def test_create_database_backup_database_error(temporary_backups_directory, capsys):
    # Arrange
    backup_connection = sqlite3.connect(":memory:")
    backup_connection.close()
    # Act
    backup_path = create_database_backup(backup_connection)
    captured = capsys.readouterr()
    # Assert
    assert backup_path is None
    assert temporary_backups_directory.exists()
    assert list(temporary_backups_directory.iterdir()) == []
    assert "Não foi possível realizar o backup" in captured.out

# teste de falha na remoção do backup incompleto

def test_create_database_backup_cleanup_error(temporary_backups_directory, monkeypatch, capsys):
    # Arrange
    backup_connection = sqlite3.connect(":memory:")
    backup_connection.close()
    def simulate_cleanup_error(*args, **kwargs):
        raise OSError
    monkeypatch.setattr(Path, "unlink", simulate_cleanup_error)
    # Act
    backup_path = create_database_backup(backup_connection)
    captured = capsys.readouterr()
    # Assert
    assert backup_path is None
    assert temporary_backups_directory.exists()
    assert len(list(temporary_backups_directory.iterdir())) == 1
    assert "Não foi possível realizar o backup" in captured.out
    assert "Não foi possível remover o arquivo de backup incompleto." in captured.out
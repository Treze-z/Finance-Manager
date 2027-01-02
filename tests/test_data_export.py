import pytest
from data_export import format_transaction_for_csv, write_transactions_to_csv, export_all_transactions, export_transactions_by_period
import data_export
from unittest.mock import Mock
from datetime import datetime
import csv
from constants import CSV_HEADERS

# teste de formatação para CSV

@pytest.mark.parametrize("amount, date_iso, expected_amount, expected_date", [
    (15050, "2026-01-10", "150,50", "10/01/2026"),
    (1, "2026-01-01", "0,01", "01/01/2026"),
    (100, "2026-12-31", "1,00", "31/12/2026"),
    (1050, "2024-02-29", "10,50", "29/02/2024"),
    (350000, "2026-06-15", "3500,00", "15/06/2026"),
    (9223372036854775807, "9999-12-31", "92233720368547758,07", "31/12/9999"),
])
def test_format_transaction_for_csv(amount, date_iso, expected_amount, expected_date):
    # Arrange
    transaction = (1, "Supermercado", amount, "Alimentação", "DESPESA", date_iso, "Pix")
    expected_result = [1, "Supermercado", expected_amount, "Alimentação", "DESPESA", expected_date, "Pix"]
    # Act
    formatted_transaction = format_transaction_for_csv(transaction)
    # Assert
    assert formatted_transaction == expected_result

# teste de criação do arquivo CSV

def test_write_transactions_to_csv_creates_file(temporary_exports_directory):
    # Arrange
    transactions = [
        (1, "Supermercado", 15050, "Alimentação", "DESPESA", "2026-01-10", "Pix"),
        (2, "Salário", 350000, "Salário", "RECEITA", "2026-01-05", "Transferência bancária")
    ]
    # Act
    file_path = write_transactions_to_csv(transactions)
    # Assert
    assert file_path is not None
    assert temporary_exports_directory.is_dir()
    assert file_path.exists()
    assert file_path.is_file()
    assert file_path.parent == temporary_exports_directory
    assert file_path.suffix == ".csv"
    assert file_path.stat().st_size > 0

# teste de leitura e validação do conteúdo CSV

def test_write_transactions_to_csv_content(temporary_exports_directory):
    # Arrange
    transactions = [
        (1, "Supermercado", 15050, "Alimentação", "DESPESA", "2026-01-10", "Pix"),
        (2, "Salário", 350000, "Salário", "RECEITA", "2026-01-05", "Transferência bancária")
    ]
    # Act
    file_path = write_transactions_to_csv(transactions)
    with open(file_path, "r", encoding="utf-8-sig", newline="") as csvfile:
        reader = csv.reader(csvfile, delimiter=";")
        saved_rows = list(reader)
    # Assert
    assert len(saved_rows) == 3
    assert saved_rows[0] == CSV_HEADERS
    assert saved_rows[1] == ["1", "Supermercado", "150,50", "Alimentação", "DESPESA", "10/01/2026", "Pix"]
    assert saved_rows[2] == ["2", "Salário", "3500,00", "Salário", "RECEITA", "05/01/2026", "Transferência bancária"]

# teste de exportação completa e por período

def test_export_all_transactions(populated_database, temporary_exports_directory):
    # Arrange
    sql_connection, sql_cursor = populated_database
    # Act
    file_path = export_all_transactions(sql_cursor)
    assert file_path is not None
    assert file_path.exists()
    with open(file_path, "r", encoding="utf-8-sig", newline="") as csvfile:
        reader = csv.reader(csvfile, delimiter=";")
        saved_rows = list(reader)
    selected_ids = [row[0] for row in saved_rows[1:]]
    # Assert
    assert len(saved_rows) == 4
    assert saved_rows[0] == CSV_HEADERS
    assert selected_ids == ["10", "20", "30"]

def test_export_all_transactions_empty_database(database_connection, temporary_exports_directory, capsys):
    # Arrange
    sql_connection, sql_cursor = database_connection
    # Act
    all_transactions = export_all_transactions(sql_cursor)
    captured = capsys.readouterr()
    # Assert
    assert all_transactions is None
    assert "Não existem transações disponíveis para exportação." in captured.out
    assert not temporary_exports_directory.exists()

# teste de exportação de transações por período

@pytest.mark.parametrize("start_date, end_date, expected_ids", [
    ("2026-01-01", "2026-01-31", ["10", "20", "30"]),
    ("2026-01-05", "2026-01-05", ["10"]),
    ("2026-01-10", "2026-01-15", ["20", "30"]),
    ("2026-01-06", "2026-01-14", ["20"]),
    ("2026-01-15", "2026-01-31", ["30"]),
])
def test_export_transactions_by_period(populated_database, temporary_exports_directory, start_date, end_date, expected_ids):
    # Arrange
    sql_connection, sql_cursor = populated_database
    # Act
    file_path = export_transactions_by_period(sql_cursor, start_date, end_date)
    assert file_path is not None
    assert file_path.exists()
    with open(file_path, "r", encoding="utf-8-sig", newline="") as csvfile:
        reader = csv.reader(csvfile, delimiter=";")
        saved_rows = list(reader)
    selected_ids = [row[0] for row in saved_rows[1:]]
    # Assert
    assert saved_rows[0] == CSV_HEADERS
    assert selected_ids == expected_ids
    assert len(saved_rows) == len(expected_ids) + 1

# teste de exportação de período sem movimentações

def test_export_transactions_by_period_no_records(populated_database, temporary_exports_directory, capsys):
    # Arrange
    sql_connection, sql_cursor = populated_database
    start_date = "2026-02-01"
    end_date = "2026-02-28"
    # Act
    file_path = export_transactions_by_period(sql_cursor, start_date, end_date)
    captured = capsys.readouterr()
    # Assert
    assert file_path is None
    assert not temporary_exports_directory.exists()
    assert "Não existem transações disponíveis para exportação dentro deste período." in captured.out

# teste para erros durante a exportação

def test_write_transactions_to_csv_invalid_date(temporary_exports_directory, capsys):
    # Arrange
    transactions = [
        (1, "Supermercado", 15050, "Alimentação", "DESPESA", "2026-01-10", "Pix"),
        (2, "Aluguel", 150000, "Moradia", "DESPESA", "2026-02-30", "Pix")
    ]
    # Act
    file_path = write_transactions_to_csv(transactions)
    captured = capsys.readouterr()
    # Assert
    assert file_path is None
    assert temporary_exports_directory.exists()
    assert list(temporary_exports_directory.iterdir()) == []
    assert "Não foi possível formatar os dados para exportação." in captured.out

# simulação de erros de permissão

def test_write_transactions_to_csv_permission_error(monkeypatch, temporary_exports_directory, capsys):
    # Arrange
    transactions = [
        (1, "Supermercado", 15050, "Alimentação", "DESPESA", "2026-01-10", "Pix")
    ]
    def simulate_permission_error(*args, **kwargs):
        raise PermissionError("Acesso negado")
    monkeypatch.setattr(data_export, "open", simulate_permission_error, raising=False)
    # Act
    file_path = write_transactions_to_csv(transactions)
    captured = capsys.readouterr()
    # Assert
    assert file_path is None
    assert temporary_exports_directory.exists()
    assert list(temporary_exports_directory.iterdir()) == []
    assert "Sem permissão para realizar a exportação." in captured.out

# simulação de arquivos já existentes

def test_write_transactions_to_csv_file_exists(temporary_exports_directory, monkeypatch, capsys):
    # Arrange
    transactions = [
        (1, "Supermercado", 15050, "Alimentação", "DESPESA", "2026-01-10", "Pix")
    ]
    mock_datetime = Mock()
    mock_datetime.now.return_value = datetime(2027, 1, 1, 10, 30, 00)
    monkeypatch.setattr(data_export, "datetime", mock_datetime)
    first_file_path = write_transactions_to_csv(transactions)
    original_content = first_file_path.read_bytes()
    # Act
    second_transactions = [
        (2, "Salário", 350000, "Salário", "RECEITA", "2026-01-05", "Transferência bancária")
    ]
    second_file_path = write_transactions_to_csv(second_transactions)
    captured = capsys.readouterr()
    # Assert
    assert second_file_path is None
    assert first_file_path.exists()
    assert original_content == first_file_path.read_bytes()
    assert len(list(temporary_exports_directory.iterdir())) == 1
    assert "Já existe um arquivo ou diretório com este nome." in captured.out

# simulação de erro de escrita de CSV

def test_write_transactions_to_csv_csv_error(monkeypatch, temporary_exports_directory, capsys):
    # Arrange
    transactions = [
        (1, "Supermercado", 15050, "Alimentação", "DESPESA", "2026-01-10", "Pix")
    ]
    def simulate_csv_error(*args, **kwargs):
        raise csv.Error("Erro de escrita CSV")
    monkeypatch.setattr(data_export.csv, "writer", simulate_csv_error)
    # Act
    file_path = write_transactions_to_csv(transactions)
    captured = capsys.readouterr()
    # Assert
    assert file_path is None
    assert temporary_exports_directory.exists()
    assert list(temporary_exports_directory.iterdir()) == []
    assert "Ocorreu um erro ao escrever os dados no arquivo CSV." in captured.out
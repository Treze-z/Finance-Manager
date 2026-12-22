import csv
from constants import EXPORTS_DIR, CSV_HEADERS
from database import get_saved_transactions, filter_transactions
from decimal import Decimal, InvalidOperation
from datetime import date, datetime

# formatação do modelo de dados para csv (excel e poweroffice)

def format_transaction_for_csv(transaction):
    amount_in_cents = transaction[2]
    converted_amount = Decimal(amount_in_cents) / 100
    formatted_amount = f"{converted_amount:.2f}".replace(".", ",")
    original_date = transaction[5]
    converted_date = date.fromisoformat(original_date)
    formatted_date = converted_date.strftime("%d/%m/%Y")
    return [
        transaction[0],
        transaction[1],
        formatted_amount,
        transaction[3],
        transaction[4],
        formatted_date,
        transaction[6]
    ]

# função de escrita dos dados

def write_transactions_to_csv(transactions):
    file_created = False
    try:
        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        file_name = f"transactions_{timestamp}.csv"
        file_path = EXPORTS_DIR / file_name
        with open(file_path, "x", newline="", encoding="utf-8-sig") as csv_file:
            file_created = True
            writer = csv.writer(csv_file, delimiter=";")
            writer.writerow(CSV_HEADERS)
            for transaction in transactions:
                formatted_transaction = format_transaction_for_csv(transaction)
                writer.writerow(formatted_transaction)
    except FileExistsError:
        print("Já existe um arquivo ou diretório com este nome.")
    except PermissionError:
        print("Sem permissão para realizar a exportação.")
    except OSError as os_error:
        print("Ocorreu um erro ao manipular o arquivo de exportação.")
        print("Erro:", os_error)
    except csv.Error as csv_error:
        print("Ocorreu um erro ao escrever os dados no arquivo CSV.")
        print("Erro:", csv_error)
    except (ValueError, InvalidOperation) as format_error:
        print("Não foi possível formatar os dados para exportação.")
        print("Erro:", format_error)
    else:
        return file_path
    if file_created:
        try:
            file_path.unlink(missing_ok=True)
        except OSError as cleanup_error:
            print("Não foi possível remover o arquivo CSV incompleto.")
            print(f"Caminho: {file_path} Erro: {cleanup_error}")
    return None

# conectando os dados do banco com a função de escrita acima

def export_all_transactions(sql_cursor):
    transactions = get_saved_transactions(sql_cursor)
    if transactions is None:
        return
    if not transactions:
        print("Não existem transações disponíveis para exportação.")
        return
    file_path = write_transactions_to_csv(transactions)
    return file_path

# exportação de dados por período

def export_transactions_by_period(sql_cursor, start_date, end_date):
    transactions = filter_transactions(sql_cursor, start_date=start_date, end_date=end_date)
    if transactions is None:
        return
    if not transactions:
        print("Não existem transações disponíveis para exportação dentro deste período.")
        return
    file_path = write_transactions_to_csv(transactions)
    return file_path
from database import get_saved_transactions
from decimal import Decimal
import datetime
from reports import get_financial_summary

# função do display do main menu

def display_main_menu():
    print("Bem-vindo ao seu registro de finanças!\n"
          "Escolha uma opção:\n" \
          "1. Cadastrar transação\n" \
          "2. Consultar transações\n" \
          "3. Editar transação\n" \
          "4. Excluir transação\n" \
          "5. Relatórios financeiros\n" \
          "6. Sair\n")

# função do display das informações cadastradas

def display_saved_transactions(sql_cursor):
    saved_transactions = get_saved_transactions(sql_cursor)
    if saved_transactions is None:
        return
    for current_transaction in saved_transactions: # percorre os registros recuperados do sqlite e exibe depois
        display_amount = Decimal(current_transaction[2])/100
        display_date = datetime.datetime.strptime(current_transaction[5], "%Y-%m-%d")
        display_date = datetime.datetime.strftime(display_date, "%d/%m/%Y")
        print(f"ID: {current_transaction[0]}", current_transaction[1], f"{display_amount:.2f}", current_transaction[3], current_transaction[4].capitalize(), display_date, current_transaction[6]) # traz o indice da tables do SQL

# display do resumo financeiro

def display_financial_summary(sql_cursor, start_date=None, end_date=None):
    summary_info = get_financial_summary(sql_cursor, start_date, end_date)
    if summary_info is None:
        return
    if start_date is not None and end_date is not None:
        start_date = datetime.datetime.strptime(start_date, "%Y-%m-%d")
        start_date = datetime.datetime.strftime(start_date, "%d/%m/%Y")
        end_date = datetime.datetime.strptime(end_date, "%Y-%m-%d")
        end_date = datetime.datetime.strftime(end_date, "%d/%m/%Y")
        print("Período:", start_date, "a", end_date)
        balance_label = "Saldo do período: "
    else:
        balance_label = "Saldo atual: "
    display_income = Decimal(summary_info["total_income"])/100
    display_expense = Decimal(summary_info["total_expenses"])/100
    display_balance = Decimal(summary_info["balance"])/100
    print("Total de receitas:",f"{display_income:.2f}")
    print("Total de despesas:",f"{display_expense:.2f}")
    print(balance_label,f"{display_balance:.2f}")
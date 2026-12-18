from database import get_saved_transactions
from decimal import Decimal
import datetime

# função do display do main menu

def display_main_menu():
    print("Bem-vindo ao seu registro de finanças!\n"
          "Escolha uma opção:\n" \
          "1. Cadastrar transação\n" \
          "2. Consultar transações\n" \
          "3. Editar transação\n" \
          "4. Excluir transação\n" \
          "5. Sair\n")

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
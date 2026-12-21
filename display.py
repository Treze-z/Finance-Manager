from database import get_saved_transactions
from decimal import Decimal
import datetime
from reports import get_financial_summary, get_category_totals, get_category_percentages, sort_categories_by_amount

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
    display_transactions(saved_transactions)
    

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

# display do relatório de categorias com porcentagem 

def display_category_report(sql_cursor, transaction_type, start_date, end_date):
    category_totals = get_category_totals(sql_cursor, transaction_type, start_date, end_date)
    if category_totals is None:
        print("Não foi possível apresentar essa informação.")
        return
    elif not category_totals:
        print("Nenhum registro encontrado.")
        return
    category_percentages = get_category_percentages(category_totals)
    sorted_categories = sort_categories_by_amount(category_totals)
    total_amount = sum(category_totals.values())
    display_start_date = datetime.date.fromisoformat(start_date).strftime("%d/%m/%Y")
    display_end_date = datetime.date.fromisoformat(end_date).strftime("%d/%m/%Y")
    print("---------------Relatório por categoria---------------")
    print("Tipo:", transaction_type)
    print("Período:", display_start_date, "a", display_end_date)
    print(f"{'Categoria':<20}{'Valor':>20}{'Participação':>18}")
    for category, amount in sorted_categories:
        display_amount = Decimal(amount) / 100
        display_percentage = category_percentages[category]
        formatted_amount = f"R$ {display_amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        formatted_percentage = f"{display_percentage:.2f}%".replace(".", ",")
        print(f"{category:<20}{formatted_amount:>20}{formatted_percentage:>18}")
    display_total = Decimal(total_amount) / 100
    formatted_total = f"R$ {display_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    print("----------------------------------------------------------")
    print(f"{'Total':<20}{formatted_total:>20}")

# display transactions refatorado

def display_transactions(transactions):
    if transactions is None:
        return
    elif not transactions:
        print("Nenhuma transação encontrada.")
        return
    for current_transaction in transactions: # percorre os registros recuperados do sqlite e exibe depois
        display_amount = Decimal(current_transaction[2])/100
        display_date = datetime.datetime.strptime(current_transaction[5], "%Y-%m-%d")
        display_date = datetime.datetime.strftime(display_date, "%d/%m/%Y")
        print(f"ID: {current_transaction[0]}", current_transaction[1], f"{display_amount:.2f}", current_transaction[3], current_transaction[4].capitalize(), display_date, current_transaction[6]) # traz o indice da tables do SQL
    
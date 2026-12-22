from database import insert_budget
from constants import EXPENSE_CATEGORIES
from input_handlers import select_option, get_transaction_amount, get_report_month, get_report_year

# registro do orçamento

def register_budget(sql_connection, sql_cursor):
    year_budget = get_report_year()
    month_budget = get_report_month()
    expense_budget = select_option(EXPENSE_CATEGORIES, "Selecione uma despesa que deseja controlar:")
    amount_budget = get_transaction_amount("Informe o limite de gastos para a categoria selecionada:")
    success = insert_budget(sql_connection, sql_cursor, expense_budget, amount_budget, month_budget, year_budget)
    if success:
        print("Orçamento cadastrado com sucesso!")

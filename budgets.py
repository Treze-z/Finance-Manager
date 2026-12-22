from database import insert_budget, get_budget_by_id, update_budget
from constants import EXPENSE_CATEGORIES
from input_handlers import select_option, get_transaction_amount, get_report_month, get_report_year, get_transaction_id
from display import display_saved_budgets

# registro do orçamento

def register_budget(sql_connection, sql_cursor):
    year_budget = get_report_year()
    month_budget = get_report_month()
    expense_budget = select_option(EXPENSE_CATEGORIES, "Selecione uma despesa que deseja controlar:")
    amount_budget = get_transaction_amount("Informe o limite de gastos para a categoria selecionada:")
    success = insert_budget(sql_connection, sql_cursor, expense_budget, amount_budget, month_budget, year_budget)
    if success:
        print("Orçamento cadastrado com sucesso!")

# edição do registro de orçamento

def edit_budget(sql_connection, sql_cursor):
    year_edit_budget = get_report_year()
    month_edit_budget = get_report_month()
    has_budgets = display_saved_budgets(sql_cursor, month_edit_budget, year_edit_budget)
    if not has_budgets:
        return
    selected_budget_id = get_transaction_id("Por favor, selecione o ID do orçamento que deseja editar: ")
    found_budget = get_budget_by_id(sql_cursor, selected_budget_id, month_edit_budget, year_edit_budget)
    if found_budget is None:
        print("Não foi possível recuperar o orçamento no período selecionado.")
        return
    new_amount = get_transaction_amount("Informe o novo limite de gastos para a categoria selecionada: ")
    success = update_budget(sql_connection, sql_cursor, selected_budget_id, new_amount, month_edit_budget, year_edit_budget)
    if success:
        print("Orçamento atualizado com sucesso!")
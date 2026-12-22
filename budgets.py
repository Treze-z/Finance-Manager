from database import insert_budget, get_budget_by_id, update_budget, delete_budget, get_budgets_by_period
from constants import EXPENSE_CATEGORIES
from input_handlers import select_option, get_transaction_amount, get_report_month, get_report_year, get_transaction_id, confirm_action
from display import display_saved_budgets
from reports import get_month_range, get_category_totals
from decimal import Decimal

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

# removendo o registro do orçamento do banco

def remove_budget(sql_connection, sql_cursor):
    year_remove_budget = get_report_year()
    month_remove_budget = get_report_month()
    budgets_to_remove = display_saved_budgets(sql_cursor, month_remove_budget, year_remove_budget)
    if not budgets_to_remove:
        return
    removed_budget_id = get_transaction_id("Selecione o ID do orçamento que deseja apagar.")
    found_budget = get_budget_by_id(sql_cursor, removed_budget_id, month_remove_budget, year_remove_budget)
    if found_budget is None:
        print("Não foi possível encontrar o orçamento no período selecionado.")
        return
    confirmation = confirm_action("Deseja realmente excluir este orçamento? S/N")
    if not confirmation:
        print("Operação cancelada.")
        return
    success = delete_budget(sql_connection, sql_cursor, removed_budget_id, month_remove_budget, year_remove_budget)
    if success:
        print("Orçamento excluído com sucesso!")
     
# somatória das categorias para definir o total gasto 

def get_budget_spending(sql_cursor, month, year):
    saved_budgets = get_budgets_by_period(sql_cursor, month, year)
    if saved_budgets is None:
        return None
    elif not saved_budgets:
        return []
    start_date, end_date = get_month_range(year, month)
    expense_totals = get_category_totals(sql_cursor, "DESPESA", start_date, end_date)
    if expense_totals is None:
        return None
    budget_spending = []
    for current_budget in saved_budgets:
        category = current_budget[1]
        budget_amount = current_budget[2]
        spent_amount = expense_totals.get(category, 0)
        available_amount = budget_amount - spent_amount
        used_percentage = Decimal(spent_amount) / Decimal(budget_amount) * 100
        budget_status = get_budget_status(used_percentage)
        budget_spending.append({"category": category,
        "budget_amount": budget_amount,
        "spent_amount": spent_amount,
        "available_amount": available_amount,
        "used_percentage": used_percentage,
        "budget_status": budget_status})
    return budget_spending

# classificação da situação do total de gastos do orçamento

def get_budget_status(used_percentage):
    if used_percentage < 80:
        return "Dentro do orçamento"
    elif used_percentage < 100:
        return "Próximo do limite"
    elif used_percentage == 100:
        return "Limite atingido"
    else:
        return "Limite ultrapassado"
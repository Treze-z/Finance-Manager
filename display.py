from database import get_saved_transactions, get_budgets_by_period
from decimal import Decimal
import datetime
from reports import get_financial_summary, get_category_totals, get_category_percentages, sort_categories_by_amount, compare_financial_periods

# função do display do main menu

def display_main_menu():
    print("Bem-vindo ao seu registro de finanças!\n"
          "Escolha uma opção:\n" \
          "1. Cadastrar transação\n" \
          "2. Consultar transações\n" \
          "3. Editar transação\n" \
          "4. Excluir transação\n" \
          "5. Relatórios financeiros\n" \
          "6. Controle de orçamentos\n" \
          "7. Exportação e backup de dados\n" \
          "8. Sair\n")

# função do display das informações cadastradas

def display_saved_transactions(sql_cursor):
    saved_transactions = get_saved_transactions(sql_cursor)
    if saved_transactions is None:
        return
    display_transactions(saved_transactions)
    
# display dos orçamentos cadastrados

def display_saved_budgets(sql_cursor, month, year):
    saved_budgets = get_budgets_by_period(sql_cursor, month, year)
    if saved_budgets is None:
        return False
    elif not saved_budgets:
        print("Não existe orçamento cadastrado para o período")
        return False
    print(f"Orçamentos cadastrados - {month:02d}/{year:04d}")
    print(f"{'ID':<6}{'Categoria':<20}{'Limite de gastos':>20}")
    print("-" * 46)
    for current_budget in saved_budgets:  
        display_amount = Decimal(current_budget[2]) / 100
        formatted_amount = f"R$ {display_amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        print(f"{current_budget[0]:<6}{current_budget[1]:<20}{formatted_amount:>20}")
    return True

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

# display do comparador de períodos

def display_period_comparison(sql_cursor, first_start_date, first_end_date, second_start_date, second_end_date):
    comparison = compare_financial_periods(sql_cursor, first_start_date, first_end_date, second_start_date, second_end_date)
    if comparison is None:
        return
    first_display_start = datetime.date.fromisoformat(first_start_date).strftime("%d/%m/%Y")
    first_display_end = datetime.date.fromisoformat(first_end_date).strftime("%d/%m/%Y")
    second_display_start = datetime.date.fromisoformat(second_start_date).strftime("%d/%m/%Y")
    second_display_end = datetime.date.fromisoformat(second_end_date).strftime("%d/%m/%Y")
    print("Comparação entre períodos financeiros")
    print()
    print(f"Período A: {first_display_start} a {first_display_end}")
    print(f"Período B: {second_display_start} a {second_display_end}")
    indicators = {
        "total_income": "Receitas",
        "total_expenses": "Despesas",
        "balance": "Saldo"
    }
    print(f"{'Indicador':<15}{'Período A':>20}{'Período B':>20}{'Diferença':>20}{'Variação':>15}")
    for indicator_key, indicator_label in indicators.items():
        first_value = comparison["first_summary"][indicator_key]
        second_value = comparison["second_summary"][indicator_key]
        difference = comparison["differences"][indicator_key]
        percentage_change = comparison["percentage_changes"][indicator_key]
        first_display_value = Decimal(first_value) / 100 
        second_display_value = Decimal(second_value) / 100
        display_difference = Decimal(difference) / 100
        formatted_first_value = f"R$ {first_display_value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        formatted_second_value = f"R$ {second_display_value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        if display_difference > 0:
            difference_sign = "+"
        elif display_difference < 0:
            difference_sign = "-"
        else:
            difference_sign = ""
        formatted_difference = f"{difference_sign}R$ {abs(display_difference):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        if percentage_change is None:
            formatted_percentage = "N/A"
        else: 
            formatted_percentage = f"{difference_sign}{abs(percentage_change):.2f}%".replace(".", ",")
        print(f"{indicator_label:<15}{formatted_first_value:>20}{formatted_second_value:>20}{formatted_difference:>20}{formatted_percentage:>15}")

# display do orçamento

def display_budget_report(budget_spending, month, year):
    if budget_spending is None:
        print("Não foi possível gerar o relatório.")
        return
    if not budget_spending:
        print("Não existem orçamentos cadastrados para o período selecionado.")
        return
    print(f"Acompanhamento de orçamentos - {month:02d}/{year:04d}")
    print("-" * 116)
    print(f"{'Categoria':<18}{'Orçamento':>20}{'Gasto':>20}{'Disponível':>20}{'Utilizado':>14}  {'Situação':<22}")
    for current_budget in budget_spending:
        category = current_budget["category"]
        budget_amount = current_budget["budget_amount"]
        display_amount = Decimal(budget_amount) / 100
        spent_amount = current_budget["spent_amount"]
        display_spent = Decimal(spent_amount) / 100
        available_amount = current_budget["available_amount"]
        display_available = Decimal(available_amount) / 100
        used_percentage = current_budget["used_percentage"]
        budget_status = current_budget["budget_status"]
        formatted_budget = f"R$ {display_amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        formatted_spent = f"R$ {display_spent:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        if display_available < 0:
            formatted_available = f"-R$ {abs(display_available):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        else:
            formatted_available = f"R$ {display_available:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        formatted_percentage = f"{used_percentage:.2f}%".replace(".", ",")
        print(f"{category:<18}{formatted_budget:>20}{formatted_spent:>20}{formatted_available:>20}{formatted_percentage:>14}  {budget_status:<22}")
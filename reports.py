from database import get_financial_totals, get_transactions_by_type_and_period
import calendar
import datetime
from decimal import Decimal

# relatórios financeiros

def get_financial_summary(sql_cursor, start_date=None, end_date=None):
    
    financial_totals = get_financial_totals(sql_cursor, start_date, end_date)
    if financial_totals is None:
        return 
    income_total, expense_total = financial_totals 
    balance = income_total - expense_total
    financial_summary = {
        "total_income": income_total,
        "total_expenses": expense_total,
        "balance": balance }
    return financial_summary

# função do calendar que traz a quantidade de dias no mês

def get_month_range(year, month):
    _, last_day = calendar.monthrange(year, month)
    start_date = datetime.date(year, month, 1).isoformat()
    end_date = datetime.date(year, month, last_day).isoformat()
    return start_date, end_date

# função que traz o ano

def get_year_range(year):
    start_date = datetime.date(year, 1, 1).isoformat()
    end_date = datetime.date(year, 12, 31).isoformat()
    return start_date, end_date

# acumula os valores de categoria para uma única exibição

def get_category_totals(sql_cursor, transaction_type, start_date, end_date):
    period_transactions = get_transactions_by_type_and_period(sql_cursor, transaction_type, start_date, end_date)
    if period_transactions is not None:
        category_dict = {}
        for category, amount in period_transactions:
            category_dict[category] = category_dict.get(category, 0) + amount
        return category_dict

# categoria em porcentagem

def get_category_percentages(category_totals):
    if category_totals is None:
        print("Não foi possível apresentar essa informação.")
        return
    total_amount = sum(category_totals.values())
    if total_amount == 0:
        return {}
    percentage_dict = {}
    for category, amount in category_totals.items():
        percentage_dict[category] =  Decimal(amount)/total_amount*100
    return percentage_dict

# função de organização decrescente dos valores das categorias

def sort_categories_by_amount(category_totals):
    if category_totals is None:
        print("Não foi possível apresentar essa informação.")
        return
    sorted_categories = sorted(category_totals.items(), key=lambda item: item[1], reverse=True)
    return sorted_categories

# comparador de valores por período

def compare_financial_periods(sql_cursor, first_start_date, first_end_date, second_start_date, second_end_date):
    first_summary = get_financial_summary(sql_cursor, first_start_date, first_end_date)
    second_summary = get_financial_summary(sql_cursor, second_start_date, second_end_date)
    if first_summary is None or second_summary is None:
        return
    income_difference = second_summary["total_income"] - first_summary["total_income"]
    expense_difference = second_summary["total_expenses"] - first_summary["total_expenses"]
    balance_difference = second_summary["balance"] - first_summary["balance"]
    income_percentage_change = calculate_percentage_change(first_summary["total_income"], income_difference)
    expense_percentage_change = calculate_percentage_change(first_summary["total_expenses"], expense_difference)
    balance_percentage_change = calculate_percentage_change(first_summary["balance"], balance_difference)
    differences = {
        "total_income": income_difference,
        "total_expenses": expense_difference,
        "balance": balance_difference
    }
    percentage_changes = {
        "total_income": income_percentage_change,
        "total_expenses": expense_percentage_change,
        "balance": balance_percentage_change
    }
    period_comparison = {
        "first_summary": first_summary,
        "second_summary": second_summary,
        "differences": differences,
        "percentage_changes": percentage_changes
    }
    return period_comparison

# cálculo da variação percentual

def calculate_percentage_change(initial_value, difference):
    if initial_value <= 0:
        return None
    return Decimal(difference) / initial_value * 100

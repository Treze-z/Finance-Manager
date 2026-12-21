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
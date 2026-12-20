from database import get_financial_totals
import calendar
import datetime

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
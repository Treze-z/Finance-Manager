from database import get_financial_totals



# relatórios financeiros

def get_financial_summary(sql_cursor):
    
    financial_totals = get_financial_totals(sql_cursor)
    if financial_totals is None:
        return 
    income_total, expense_total = financial_totals 
    balance = income_total - expense_total
    financial_summary = {
        "total_income": income_total,
        "total_expenses": expense_total,
        "balance": balance }
    return financial_summary 
from database import initialize_database, filter_transactions
from transactions import register_transaction, edit_transaction, remove_transaction
from display import display_main_menu, display_financial_summary, display_category_report, display_transactions, display_period_comparison
from input_handlers import get_menu_option, select_option, get_report_month, get_report_year, get_date_range, get_transaction_type, get_search_term, get_filter_value, get_amount_range
from constants import REPORT_OPTIONS, SEARCH_OPTIONS
from reports import get_month_range, get_year_range

# menu dos registros por período

def financial_reports_menu(sql_cursor):
    while True:
        report_option = select_option(REPORT_OPTIONS, "Por favor, selecione uma opção: ")
        if report_option == "Voltar ao menu principal":
            break
        elif report_option == "Resumo geral":
            display_financial_summary(sql_cursor)
        elif report_option == "Relatório mensal":
            month = get_report_month()
            year = get_report_year()
            start_date, end_date = get_month_range(year, month)
            display_financial_summary(sql_cursor, start_date, end_date)
        elif report_option == "Relatório anual":
            year = get_report_year()
            start_date, end_date = get_year_range(year)
            display_financial_summary(sql_cursor, start_date, end_date)
        elif report_option == "Relatório por categoria":
            transaction_type = get_transaction_type()
            start_date, end_date = get_date_range()
            display_category_report(sql_cursor, transaction_type, start_date, end_date)
        elif report_option == "Período personalizado":
            start_date, end_date = get_date_range()
            display_financial_summary(sql_cursor, start_date, end_date)
        elif report_option == "Comparação entre períodos":
            print("Por favor, selecione o primeiro período que deseja comparar.")
            first_start_date, first_end_date = get_date_range()
            print("Por favor, selecione o segundo período que deseja comparar.")
            second_start_date, second_end_date = get_date_range()
            display_period_comparison(sql_cursor, first_start_date, first_end_date, second_start_date, second_end_date)

# menu das transações com pesquisa e filtros

def transaction_search_menu(sql_cursor):
    filters = {}
    while True:
        search_option = select_option(SEARCH_OPTIONS, "Selecione como deseja ver suas transações!")
        if search_option == "Voltar ao menu principal":
            break
        elif search_option == "Filtrar por descrição":
            filters["search_term"] = get_search_term()
        elif search_option == "Filtrar por tipo":
            filters["transaction_type"] = get_filter_value("type")
        elif search_option == "Filtrar por categoria":
            filters["category"] = get_filter_value("category")
        elif search_option == "Filtrar por método de pagamento":
            filters["payment_method"] = get_filter_value("payment_method")
        elif search_option == "Filtrar por período":
            filters["start_date"], filters["end_date"] = get_date_range()
        elif search_option == "Filtrar por intervalo de valores":
            filters["min_amount"], filters["max_amount"] = get_amount_range()
        elif search_option == "Executar pesquisa":
            filtered_transactions = filter_transactions(sql_cursor, **filters)
            display_transactions(filtered_transactions)
        elif search_option == "Limpar filtros":
            filters.clear()
            print("Filtros removidos.")

# começo do loop de novo registro

def main():
    sql_connection, sql_cursor = initialize_database()
    try:
        while True:
            display_main_menu()
            menu_option = get_menu_option()
            if menu_option == 1:
                register_transaction(sql_connection,sql_cursor)
            elif menu_option == 2:
                transaction_search_menu(sql_cursor)
            elif menu_option == 3:
                edit_transaction(sql_connection, sql_cursor)
            elif menu_option == 4:
                remove_transaction(sql_connection, sql_cursor)
            elif menu_option == 5:
                financial_reports_menu(sql_cursor)
            elif menu_option == 6:
                break
    finally: # ocorre mesmo quando há um except
        sql_cursor.close() # fecha o cursor
        sql_connection.close() # fecha a conexão com o database

if __name__ == "__main__":
    main()


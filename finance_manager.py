from database import initialize_database, filter_transactions
from transactions import register_transaction, edit_transaction, remove_transaction
from display import display_main_menu, display_financial_summary, display_category_report, display_transactions, display_period_comparison, display_saved_budgets, display_budget_report
from input_handlers import get_menu_option, select_option, get_report_month, get_report_year, get_date_range, get_transaction_type, get_search_term, get_filter_value, get_amount_range
from constants import REPORT_OPTIONS, SEARCH_OPTIONS, BUDGET_OPTIONS, EXPORT_BACKUP_OPTIONS
from reports import get_month_range, get_year_range
from budgets import register_budget, edit_budget, remove_budget, get_budget_spending
from data_export import export_all_transactions, export_transactions_by_period
from backup import create_database_backup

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

# menu do budget 

def budget_menu(sql_connection, sql_cursor):
    while True:
        budget_option = select_option(BUDGET_OPTIONS, "Selecione uma opção do menu do orçamento.")
        if budget_option == "Voltar ao menu principal":
            break
        elif budget_option == "Cadastrar orçamento":
            register_budget(sql_connection, sql_cursor)
        elif budget_option == "Consultar orçamentos":
            year_option = get_report_year()
            month_option = get_report_month()
            display_saved_budgets(sql_cursor, month_option, year_option)
        elif budget_option == "Editar orçamento":
            edit_budget(sql_connection, sql_cursor)
        elif budget_option == "Excluir orçamento":
            remove_budget(sql_connection, sql_cursor)
        elif budget_option == "Acompanhamento de orçamentos":
            year_report = get_report_year()
            month_report = get_report_month()
            budget_speding = get_budget_spending(sql_cursor, month_report, year_report)
            display_budget_report(budget_speding, month_report, year_report)

# menu do backup

def export_backup_menu(sql_connection, sql_cursor):
    while True:
        export_option = select_option(EXPORT_BACKUP_OPTIONS, "Selecione uma opção de exportação e backup.")
        if export_option == "Exportar todas as transações":
            file_path = export_all_transactions(sql_cursor)
            if file_path:
                print("Exportação foi realizada com sucesso!")
                print("Caminho:", file_path)
        elif export_option == "Exportar transações por período":
            start_date, end_date = get_date_range()
            file_path = export_transactions_by_period(sql_cursor, start_date, end_date)
            if file_path:
                print("Exportação foi realizada com sucesso!")
                print("Caminho:", file_path)
        elif export_option == "Criar backup do banco de dados":
            backup_path = create_database_backup(sql_connection)
            if backup_path:
                print("Backup foi realizado com sucesso!")
                print("Caminho:", backup_path)
        elif export_option == "Voltar ao menu principal":
            break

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
                budget_menu(sql_connection, sql_cursor)
            elif menu_option == 7:
                export_backup_menu(sql_connection, sql_cursor)
            elif menu_option == 8:
                break
    finally: # ocorre mesmo quando há um except
        sql_cursor.close() # fecha o cursor
        sql_connection.close() # fecha a conexão com o database

if __name__ == "__main__":
    main()


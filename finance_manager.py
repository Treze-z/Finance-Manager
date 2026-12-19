from database import initialize_database
from transactions import register_transaction, edit_transaction, remove_transaction
from display import display_saved_transactions, display_main_menu, display_financial_summary
from input_handlers import get_menu_option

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
                display_saved_transactions(sql_cursor)
            elif menu_option == 3:
                edit_transaction(sql_connection, sql_cursor)
            elif menu_option == 4:
                remove_transaction(sql_connection, sql_cursor)
            elif menu_option == 5:
                display_financial_summary(sql_cursor)
            elif menu_option == 6:
                break
    finally: # ocorre mesmo quando há um except
        sql_cursor.close() # fecha o cursor
        sql_connection.close() # fecha a conexão com o database

if __name__ == "__main__":
    main()

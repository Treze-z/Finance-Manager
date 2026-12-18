from database import initialize_database
from transactions import register_transaction
from display import display_saved_transactions

    # começo do loop de novo registro

def main():
    sql_connection, sql_cursor = initialize_database()
    try:
        while True:     
            register_transaction(sql_connection, sql_cursor)
            # loop de novo registro
            new_transaction = input("Deseja fazer um novo registro?\n").upper() # pergunta de um novo registro
            while new_transaction != "S" and new_transaction != "N": # loop pra verificação de novo registro
                new_transaction = input("Por favor escolha uma opção válida.\n").upper()
            if new_transaction == "S": # if pra voltar
                continue
            elif new_transaction == "N": # elseif pra terminar
                break
        display_saved_transactions(sql_cursor)
    finally: # ocorre mesmo quando há um except
        sql_cursor.close() # fecha o cursor
        sql_connection.close() # fecha a conexão com o database

if __name__ == "__main__":
    main()

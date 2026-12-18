import sqlite3
from pathlib import Path
import sys

# inicialização do database

def initialize_database():
    sql_connection = None
    try:
        # criação do diretório para o database
        
        base_directory = Path(__file__).resolve().parent # cria um caminho absoluto do diretório onde está localizado o arquivo
        database_directory = base_directory / "Database" # constrói o caminho da pasta Database
        database_directory.mkdir(parents=True, exist_ok=True) # caso não exista, vai criar o diretório Database
        database_path = database_directory / "finance_manager.db" # representa o caminho completo do arquivo
        
        # conexão do database

        sql_connection = sqlite3.connect(database_path) # faz a conexão com o banco do sqlite
        sql_cursor = sql_connection.cursor() # permite executar os comandos do SQL e recupera os resultados
        
        # criação da tabela caso não exista
        
        sql_cursor.execute("""CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY,
        description TEXT NOT NULL,
        amount INTEGER NOT NULL CHECK(amount > 0),
        category TEXT NOT NULL,
        type TEXT NOT NULL CHECK(type IN ('RECEITA', 'DESPESA')),
        date TEXT NOT NULL,
        payment_method TEXT NOT NULL
        );""")
        sql_connection.commit()
    except OSError as system_error:
        print("Não foi possível acessar o diretório do banco de dados. Tente novamente.")
        print("Erro:",system_error)
        if sql_connection is not None:
            sql_connection.close()
        sys.exit(1)
    except sqlite3.Error as database_error:
        print("Não foi possível inicializar o banco de dados. Tente novamente")
        print("Erro:",database_error)
        if sql_connection is not None:
            sql_connection.close()
        sys.exit(1)
    return sql_connection, sql_cursor

    # função de insert no SQL

def insert_transaction(sql_connection, sql_cursor, description, amount_cents, selected_category, transaction_type, date_iso, selected_method):
    while True:
        try:
            sql_cursor.execute("""INSERT INTO transactions ( 
                        description,
                        amount,
                        category,
                        type,
                        date,
                        payment_method
                        )
                        VALUES (?, ?, ?, ?, ?, ?)""", (description, amount_cents, selected_category, transaction_type, date_iso, selected_method))
            sql_connection.commit() # confirmação de registro no db
            break
        except sqlite3.OperationalError as insert_error: # captura de erro que envolva o banco de dados
            sql_connection.rollback()
            print("Não foi possível salvar a transação.")
            print("Erro:",insert_error)
            retry_insert = input("Deseja tentar salvar novamente?\n").strip().upper()
            while retry_insert != "S" and retry_insert != "N":
                retry_insert = input("Por favor escolha uma opção válida.\n").strip().upper()
            if retry_insert == "S":
                continue
            elif retry_insert == "N":
                print("A transação não foi salva.")
                break
        except sqlite3.IntegrityError as check_error: # indica erros com o registro do banco, como NOT NULL, CHECK e UNIQUE
            sql_connection.rollback()
            print("Os valores informados não são válidos.")
            print("Erro:", check_error)
            break

    # recupera os registros do banco de dados

def get_saved_transactions(sql_cursor):
    try:
        sql_cursor.execute("SELECT * FROM transactions ORDER BY id ASC")
        saved_transactions = sql_cursor.fetchall()
    except sqlite3.Error as query_error:
        print("Não foi possível recuperar as transações.")
        print("Erro:", query_error)
        return None
    else:
        return saved_transactions
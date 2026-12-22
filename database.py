import sqlite3
from pathlib import Path
import sys

ALLOWED_UPDATE_FIELDS = [
    "description",
    "amount",
    "category",
    "date",
    "payment_method"
]

ALLOWED_FILTER_FIELDS = [
    "type",
    "category",
    "payment_method"
]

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
        sql_cursor.execute("""CREATE TABLE IF NOT EXISTS budgets (
        id INTEGER PRIMARY KEY,
        category TEXT NOT NULL,
        amount INTEGER NOT NULL CHECK (typeof(amount) = 'integer' AND amount > 0),
        month INTEGER NOT NULL CHECK (typeof(month) = 'integer' AND month BETWEEN 1 AND 12),
        year INTEGER NOT NULL CHECK (typeof(year) = 'integer' AND year BETWEEN 1 AND 9999),
        UNIQUE (category, month, year)
        )""")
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

# função de insert na tabela transactions do SQL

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

# função de insert na tabela budget do SQl

def insert_budget(sql_connection, sql_cursor, category, amount, month, year):
    try:
        sql_cursor.execute("""INSERT INTO budgets (category, amount, month, year)
        VALUES (?, ?, ?, ?)""",(category, amount, month, year))
        sql_connection.commit()
        return True
    except sqlite3.IntegrityError as integrity_error:
        sql_connection.rollback()
        if integrity_error.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            print("Já existe um orçamento para essa categoria no mês e ano selecionados.")
        else:
            print("Por favor, insira um valor válido.")
        return False
    except sqlite3.Error as budget_error:
        sql_connection.rollback()
        print("Falha ao cadastrar o orçamento.")
        print("Erro: ", budget_error)
        return False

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

# recupera os registros do banco budget

def get_budgets_by_period(sql_cursor, month, year):
    try:
        sql_cursor.execute("""SELECT id, category, amount, month, year
        FROM budgets
        WHERE month = ? AND year = ?
        ORDER BY id ASC""", (month, year))
        saved_budgets = sql_cursor.fetchall()
        return saved_budgets
    except sqlite3.Error as budget_query_error:
        print("Não foi possível recuperar seus orçamentos")
        print("Erro:", budget_query_error)
        return None


# seleção do ID selecionado no input

def get_transaction_by_id(sql_cursor, transaction_id):
    try:
        sql_cursor.execute("SELECT * FROM transactions WHERE id = ?", (transaction_id,))
        selected_transaction = sql_cursor.fetchone()
    except sqlite3.Error as id_error:
        print("Não foi possível consultar esta transação")
        print("Erro: ", id_error)
    else:
        return selected_transaction

# campo de update no database

def update_transaction_field(sql_connection, sql_cursor, transaction_id, field, new_value):
    if field not in ALLOWED_UPDATE_FIELDS:
        print("Opção inválida.")
        return False
    try:
        sql_cursor.execute(f"""UPDATE transactions
        SET {field} = ?
        WHERE id = ?""", (new_value, transaction_id))
        if sql_cursor.rowcount == 0:
            sql_connection.rollback()
            print("Transação não encontrada.")
            return False
        sql_connection.commit()
        return True
    except sqlite3.Error as update_error:
        sql_connection.rollback()
        print("Não foi possível realizar a mudança.")
        print("Erro: ", update_error)
        return 

# update da categoria

def update_transaction_type(sql_connection, sql_cursor, transaction_id, new_type, new_category):
    try:
        sql_cursor.execute("""UPDATE transactions
        SET type = ?, category = ?
        WHERE id = ?""", (new_type, new_category, transaction_id))
        if sql_cursor.rowcount == 0:
            sql_connection.rollback()
            print("Transação não encontrada.")
            return False
        sql_connection.commit()
        return True
    except sqlite3.Error as update_error:
        sql_connection.rollback()
        print("Não foi possível realizar a mudança.")
        print("Erro: ", update_error)
        return False

# delete do registro

def delete_transaction(sql_connection, sql_cursor, transaction_id):
    try:
        sql_cursor.execute("""DELETE FROM transactions WHERE id = ?""", (transaction_id,))
        if sql_cursor.rowcount == 0:
            sql_connection.rollback()
            print("Transação não encontrada.")
            return False
        sql_connection.commit()
        return True
    except sqlite3.Error as delete_error:
        sql_connection.rollback()
        print("Não foi possível deletar a transação.")
        print("Erro: ", delete_error)
        return False

# deleta o orçamento criado

def delete_budget(sql_connection, sql_cursor, budget_id, month, year):
    try:
        sql_cursor.execute("""DELETE FROM budgets
        WHERE id = ? AND month = ? AND year = ?""", (budget_id, month, year))
        if sql_cursor.rowcount == 0:
            sql_connection.rollback()
            print("Orçamento não encontrado.")
            return False
        sql_connection.commit()
        return True
    except sqlite3.Error as delete_budget_error:
        sql_connection.rollback()
        print("Não foi possível deletar o orçamento")
        print("Erro:", delete_budget_error)
        return False

# agrega os valores de receita e despesa e também filtra por datas

def get_financial_totals(sql_cursor, start_date=None, end_date=None):
    if (start_date is None and end_date is not None) or (start_date is not None and end_date is None):
        print("Não foi possível selecionar nenhum período.")
        return
    if (start_date is not None and end_date is not None) and (start_date > end_date):
        print("Por favor, selecione um período de datas válido.")
        return
    try:
        if start_date is None and end_date is None:
            sql_cursor.execute("""SELECT type, amount
            FROM transactions;""")
        else:
            sql_cursor.execute("""SELECT type, amount
            FROM transactions
            WHERE date BETWEEN ? AND ?;""", (start_date, end_date))
        income_total = 0
        expense_total = 0
        for transaction_type, amount in sql_cursor:
            if transaction_type == "RECEITA":
                income_total += amount
            elif transaction_type == "DESPESA":
                expense_total += amount
        return income_total, expense_total
    except sqlite3.Error as financial_info_error:
        print("Não foi possível apresentar os valores.")
        print("Erro: ", financial_info_error)

# chama os valores por categoria e período

def get_transactions_by_type_and_period(sql_cursor, transaction_type, start_date, end_date):
    if start_date > end_date:
        print("Por favor, selecione uma data válida.")
        return
    try:
        sql_cursor.execute("""SELECT category, amount
        FROM transactions
        WHERE type = ?
        AND date BETWEEN ? AND ?;""", (transaction_type, start_date, end_date))
        saved_info = sql_cursor.fetchall()
        return saved_info
    except sqlite3.Error as search_error:
        print("Não foi possível localizar essa pesquisa.")
        print("Erro:", search_error)
        return None

# pesquisa e filtro no banco de dados

def search_transactions_by_description(sql_cursor, search_term):
    try:
        escaped_term = search_term.replace("!", "!!").replace("%", "!%").replace("_", "!_")
        sql_cursor.execute("""SELECT *
        FROM transactions
        WHERE description LIKE '%' || ? || '%' ESCAPE '!'
        ORDER BY id ASC;""", (escaped_term,))
        search_result = sql_cursor.fetchall()
        return search_result
    except sqlite3.Error as search_error:
        print("Não foi possível realizar a pesquisa.")
        print("Erro:", search_error)
        return None 

# pesquisas por categoria, tipo de transação e método de pagamento

def filter_transactions_by_field(sql_cursor, field, filter_value):
    if field not in ALLOWED_FILTER_FIELDS:
        print("Não foi possível identificar esse filtro.")
        return None
    try:
        sql_cursor.execute(f"""SELECT *
        FROM transactions
        WHERE {field} = ?
        ORDER BY id ASC;""", (filter_value,))
        filter_result = sql_cursor.fetchall()
        return filter_result
    except sqlite3.Error as filter_error:
        print("Não foi possível identificar este filtro.")
        print("Erro:", filter_error)
        return None

# pesquisa por período

def filter_transactions_by_period(sql_cursor, start_date, end_date):
    if start_date > end_date:
        print("Por favor, selecione um intervalo válido.")
        return None
    try: 
        sql_cursor.execute("""SELECT *
        FROM transactions
        WHERE date BETWEEN ? AND ?
        ORDER BY id ASC;""", (start_date, end_date))
        period_result = sql_cursor.fetchall()
        return period_result
    except sqlite3.Error as period_error:
        print("Não foi possível localizar essa data.")
        print("Erro:", period_error)
        return None

# filtro do valores inputados

def filter_transactions_by_amount(sql_cursor, min_amount, max_amount):
    if min_amount > max_amount:
        print("Por favor, selecione um valor válido.")
        return None
    try: 
        sql_cursor.execute("""SELECT *
        FROM transactions
        WHERE amount BETWEEN ? AND ?
        ORDER BY id ASC;""", (min_amount, max_amount))
        transactions_result = sql_cursor.fetchall()
        return transactions_result
    except sqlite3.Error as transaction_error:
        print("Não foi possível identificar esse intervalo.")
        print("Erro:", transaction_error)
        return None

# filtro de transação, data, valor e categoria

def filter_transactions(sql_cursor, search_term=None, transaction_type=None, category=None, payment_method=None, start_date=None, end_date=None, min_amount=None, max_amount=None):
    conditions = []
    parameters = []
    if transaction_type is not None:
        conditions.append("type = ?")
        parameters.append(transaction_type)
    if category is not None:
        conditions.append("category = ?")
        parameters.append(category)
    if payment_method is not None:
        conditions.append("payment_method = ?")
        parameters.append(payment_method)
    if search_term is not None:
        escaped_term = search_term.replace("!", "!!").replace("%", "!%").replace("_", "!_")
        conditions.append("description LIKE '%' || ? || '%' ESCAPE '!'")
        parameters.append(escaped_term)
    if (start_date is None) and (end_date is not None) or (start_date is not None) and (end_date is None):
        print("Por favor, selecione um período válido.")
        return None
    if (start_date is not None) and (end_date is not None):
        if start_date > end_date:
            print("Por favor, selecione um período válido.")
            return None
        conditions.append("date BETWEEN ? AND ?")
        parameters.extend([start_date, end_date])
    if (min_amount is None) and (max_amount is not None) or (min_amount is not None) and (max_amount is None):
        print("Por favor, selecione um valor válido.")
        return None
    if (min_amount is not None) and (max_amount is not None):
        if min_amount > max_amount:
            print("Por favor, selecione um intervalo válido.")
            return None
        conditions.append("amount BETWEEN ? AND ?")
        parameters.extend([min_amount, max_amount])
    query = "SELECT * FROM transactions"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY id ASC;"
    try:
        sql_cursor.execute(query, parameters)
        fitered_transactions = sql_cursor.fetchall()
        return fitered_transactions
    except sqlite3.Error as filter_error:
        print("Não foi possível aplicar esse filtro.")
        print("Erro:", filter_error)
        return None

# procura do registro para edição de orçamento

def get_budget_by_id(sql_cursor, budget_id, month, year):
    try:
        sql_cursor.execute("""SELECT id, category, amount, month, year
        FROM budgets
        WHERE id = ? AND month = ? AND year = ?""", (budget_id, month, year))
        budget_register = sql_cursor.fetchone()
        return budget_register
    except sqlite3.Error as register_error:
        print("Não foi possível localizar o orçamento.")
        print("Erro:", register_error)
        return None

# atualiza o valor do orçamento encontrado

def update_budget(sql_connection, sql_cursor, budget_id, amount, month, year):
    try:
        sql_cursor.execute("""UPDATE budgets
        SET amount = ?
        WHERE id = ? AND month = ? AND year = ?""", (amount, budget_id, month, year))
        if sql_cursor.rowcount == 0:
            sql_connection.rollback()
            print("Orçamento não encontrado para o período selecionado.")
            return False
        sql_connection.commit()
        return True
    except sqlite3.Error as update_budget_error:
        sql_connection.rollback()
        print("Não foi possível realizar a mudança.")
        print("Erro: ", update_budget_error)
        return False
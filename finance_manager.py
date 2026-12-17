import datetime
import sqlite3
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sys

income_categories = [
    "Salário",
    "Freelance",
    "Investimentos",
    "Vendas",
    "Cashback",
    "Outros"
]

expense_categories = [
    "Moradia",
    "Alimentação",
    "Transporte",
    "Saúde",
    "Educação",
    "Lazer",
    "Assinaturas",
    "Compras",
    "Outros"
]

payment_methods = [
    "Dinheiro",
    "Pix",
    "Cartão de débito",
    "Cartão de crédito",
    "Transferência bancária",
    "Outros"
]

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

while True:
    
    transaction_type = input("Seu registro é uma Receita ou uma Despesa? ").upper()

    while transaction_type != "RECEITA" and transaction_type != "DESPESA":
        print("Por favor escolha uma opção válida.\n")
        transaction_type = input("Seu registro é uma Receita ou uma Despesa?\n").upper()

        # escolha de categoria do registro

            # receita

    if transaction_type == "RECEITA":
        print("Escolha uma categoria:")
        for index, category in enumerate(income_categories, start=1): # esse for com o index e category traz a lista enumerada, o enumerate faz isso, o start faz ela aparecer do número 1 e não 0
            print(index, category)
        while True: #repete a seleção de categorias
            try: # try pra pegar erros no input das categorias
                category_choice = int(input())
                total_categories = len(income_categories) # o len retorna a quantidade de elementos da lista, no caso 6, a variável é atribuída com o valor (6)
                if category_choice > total_categories: # if pra caso digite um número maior que 6
                    print("Por favor escolha uma opção válida")
                    continue
                elif category_choice < 1: #elseif pra caso seja menor que 6
                    print("Por favor escolha uma opção válida")
                    continue
                selected_category = income_categories[category_choice -1] # faz o índice da lista começar pelo número 1 e não 0 / diferente do start do enumerate que só faz a demonstração / valor só é atribuído depois que a conversão pra int e a validação do if acontecerem
                break # quebra o loop de seleção de categorias
            except ValueError: # retorno caso pegue o erro
                print("Por favor escolha uma opção válida")
                continue

            # despesa / considerar comentários da receita iguais para esse, a única coisa que altera é a lista (expense_categories)

    elif transaction_type == "DESPESA":
        print("Escolha uma categoria:")
        for index, category in enumerate(expense_categories, start=1):
            print(index, category)
        while True: 
            try: 
                category_choice = int(input())
                total_categories = len(expense_categories) # esse len é da outra lista, no caso ele passa o valor 9 para a variável
                if category_choice > total_categories:
                    print("Por favor escolha uma opção válida")
                    continue
                elif category_choice < 1:
                    print("Por favor escolha uma opção válida")
                    continue
                selected_category = expense_categories[category_choice -1]
                break
            except ValueError:
                print("Por favor escolha uma opção válida")
                continue

        # descriçao e valor do registro

    description = input("Digite a descrição da transação: ").strip() # recebe a descrição e armazena em description
    while description == "": # while para detectar se a descrição está vazia
        description = input("Por favor digite uma descrição válida.\n").strip()  # solicita uma nova descrição caso vazia e atualiza o valor de description

    # informa o valor do registro
    
    while True: # while para detectar se o valor é válido
        try:
            amount = (input("Digite o valor da transação: ")) # recebe o input do usuário como string e armazena em amount
            if amount == "":
                print("Por favor digite um valor.")
                continue # repetição do loop caso o valor seja uma string vazia
            amount = Decimal(amount) # momento em que acontece a conversão do valor utilizando o tipo Decimal
            if not amount.is_finite(): # verificação se não é um número infinito
                print("Por favor digite um valor válido.")
                continue
            if amount > Decimal("92233720368547758.07"):
                print("Valor máximo excedido")
                continue
            decimal_amount = amount.quantize(Decimal("0.01")) # corrige a seleção para um número decimal de 2 casas
            if amount != decimal_amount:
                print("Por favor, utilize no máximo duas casas decimais")
                continue
            if amount <= 0:
                print("Por favor digite um valor válido.")
                continue
            elif amount > 0:
                break # término do loop caso consiga converter o valor da string para decimal
        except InvalidOperation: 
            print("Valor inválido") # mensagem que aparece caso a conversão do decimal falhe

    amount_cents = int(amount * 100) # conversão de decimal para int, necessário para armazenamento no sql pois a coluna é INTEGER
 
    # informa uma data
    
    while True: 
        try:
            date = (input("Digite uma data: "))
            convertDate = datetime.datetime.strptime(date, "%d/%m/%Y") # converte o valor do input de string em datetime, corrige para o valor de data correto
            date = convertDate
            break
        except ValueError:
            print("Por favor insira uma data válida.")
            continue

    date_iso = datetime.datetime.strftime(date, "%Y-%m-%d") # armazena a data em forma iso 8601, melhor para organização das tables no sql

    # informa um método de pagamento

    print("Por favor, selecione um método de pagamento") 
    for index, payment_category in enumerate(payment_methods, start=1): # esse for é identico ao de seleção de categorias, adaptei somente para a nova lista payment_methods 
        print(index, payment_category)
    while True: 
        try: 
            payment_choice = int(input())
            total_methods = len(payment_methods) 
            if payment_choice > total_methods: 
                print("Por favor escolha uma opção válida.")
                continue
            elif payment_choice < 1: 
                print("Por favor escolha uma opção válida.")
                continue
            selected_method = payment_methods[payment_choice -1] 
        except ValueError: 
            print("Por favor escolha uma opção válida.")
            continue
        break

    # registro no banco, execute é responsável por fazer os comandos SQL
    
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
        except sqlite3.OperationalError as insert_error: # captura de erro caso o banco tenha mudanças que não foram salvas pelo commit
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
        except sqlite3.IntegrityError as check_error: # erro caso algum valor como o amount seja nul, no caso, < 0
            sql_connection.rollback()
            print("Os valores informados não são válidos.")
            print("Erro:", check_error)
            break


    # loop de novo registro
    new_transaction = input("Deseja fazer um novo registro?\n").upper() # pergunta de um novo registro
    
    while new_transaction != "S" and new_transaction != "N": # loop pra verificação de novo registro
        new_transaction = input("Por favor escolha uma opção válida.\n").upper()
    if new_transaction == "S": # if pra voltar
        continue
    elif new_transaction == "N": # elseif pra terminar
         break

    # salva o conteúdo para não ser perdido

try:
    sql_cursor.execute("SELECT * FROM transactions ORDER BY id ASC")
    saved_transactions = sql_cursor.fetchall()
except sqlite3.Error as query_error:
    print("Não foi possível recuperar as transações.")
    print("Erro:", query_error)
else: # caso não entre no except
    for current_transaction in saved_transactions: # percorre os registros recuperados do sqlite e exibe depois
        display_amount = Decimal(current_transaction[2])/100
        display_date = datetime.datetime.strptime(current_transaction[5], "%Y-%m-%d")
        display_date = datetime.datetime.strftime(display_date, "%d/%m/%Y")
        print(current_transaction[1], f"{display_amount:.2f}", current_transaction[3], current_transaction[4].capitalize(), display_date, current_transaction[6]) # traz o indice da tables do SQL
finally: # ocorre mesmo quando há um except
    sql_cursor.close() # fecha o cursor
    sql_connection.close() # fecha a conexão com o database
    print("Conexão encerrada")



from decimal import Decimal, InvalidOperation
import datetime
from constants import PAYMENT_METHODS, INCOME_CATEGORIES, EXPENSE_CATEGORIES

# função da seleção de opções

def select_option(options, message):
    print(message)
    for index, option in enumerate(options, start=1): # esse for com o index e option traz a lista enumerada, o enumerate faz isso, o start faz ela aparecer do número 1 e não 0
        print(index, option)
    while True: # repete a seleção de opções
        try: # try pra pegar erros no input das categorias
            option_choice = int(input())
            total_options = len(options) # o len retorna a quantidade de elementos da lista, no caso 6, a variável é atribuída com o valor (6)
            if option_choice > total_options: # caso digite um valor maior que o total da lista
                print("Por favor escolha uma opção válida")
                continue
            elif option_choice < 1: # caso digite valor menor que 1 na lista
                print("Por favor escolha uma opção válida")
                continue
            selected_option = options[option_choice -1] # converte a numeração apresentada ao usuário para o índice correspondente
            return selected_option # quebra o loop, encerra a função e retorna a opção selecionada
        except ValueError: # retorno caso pegue o erro
            print("Por favor escolha uma opção válida")
            continue

# função do valor do registro
    
def get_transaction_amount(message = "Digite o valor da transação: "):
    while True: # while para detectar se o valor é válido
        try:
            amount = (input(message)) # recebe o input do usuário como string e armazena em amount
            if amount == "":
                print("Por favor digite um valor.")
                continue # repetição do loop caso o valor seja uma string vazia
            amount = Decimal(amount) # momento em que acontece a conversão do valor utilizando o tipo Decimal
            if not amount.is_finite(): # verificação se não é um número infinito
                print("Por favor digite um valor válido.")
                continue
            if amount > Decimal("92233720368547758.07"):
                print("Valor máximo excedido.")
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
            print("Por favor, digite um valor válido.") # mensagem que aparece caso a conversão do decimal falhe
    amount_cents = int(amount * 100) # conversão de decimal para int, necessário para armazenamento no sql pois a coluna é INTEGER
    return amount_cents

# função da captura e conversão de data

def get_transaction_date(message="Digite uma data: "):
    while True: 
        try:
            date = input(message)
            convert_date = datetime.datetime.strptime(date, "%d/%m/%Y") # converte o valor do input de string em datetime, corrige para o valor de data correto
            date = convert_date
            break
        except ValueError:
            print("Por favor, insira uma data válida.")
            continue
    date_iso = date.date().isoformat() # armazena a data em forma iso 8601, melhor para organização das tables no sql
    return date_iso

# função de seleção do período de datas

def get_date_range():
    while True:
        start_date = get_transaction_date("Selecione a data inicial: ")
        end_date = get_transaction_date("Selecione a data final: ")
        if start_date > end_date:
            print("Por favor, selecione um período válido.")
            continue
        return start_date, end_date

# função de seleção mensal

def get_report_month():
    while True:
        try:
            month = int(input("Selecione o mês desejado: "))
            if month < 1 or month > 12:
                print("Por favor, selecione um mês válido")
                continue
            return month
        except ValueError:
            print("Por favor, selecione um mês válido.")

# função de seleção anual

def get_report_year():
    while True:
        try:
            year = int(input("Selecione o ano desejado: "))
            if year < 1 or year > 9999:
                print("Por favor, selecione um ano válido.")
                continue
            return year
        except ValueError:
            print("Por favor, selecione um ano válido.")

# função da descrição

def get_transaction_description():
    description = input("Digite a descrição da transação: ").strip() # recebe a descrição e armazena em description
    while description == "": # while para detectar se a descrição está vazia
        description = input("Por favor digite uma descrição válida.\n").strip()  # solicita uma nova descrição caso vazia e atualiza o valor de description
    return description

# função do tipo de registro

def get_transaction_type():
    transaction_type = input("Seu registro é uma Receita ou uma Despesa? ").upper()
    while transaction_type != "RECEITA" and transaction_type != "DESPESA":
        print("Por favor escolha uma opção válida.\n")
        transaction_type = input("Seu registro é uma Receita ou uma Despesa?\n").upper()
    return transaction_type

# função do input no main menu

def get_menu_option():
    while True:
        try:
            mainoption = input("Por favor, selecione uma opção:")
            mainoption = int(mainoption)
            if 1 <= mainoption <= 7:
                return mainoption
            else:
                print("Por favor, selecione uma opção válida")
        except ValueError:
            print("Por favor, selecione uma opção válida.")

# função do input pra selecionar o ID

def get_transaction_id(message = "Por favor, selecione o ID da transação."):
    while True:
        try:
            id_option = input(message)
            id_option = int(id_option)
            if  1 <= id_option <= 9223372036854775807:
                return id_option
            else:
                print("Por favor, selecione uma opção válida.")
        except ValueError:
            print("Por favor, selecione uma opção válida.")

# função de confirmação do delete

def confirm_action(message):
    while True:
        answer = input(message).strip().upper()
        if answer == "S":
            return True
        elif answer == "N":
            return False
        else:
            print("Por favor, selecione uma opção válida.")

# validação do termo de pesquisa

def get_search_term():
    search_term = input("Digite a descrição: ").strip()
    while search_term == "":
        search_term = input("Por favor, digite a descrição que deseja pesquisar.").strip()
    return search_term

# input do filtro escolhido

def get_filter_value(field):
    if field == "type":
        return get_transaction_type()
    elif field == "payment_method":
        return select_option(PAYMENT_METHODS, "Escolha o método de pagamento:")
    elif field == "category":
        all_categories = INCOME_CATEGORIES + EXPENSE_CATEGORIES
        combined_categories = list(dict.fromkeys(all_categories))
        return select_option(combined_categories, "Escolha a categoria: ")

# input do filtro com valor mínimo e máximo

def get_amount_range():
    while True:
        min_amount = get_transaction_amount("Digite o valor mínimo: ")
        max_amount = get_transaction_amount("Digite o valor máximo: ")
        if min_amount > max_amount:
            print("Por favor, selecione um valor válido.")
            continue
        return min_amount, max_amount
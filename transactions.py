from database import insert_transaction
from input_handlers import select_option, get_transaction_amount, get_transaction_description, get_transaction_date, get_transaction_type
from constants import INCOME_CATEGORIES, EXPENSE_CATEGORIES, PAYMENT_METHODS

    # processo de cadastro

def register_transaction(sql_connection, sql_cursor):
    transaction_type = get_transaction_type()
    if transaction_type == "RECEITA":
        selected_category = select_option(INCOME_CATEGORIES, "Escolha uma categoria:")
    elif transaction_type == "DESPESA":
        selected_category = select_option(EXPENSE_CATEGORIES, "Escolha uma categoria:")

    # informa a descrição da transação

    description = get_transaction_description()

    # informa o valor monetário

    amount_cents = get_transaction_amount()

    # informa uma data

    date_iso = get_transaction_date()

    # informa um método de pagamento

    selected_method = select_option(PAYMENT_METHODS, "Por favor, selecione o método de pagamento.")
    insert_transaction(sql_connection, sql_cursor, description, amount_cents, selected_category, transaction_type, date_iso, selected_method)

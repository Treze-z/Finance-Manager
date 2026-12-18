from database import insert_transaction, get_transaction_by_id, update_transaction_field, update_transaction_type, delete_transaction
from input_handlers import select_option, get_transaction_amount, get_transaction_description, get_transaction_date, get_transaction_type, get_transaction_id, confirm_action
from constants import INCOME_CATEGORIES, EXPENSE_CATEGORIES, PAYMENT_METHODS, EDIT_OPTIONS
from display import display_saved_transactions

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

# edição da transação selecionada

def edit_transaction(sql_connection, sql_cursor):
    display_saved_transactions(sql_cursor)
    selected_id = get_transaction_id()
    found_transaction = get_transaction_by_id(sql_cursor, selected_id)
    if found_transaction is None:
        print("Não foi possível recuperar o registro")
        return
    selected_edit = select_option(EDIT_OPTIONS, "Selecione a opção desejada: ")
    if selected_edit == "Descrição":
        new_value = get_transaction_description()
        field = "description"
    elif selected_edit == "Valor":
        new_value = get_transaction_amount()
        field = "amount"
    elif selected_edit == "Categoria":
        if found_transaction[4] == "RECEITA":
            new_value = select_option(INCOME_CATEGORIES, "Escolha uma nova categoria: ")
            field = "category"
        elif found_transaction[4] == "DESPESA":
            new_value = select_option(EXPENSE_CATEGORIES, "Escolha uma nova categoria: ")
            field = "category"
    elif selected_edit == "Tipo de transação":
        new_type = get_transaction_type()
        if new_type == found_transaction[4]:
            print("O tipo da transação já está selecionado.")
        else:
            if new_type == "RECEITA":
                new_category = select_option(INCOME_CATEGORIES, "Escolha uma nova categoria: ")
            elif new_type == "DESPESA":
                new_category = select_option(EXPENSE_CATEGORIES, "Escolha uma nova categoria: ")
            success = update_transaction_type(sql_connection, sql_cursor, selected_id, new_type, new_category)
            if success:
                print("Tipo e categoria atualizados com sucesso!")
        return
    elif selected_edit == "Data": 
        new_value = get_transaction_date()
        field = "date"
    elif selected_edit == "Método de pagamento":
        new_value = select_option(PAYMENT_METHODS, "Escolha um novo método de pagamento: ")
        field = "payment_method"
    elif selected_edit == "Cancelar edição":
        return 
    success = update_transaction_field(sql_connection, sql_cursor, selected_id, field, new_value)
    if success: 
        print("Edição salva com sucesso!")

# controla o fluxo de exclusão

def remove_transaction(sql_connection, sql_cursor):
    display_saved_transactions(sql_cursor)
    selected_id = get_transaction_id()
    found_transaction = get_transaction_by_id(sql_cursor, selected_id)
    if found_transaction is None:
        print("Não foi possível recuperar o registro")
        return
    confirmation = confirm_action("Deseja realmente excluir esta transação? (S/N)")
    if not confirmation:
        print("Operação cancelada.")
        return
    success = delete_transaction(sql_connection, sql_cursor, selected_id)
    if success:
        print("Transação removida com sucesso!")
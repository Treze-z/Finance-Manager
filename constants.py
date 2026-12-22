from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "Database"
DATABASE_PATH = DATABASE_DIR / "finance_manager.db"
EXPORTS_DIR = BASE_DIR / "Exports"
BACKUPS_DIR = BASE_DIR / "Backups"

EXPORT_BACKUP_OPTIONS = [
    "Exportar todas as transações",
    "Exportar transações por período",
    "Criar backup do banco de dados",
    "Voltar ao menu principal"
]

CSV_HEADERS = [
    "ID",
    "Descrição",
    "Valor",
    "Categoria",
    "Tipo",
    "Data",
    "Método de pagamento"
]

INCOME_CATEGORIES = [
    "Salário",
    "Freelance",
    "Investimentos",
    "Vendas",
    "Cashback",
    "Outros"
]

EXPENSE_CATEGORIES = [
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

PAYMENT_METHODS = [
    "Dinheiro",
    "Pix",
    "Cartão de débito",
    "Cartão de crédito",
    "Transferência bancária",
    "Outros"
]

EDIT_OPTIONS = [
    "Descrição",
    "Valor",
    "Categoria",
    "Tipo de transação",
    "Data",
    "Método de pagamento",
    "Cancelar edição"
]

REPORT_OPTIONS = [
    "Resumo geral",
    "Relatório mensal",
    "Relatório anual",
    "Relatório por categoria",
    "Período personalizado",
    "Comparação entre períodos",
    "Voltar ao menu principal"
]

SEARCH_OPTIONS = [
    "Filtrar por descrição",
    "Filtrar por tipo",
    "Filtrar por categoria",
    "Filtrar por método de pagamento",
    "Filtrar por período",
    "Filtrar por intervalo de valores",
    "Executar pesquisa",
    "Limpar filtros",
    "Voltar ao menu principal"
]

BUDGET_OPTIONS = [
    "Cadastrar orçamento",
    "Consultar orçamentos",
    "Editar orçamento",
    "Excluir orçamento",
    "Acompanhamento de orçamentos",
    "Voltar ao menu principal"
]
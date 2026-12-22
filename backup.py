import sqlite3
from datetime import datetime
from constants import BACKUPS_DIR

# backup do banco de dados

def create_database_backup(sql_connection):
    try:
        BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        file_name = f"finance_manager_backup_{timestamp}.db"
        backup_path = BACKUPS_DIR / file_name
        backup_path.touch(exist_ok=False)
    except FileExistsError:
        print("Já existe um arquivo ou diretório com este nome.")
        return None
    except PermissionError:
        print("Sem permissão para criar este arquivo.")
        return None
    except OSError as backup_error:
        print("Ocorreu um erro ao preparar o backup")
        print("Erro:", backup_error)
        return None
    try:
        backup_connection = sqlite3.connect(backup_path)
        try:    
            sql_connection.backup(backup_connection)
        finally:
            backup_connection.close()
    except sqlite3.Error as backup_error:
        print("Não foi possível realizar o backup")
        print("Erro:", backup_error)
        try:
            backup_path.unlink(missing_ok=True)
        except OSError as cleanup_error:
            print("Não foi possível remover o arquivo de backup incompleto.")
            print(f"Caminho: {backup_path}, Erro: {cleanup_error}")
        return None
    return backup_path
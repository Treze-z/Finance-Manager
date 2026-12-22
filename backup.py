import sqlite3
from datetime import datetime
from constants import BACKUPS_DIR

# backup do banco de dados

def create_database_backup(sql_connection):
    BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    file_name = f"finance_manager_backup_{timestamp}.db"
    backup_path = BACKUPS_DIR / file_name
    backup_path.touch(exist_ok=False)
    backup_connection = sqlite3.connect(backup_path)
    try:    
        sql_connection.backup(backup_connection)
    finally:
        backup_connection.close()
    return backup_path
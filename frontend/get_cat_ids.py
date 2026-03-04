
import mysql.connector
import os
import sys
from dotenv import load_dotenv

backend_path = r'c:\Users\HP\ecomart\backend'
sys.path.append(backend_path)

load_dotenv(dotenv_path=os.path.join(backend_path, '.env'))

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', ''),
        database=os.getenv('DB_NAME', 'ecomart')
    )

def check_ids():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT category_id, category_name FROM tbl_category")
        categories = cursor.fetchall()
        print("--- CATEGORY MAPPING ---")
        for cat in categories:
            print(f"'{cat['category_name']}': {cat['category_id']}")
        conn.close()
    except Exception as e:
        print(e)

if __name__ == '__main__':
    check_ids()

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
        password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
        database=os.getenv('DB_NAME', 'ecomart')
    )

def fix_customer_name():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        print("--- Updating Customer Name ---")
        cursor.execute("UPDATE tbl_customer SET cust_fname = 'Ann', cust_lname = 'Eldho' WHERE cust_fname = 'Anne' AND cust_lname = 'Ldh'")
        affected = cursor.rowcount
        conn.commit()
        print(f"Updated {affected} record(s).")
        
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    fix_customer_name()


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

def list_users():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        print("--- All Users in tbl_login ---")
        cursor.execute("SELECT * FROM tbl_login")
        users = cursor.fetchall()
        for u in users:
            print(f"ID: {u['login_id']} | Email: {u['email']} | Type: {u['logintype']}")
            
        print("\n--- Staff Details ---")
        cursor.execute("SELECT * FROM tbl_staff")
        staff = cursor.fetchall()
        for s in staff:
             print(f"Login ID: {s['login_id']} | Name: {s['f_name']} {s['l_name']}")

        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    list_users()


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

def check_user():
    email = "amrafathimarazk@gmail.com"
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        print(f"--- Checking User: {email} ---")
        cursor.execute("SELECT * FROM tbl_login WHERE email = %s", (email,))
        user = cursor.fetchone()
        
        if user:
            print(f"Login ID: {user['login_id']}")
            print(f"Login Type: {user['logintype']}")
            print(f"Password: {user['password']}")
            
            if user['logintype'] == 'customer':
                cursor.execute("SELECT * FROM tbl_customer WHERE login_id = %s", (user['login_id'],))
                cust = cursor.fetchone()
                print("Customer Details:", cust)
            elif user['logintype'] == 'staff':
                cursor.execute("SELECT * FROM tbl_staff WHERE login_id = %s", (user['login_id'],))
                staff = cursor.fetchone()
                print("Staff Details:", staff)
        else:
            print("User not found in tbl_login.")

        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    check_user()

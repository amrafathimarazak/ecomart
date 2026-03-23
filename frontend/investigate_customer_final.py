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

def investigate_customer():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        print("--- Searching for Ann Eldho / Anne Ldh ---")
        cursor.execute("SELECT customer_id, cust_fname, cust_lname FROM tbl_customer WHERE cust_fname LIKE 'Ann%'")
        customers = cursor.fetchall()
        for c in customers:
            print(f"ID: {c['customer_id']}, Name: {c['cust_fname']} {c['cust_lname']}")
            
        print("\n--- Orders for these customers ---")
        cursor.execute("""
            SELECT cm.cart_id, c.cust_fname, c.cust_lname 
            FROM tbl_cartmaster cm 
            JOIN tbl_customer c ON cm.customer_id = c.customer_id 
            WHERE c.cust_fname LIKE 'Ann%'
        """)
        orders = cursor.fetchall()
        for o in orders:
            print(f"Cart ID: {o['cart_id']}, Name in Order: {o['cust_fname']} {o['cust_lname']}")

        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    investigate_customer()

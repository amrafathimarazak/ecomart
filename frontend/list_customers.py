import mysql.connector
from db import get_db_connection

try:
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM tbl_customer")
    customers = cursor.fetchall()
    
    print(f"Total Customers in DB: {len(customers)}")
    for c in customers:
        print(f"ID: {c['customer_id']}, Name: {c['cust_fname']} {c['cust_lname']}, Email: {c['cust_mail']}")
        
    conn.close()
except Exception as e:
    print(e)

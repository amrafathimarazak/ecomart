import pymysql
import os

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

try:
    conn = pymysql.connect(**db_config)
    cursor = conn.cursor()
    
    # 1. Increase Address Limit
    print("Altering tbl_customer: cust_address -> VARCHAR(255)")
    try:
        cursor.execute("ALTER TABLE tbl_customer MODIFY COLUMN cust_address VARCHAR(255)")
        print("Success.")
    except Exception as e:
        print(f"Error altering address: {e}")

    # 2. Increase Email Limit (just in case)
    print("Altering tbl_customer: cust_mail -> VARCHAR(100)")
    try:
        cursor.execute("ALTER TABLE tbl_customer MODIFY COLUMN cust_mail VARCHAR(100)")
        print("Success.")
    except Exception as e:
        print(f"Error altering mail: {e}")

    conn.commit()
    conn.close()
    print("Database schema updated successfully.")

except Exception as e:
    print(f"Connection Error: {e}")

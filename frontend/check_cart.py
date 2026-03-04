import pymysql
import os
import sys

# Hardcoding credentials to avoid dotenv dependency issues in this temp script
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

try:
    conn = pymysql.connect(**db_config)
    cursor = conn.cursor()
    
    tables = ['tbl_cartmaster', 'tbl_cartchild', 'tbl_cart_child', 'tblcartchild', 'tbl_payment', 'tbl_card']
    
    for t in tables:
        print(f"--- {t} ---")
        try:
            cursor.execute(f"DESCRIBE {t}")
            for col in cursor.fetchall():
                print(f"{col[0]} ({col[1]})")
        except Exception as e:
            print(f"Error: {e}")
            
    conn.close()
except Exception as e:
    print(f"Connection Error: {e}")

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
    
    print("--- tbl_courier ---")
    try:
        cursor.execute("DESCRIBE tbl_courier")
        for col in cursor.fetchall():
            print(f"{col[0]} ({col[1]})")
    except Exception as e:
        print(f"Error: {e}")

    conn.close()
except Exception as e:
    print(f"Connection Error: {e}")

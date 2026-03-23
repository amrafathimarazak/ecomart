import mysql.connector
from config import db_config

def inspect_sales_data():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        print("--- Table: tbl_cartmaster Schema ---")
        cursor.execute("DESCRIBE tbl_cartmaster")
        for row in cursor.fetchall():
            print(row)
            
        print("\n--- 'Delivered' Orders Count ---")
        cursor.execute("SELECT COUNT(*) as count FROM tbl_cartmaster WHERE status = 'Delivered'")
        print(cursor.fetchone())
        
        print("\n--- SUM(totalamount) for 'Delivered' Orders ---")
        cursor.execute("SELECT SUM(totalamount) as total FROM tbl_cartmaster WHERE status = 'Delivered'")
        print(cursor.fetchone())
        
        print("\n--- Sample data from tbl_cartmaster ---")
        cursor.execute("SELECT * FROM tbl_cartmaster LIMIT 5")
        for row in cursor.fetchall():
            print(row)
            
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect_sales_data()

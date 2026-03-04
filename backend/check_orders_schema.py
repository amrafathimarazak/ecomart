
import pymysql
import os
from dotenv import load_dotenv

load_dotenv('.env')

def check_schema():
    try:
        connection = pymysql.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart'),
            cursorclass=pymysql.cursors.DictCursor
        )
        
        with connection.cursor() as cursor:
            print("--- tbl_cartmaster ---")
            cursor.execute("DESCRIBE tbl_cartmaster;")
            for col in cursor.fetchall():
                print(col)
                
            print("\n--- tbl_order_master (if exists) ---")
            try:
                cursor.execute("DESCRIBE tbl_order_master;")
                for col in cursor.fetchall():
                    print(col)
            except:
                print("tbl_order_master does not exist")
            
        connection.close()

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_schema()

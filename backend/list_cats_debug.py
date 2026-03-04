import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

def list_cats():
    try:
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        cursor = conn.cursor()
        print("Categories:")
        cursor.execute("SELECT * FROM tbl_category")
        for row in cursor.fetchall():
            print(row)
            
        print("\nSubcategories:")
        cursor.execute("SELECT * FROM tbl_subcategory")
        for row in cursor.fetchall():
            print(row)
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    list_cats()

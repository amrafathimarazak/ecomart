import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

def inspect_cat():
    try:
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        cursor = conn.cursor()
        cursor.execute("DESCRIBE tbl_category")
        for row in cursor.fetchall():
            print(row)
        conn.close()
    except Exception as e:
        print(e)

if __name__ == "__main__":
    inspect_cat()

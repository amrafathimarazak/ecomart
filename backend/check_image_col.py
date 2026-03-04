
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

def check_col():
    try:
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        cursor = conn.cursor()
        cursor.execute("SELECT COLUMN_NAME, DATA_TYPE, CHARACTER_MAXIMUM_LENGTH FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = 'ecomart' AND TABLE_NAME = 'tbl_item' AND COLUMN_NAME = 'item_image'")
        row = cursor.fetchone()
        print(f"Column Info: {row}")
        conn.close()
    except Exception as e:
        print(e)

if __name__ == "__main__":
    check_col()

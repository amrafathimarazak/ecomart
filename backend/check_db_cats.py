import mysql.connector
import os
from dotenv import load_dotenv

backend_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(backend_dir, '.env'))

def check_db():
    conn = mysql.connector.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
        database=os.getenv('DB_NAME', 'ecomart')
    )
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tbl_product_categories WHERE item_id = 37")
    rows = cursor.fetchall()
    print("tbl_product_categories for ID 37:")
    for r in rows:
        print(r)
    conn.close()

if __name__ == "__main__":
    check_db()

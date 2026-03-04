import mysql.connector
import os
from dotenv import load_dotenv

backend_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(backend_dir, '.env'))

def check_cats():
    conn = mysql.connector.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
        database=os.getenv('DB_NAME', 'ecomart')
    )
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT category_id, category_name FROM tbl_category")
    rows = cursor.fetchall()
    print("Categories:")
    for r in rows:
        print(f"{r['category_id']}: {r['category_name']}")
    conn.close()

if __name__ == "__main__":
    check_cats()

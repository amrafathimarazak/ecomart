
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv('c:/Users/HP/ecomart/backend/.env')

try:
    conn = mysql.connector.connect(
        host=os.getenv('DB_HOST'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        database=os.getenv('DB_NAME')
    )
    cursor = conn.cursor()

    cursor.execute("SELECT category_id, category_name FROM tbl_category")
    cats = cursor.fetchall()
    print("Current Categories:")
    for c in cats:
        print(c)

except Exception as e:
    print(f"Error: {e}")
finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()

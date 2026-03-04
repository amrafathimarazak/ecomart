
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

    cats_to_check = ['Biodegradable', 'Cleaning']
    
    for cat_name in cats_to_check:
        cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = %s", (cat_name,))
        result = cursor.fetchone()
        
        if not result:
            print(f"Adding missing category: {cat_name}")
            cursor.execute("INSERT INTO tbl_category (category_name) VALUES (%s)", (cat_name,))
            conn.commit()
        else:
            print(f"Category exists: {cat_name} (ID: {result[0]})")

except Exception as e:
    print(f"Error: {e}")
finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()

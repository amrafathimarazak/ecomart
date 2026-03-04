
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

def verify():
    try:
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM tbl_item WHERE item_name LIKE '%Bamboo%' ORDER BY item_id DESC LIMIT 1")
        item = cursor.fetchone()
        if item:
            print(f"Verified Product: {item['item_name']}")
            print(f"Category ID: {item['category_id']}")
            print(f"Subcategory ID: {item['subcategory_id']}")
            print(f"Image: {item['item_image']}")
            print(f"Price: {item['item_price']}")
        else:
            print("Product not found.")
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    verify()

import mysql.connector
import os
from dotenv import load_dotenv

backend_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(backend_dir, '.env'))

def inspect_product():
    try:
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT item_id, item_name, item_image, category_id FROM tbl_item WHERE item_name LIKE '%Bamboo%'")
        products = cursor.fetchall()
        print("\n--- Products in DB ---")
        for p in products:
            print(p)

        print("\n--- Files in Uploads Dir ---")
        uploads_dir = os.path.join(backend_dir, 'static', 'uploads', 'products')
        if os.path.exists(uploads_dir):
            for f in os.listdir(uploads_dir):
                print(f)
        else:
            print("Uploads dir not found")
            
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect_product()

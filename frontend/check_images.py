import mysql.connector
import os
from dotenv import load_dotenv

# Load env from backend relative path
backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../backend')
load_dotenv(os.path.join(backend_dir, '.env'))

def check_images():
    try:
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        cursor = conn.cursor(dictionary=True)
        
        print("\n--- tbl_product_images Schema ---")
        cursor.execute("DESCRIBE tbl_product_images")
        for row in cursor.fetchall():
            print(row)

        print("\n--- Images for Bamboo Toothbrush (ID 37) ---")
        cursor.execute("SELECT * FROM tbl_product_images WHERE item_id = 37")
        images = cursor.fetchall()
        for img in images:
            print(img)
            
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_images()

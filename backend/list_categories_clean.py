import mysql.connector
import os
from dotenv import load_dotenv

# Load env from backend directory
backend_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(backend_dir, '.env'))

def list_data():
    try:
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        cursor = conn.cursor(dictionary=True)
        
        print("\n--- Categories ---")
        cursor.execute("SELECT category_id, category_name FROM tbl_category")
        for row in cursor.fetchall():
            print(f"ID: {row['category_id']} - {row['category_name']}")

        print("\n--- Checking Image File ---")
        image_path = os.path.join(backend_dir, 'static', 'uploads', 'products', 'bamboo_toothbrush_4pack.jpg')
        if os.path.exists(image_path):
            print(f"Image found at: {image_path}")
        else:
            print(f"Image NOT found at: {image_path}")
            
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    list_data()


import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

def check_subcategories():
    try:
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        cursor = conn.cursor(dictionary=True)
        
        # Get Home & Kitchen ID
        cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = 'Home & Kitchen'")
        cat = cursor.fetchone()
        
        if cat:
            cat_id = cat['category_id']
            print(f"Home & Kitchen ID: {cat_id}")
            
            cursor.execute("SELECT * FROM tbl_subcategory WHERE category_id = %s", (cat_id,))
            subcats = cursor.fetchall()
            print("Subcategories:")
            for s in subcats:
                print(f"- {s['subcategory_name']} (ID: {s['subcategory_id']})")
        else:
            print("Category 'Home & Kitchen' not found.")
            
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_subcategories()

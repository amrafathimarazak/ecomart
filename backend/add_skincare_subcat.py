import mysql.connector
import os
from dotenv import load_dotenv

backend_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(backend_dir, '.env'))

def add_subcategory():
    conn = None
    try:
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        cursor = conn.cursor()
        
        # organic beauty id is 2
        cat_id = 2
        sub_name = "Skincare"
        
        # Check if exists
        cursor.execute("SELECT * FROM tbl_subcategory WHERE category_id = %s AND subcategory_name = %s", (cat_id, sub_name))
        existing = cursor.fetchone()
        
        if existing:
            print(f"Subcategory '{sub_name}' already exists for Category ID {cat_id}.")
        else:
            cursor.execute("INSERT INTO tbl_subcategory (category_id, subcategory_name) VALUES (%s, %s)", (cat_id, sub_name))
            conn.commit()
            print(f"Successfully added '{sub_name}' to Category ID {cat_id} (Organic Beauty).")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    add_subcategory()

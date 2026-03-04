import mysql.connector
import os
from dotenv import load_dotenv

backend_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(backend_dir, '.env'))

def remove_category(cat_id):
    conn = None
    try:
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        cursor = conn.cursor()
        
        # 1. Delete Subcategories first (FK constraint usually)
        cursor.execute("DELETE FROM tbl_subcategory WHERE category_id = %s", (cat_id,))
        deleted_subs = cursor.rowcount
        print(f"Deleted {deleted_subs} subcategories.")
        
        # 2. Delete from tbl_product_categories (Just in case, though check said 0)
        cursor.execute("DELETE FROM tbl_product_categories WHERE category_id = %s", (cat_id,))
        
        # 3. Delete Category
        cursor.execute("DELETE FROM tbl_category WHERE category_id = %s", (cat_id,))
        if cursor.rowcount > 0:
            print(f"Successfully deleted Category ID {cat_id}.")
            conn.commit()
        else:
            print(f"Category ID {cat_id} not found or could not be deleted.")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    remove_category(43)

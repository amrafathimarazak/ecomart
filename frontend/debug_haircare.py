
import mysql.connector
import os
import sys
from dotenv import load_dotenv

# Add backend to sys.path if needed, or just point to .env
backend_path = r'c:\Users\HP\ecomart\backend'
sys.path.append(backend_path)

load_dotenv(dotenv_path=os.path.join(backend_path, '.env'))

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', ''),
        database=os.getenv('DB_NAME', 'ecomart')
    )

def check_data():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        print("--- Categories ---")
        cursor.execute("SELECT * FROM tbl_category") # Note: Table name might be tbl_category based on app.py
        categories = cursor.fetchall()
        haircare_id = None
        for cat in categories:
            print(f"ID: {cat['category_id']}, Name: {cat['category_name']}")
            if 'hair' in cat['category_name'].lower():
                haircare_id = cat['category_id']

        if haircare_id:
            print(f"\n--- Products in Haircare (ID: {haircare_id}) ---")
            
            # Check tbl_item directly if category_id is stored there
            cursor.execute("SELECT * FROM tbl_item WHERE category_id = %s", (haircare_id,))
            products_direct = cursor.fetchall()
            print(f"Found {len(products_direct)} products with direct category_id assignment:")
            for p in products_direct:
                print(f"ID: {p['item_id']}, Name: {p['item_name']}")

            # Check tbl_product_categories for multi-category
            cursor.execute("""
                SELECT i.item_id, i.item_name 
                FROM tbl_item i 
                JOIN tbl_product_categories pc ON i.item_id = pc.item_id 
                WHERE pc.category_id = %s
            """, (haircare_id,))
            products_multi = cursor.fetchall()
            print(f"\nFound {len(products_multi)} products via tbl_product_categories:")
            for p in products_multi:
                print(f"ID: {p['item_id']}, Name: {p['item_name']}")

        else:
            print("\n'Haircare' category not found.")

        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    check_data()

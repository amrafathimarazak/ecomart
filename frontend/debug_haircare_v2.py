
import mysql.connector
import os
import sys
from dotenv import load_dotenv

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

        print("\n--- Listing All Categories ---")
        cursor.execute("SELECT category_id, category_name FROM tbl_category")
        categories = cursor.fetchall()
        
        haircare_id = None
        for cat in categories:
            # Clean string to avoid terminal issues
            name = str(cat['category_name']).strip()
            print(f"ID: {cat['category_id']} | Name: '{name}'")
            
            if 'hair' in name.lower():
                haircare_id = cat['category_id']

        print("\n--- Search Result ---")
        if haircare_id:
            print(f"Found Haircare Category ID: {haircare_id}")
            
            # Check products
            print(f"\n--- Checking Products for Category ID {haircare_id} ---")
            
            # Check tbl_item direct assignment
            cursor.execute("SELECT item_id, item_name, category_id FROM tbl_item WHERE category_id = %s", (haircare_id,))
            direct_products = cursor.fetchall()
            print(f"Direct text match products: {len(direct_products)}")
            for p in direct_products:
                print(f" - [Direct] ID: {p['item_id']}, Name: {p['item_name']}")
            
            # Check tbl_product_categories
            cursor.execute("""
                SELECT i.item_id, i.item_name 
                FROM tbl_item i 
                JOIN tbl_product_categories pc ON i.item_id = pc.item_id 
                WHERE pc.category_id = %s
            """, (haircare_id,))
            multi_products = cursor.fetchall()
            print(f"Multi-category match products: {len(multi_products)}")
            for p in multi_products:
                print(f" - [Multi]  ID: {p['item_id']}, Name: {p['item_name']}")
                
        else:
            print("No category found containing 'hair' (case insensitive).")

        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    check_data()

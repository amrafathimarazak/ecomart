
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

def manage_categories():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        # 1. List existing categories to debug "Hair Care"
        print("--- EXISTING CATEGORIES ---")
        cursor.execute("SELECT * FROM tbl_category")
        categories = cursor.fetchall()
        
        hair_care_id = None
        kids_id = None

        for cat in categories:
            print(f"ID: {cat['category_id']}, Name: {cat['category_name']}")
            name_lower = cat['category_name'].lower().strip()
            if 'hair' in name_lower:
                hair_care_id = cat['category_id']
            if 'kids' in name_lower:
                kids_id = cat['category_id']

        # 2. Add "Kids" category if missing
        if not kids_id:
            print("\n--- ADDING 'Kids' CATEGORY ---")
            cursor.execute("INSERT INTO tbl_category (category_name) VALUES ('Kids')")
            kids_id = cursor.lastrowid
            conn.commit()
            print(f"Added 'Kids' category with ID: {kids_id}")
        else:
            print(f"\n'Kids' category already exists (ID: {kids_id})")

        # 3. Add Subcategories for Kids
        subcats_to_add = ['toys', 'soft toys', 'kidscare']
        
        # Check existing subcats
        cursor.execute("SELECT * FROM tbl_subcategory WHERE category_id = %s", (kids_id,))
        existing_subcats = [row['subcategory_name'].lower() for row in cursor.fetchall()]
        
        print(f"\n--- MANAGING SUBCATEGORIES FOR KIDS (ID: {kids_id}) ---")
        for sub in subcats_to_add:
            if sub.lower() not in existing_subcats:
                cursor.execute("INSERT INTO tbl_subcategory (subcategory_name, category_id) VALUES (%s, %s)", (sub, kids_id))
                print(f"Added subcategory: {sub}")
            else:
                print(f"Subcategory already exists: {sub}")
        conn.commit()

        # 4. Check products in Hair Care
        if hair_care_id:
            print(f"\n--- CHECKING HAIR CARE PRODUCTS (ID: {hair_care_id}) ---")
            cursor.execute("SELECT item_id, item_name, category_id FROM tbl_item WHERE category_id = %s", (hair_care_id,))
            products = cursor.fetchall()
            if products:
                for p in products:
                    print(f"ID: {p['item_id']}, Name: {p['item_name']}")
            else:
                print("No products found directly linked to Hair Care.")
                
            cursor.execute("""
                SELECT i.item_id, i.item_name 
                FROM tbl_item i 
                JOIN tbl_product_categories pc ON i.item_id = pc.item_id 
                WHERE pc.category_id = %s
            """, (hair_care_id,))
            multi_products = cursor.fetchall()
            print(f"Multi-category products: {len(multi_products)}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    manage_categories()

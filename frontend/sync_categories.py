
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

def sync_categories():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        # Target Categories from user request
        target_categories = [
            "Personal Care", 
            "Home & Kitchen", 
            "Cleaning", 
            "Hair Care", 
            "Clean Beauty", 
            "Kids", 
            "Zero Waste"
        ]

        print("--- SYNCING CATEGORIES ---")
        
        # 1. Fetch existing
        cursor.execute("SELECT * FROM tbl_category")
        existing_cats = cursor.fetchall()
        existing_names = {cat['category_name'].lower(): cat['category_id'] for cat in existing_cats}
        
        print(f"Existing categories count: {len(existing_names)}")

        # 2. Add Missing Categories
        for cat_name in target_categories:
            if cat_name.lower() not in existing_names:
                print(f"Adding category: {cat_name}")
                # Removed item_count, added description
                cursor.execute(
                    "INSERT INTO tbl_category (category_name, description) VALUES (%s, %s)", 
                    (cat_name, f"Products for {cat_name}")
                )
                conn.commit()
                # Update map
                existing_names[cat_name.lower()] = cursor.lastrowid
            else:
                print(f"Category exists: {cat_name} (ID: {existing_names[cat_name.lower()]})")

        # 3. Add Subcategories for Kids
        kids_id = existing_names.get('kids')
        if kids_id:
            subcats_to_add = ['toys', 'soft toys', 'kidscare']
            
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
        
        # 4. Debug Hair Care Products specifically
        hair_care_id = existing_names.get('hair care')
        if hair_care_id:
            print(f"\n--- DEBUG HAIR CARE (ID: {hair_care_id}) ---")
            cursor.execute("SELECT count(*) as count FROM tbl_item WHERE category_id = %s", (hair_care_id,))
            count = cursor.fetchone()['count']
            print(f"Products with Primary Category 'Hair Care': {count}")
            
            cursor.execute("""
                SELECT count(*) as count 
                FROM tbl_product_categories 
                WHERE category_id = %s
            """, (hair_care_id,))
            count_multi = cursor.fetchone()['count']
            print(f"Products with Additional Category 'Hair Care': {count_multi}")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()

if __name__ == '__main__':
    sync_categories()

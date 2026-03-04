
import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def move_categories_v2():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)

    # Mapping: Old Category Name -> New Parent Category Name
    moves = {
        'Bamboo Products': 'Sustainable Home',
        'Reusable Bags': 'Zero Waste'
    }

    try:
        for old_name, new_parent_name in moves.items():
            print(f"\n--- Moving '{old_name}' to under '{new_parent_name}' ---")
            
            # 1. Get Parent ID
            cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = %s", (new_parent_name,))
            parent = cursor.fetchone()
            if not parent:
                print(f"Parent category '{new_parent_name}' not found. Skipping.")
                continue
            parent_id = parent['category_id']
            print(f"Target Parent ID: {parent_id}")

            # 2. Get Old Category ID
            cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = %s", (old_name,))
            old_cat = cursor.fetchone()
            if not old_cat:
                print(f"Old category '{old_name}' not found.")
                continue
            old_id = old_cat['category_id']
            print(f"Old Category ID: {old_id}")

            # 3. Create/Get Subcategory
            cursor.execute("SELECT subcategory_id FROM tbl_subcategory WHERE category_id = %s AND subcategory_name = %s", (parent_id, old_name))
            sub = cursor.fetchone()
            
            if sub:
                sub_id = sub['subcategory_id']
                print(f"Subcategory already exists (ID: {sub_id})")
            else:
                cursor.execute("INSERT INTO tbl_subcategory (category_id, subcategory_name) VALUES (%s, %s)", (parent_id, old_name))
                sub_id = cursor.lastrowid
                print(f"Created new subcategory (ID: {sub_id})")

            # 4. Migrate Items
            cursor.execute("UPDATE tbl_item SET category_id = %s, subcategory_id = %s WHERE category_id = %s", (parent_id, sub_id, old_id))
            print(f"Moved {cursor.rowcount} items.")

            # 5. Cleanup
            cursor.execute("DELETE FROM tbl_subcategory WHERE category_id = %s", (old_id,))
            cursor.execute("DELETE FROM tbl_category WHERE category_id = %s", (old_id,))
            print(f"Deleted old category '{old_name}'.")
            
            conn.commit()

    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    move_categories_v2()

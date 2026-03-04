
import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def manage_categories():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)

    print("--- Starting Category Management ---")

    # 1. Add Biodegradable
    try:
        cursor.execute("SELECT * FROM tbl_category WHERE category_name = 'Biodegradable'")
        if not cursor.fetchone():
             cursor.execute("INSERT INTO tbl_category (category_name, category_image) VALUES ('Biodegradable', 'biodegradable.jpg')")
             print("Added 'Biodegradable'")
             conn.commit()
        else:
            print("'Biodegradable' already exists.")
    except Exception as e:
        print(f"Error adding Biodegradable: {e}")

    # 2. Remove Specific Categories
    to_remove = ['Solar Gadgets', 'Fashion', 'Organic Clothing', 'Plastic Free', 'plastic free', 'Plastic-Free']
    for name in to_remove:
        try:
            cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = %s", (name,))
            cats = cursor.fetchall()
            if not cats:
                # print(f"Category '{name}' not found.")
                pass
                
            for c in cats:
                cid = c['category_id']
                # Delete subcategories first (orphaned subcategories should be removed for these unwanted categories)
                cursor.execute("DELETE FROM tbl_subcategory WHERE category_id = %s", (cid,))
                
                # Check for items
                cursor.execute("SELECT COUNT(*) as count FROM tbl_item WHERE category_id = %s", (cid,))
                item_count = cursor.fetchone()['count']
                
                if item_count > 0:
                    print(f"Skipping delete of '{name}' (ID: {cid}): Has {item_count} items. Please remove items first.")
                else:
                    cursor.execute("DELETE FROM tbl_category WHERE category_id = %s", (cid,))
                    print(f"Deleted '{name}' (ID: {cid})")
                    conn.commit()
        except mysql.connector.Error as err:
            print(f"Error processing '{name}': {err}")

    # 3. Deduplicate (Keep lowest ID)
    print("\n--- Deduplicating ---")
    try:
        cursor.execute("SELECT category_name, COUNT(*) as c FROM tbl_category GROUP BY category_name HAVING c > 1")
        dups = cursor.fetchall()
        if not dups:
            print("No duplicates found.")
            
        for d in dups:
            name = d['category_name']
            cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = %s ORDER BY category_id ASC", (name,))
            ids = [row['category_id'] for row in cursor.fetchall()]
            keep = ids[0]
            drop = ids[1:]
            
            for did in drop:
                 try:
                     # Reassign items and subcats to 'keep'
                     cursor.execute("UPDATE tbl_item SET category_id = %s WHERE category_id = %s", (keep, did))
                     cursor.execute("UPDATE tbl_subcategory SET category_id = %s WHERE category_id = %s", (keep, did))
                     # Now delete
                     cursor.execute("DELETE FROM tbl_category WHERE category_id = %s", (did,))
                     print(f"Merged duplicate '{name}': kept {keep}, deleted {did}")
                     conn.commit()
                 except Exception as e:
                     print(f"Failed to merge/delete duplicate {did} for '{name}': {e}")
            
    except Exception as e:
        print(f"Error deduplicating: {e}")

    conn.close()
    print("--- Done ---")

if __name__ == "__main__":
    manage_categories()


import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def final_fix():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)

    print("--- Final Fix Started ---")

    # 1. Ensure Biodegradable exists
    try:
        cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = 'Biodegradable'")
        bio = cursor.fetchone()
        if not bio:
             print("Creating 'Biodegradable'...")
             cursor.execute("INSERT INTO tbl_category (category_name, image_url, description) VALUES ('Biodegradable', 'biodegradable.jpg', '')")
             conn.commit()
             # Fetch again
             cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = 'Biodegradable'")
             bio = cursor.fetchone()
             print(f"Created 'Biodegradable' with ID: {bio['category_id']}")
        else:
             print(f"'Biodegradable' exists (ID: {bio['category_id']})")
        
        bio_id = bio['category_id']

    except Exception as e:
        print(f"Error ensuring Biodegradable: {e}")
        return

    # 2. Reassign Plastic-Free
    try:
        cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = 'Plastic-Free'")
        pfs = cursor.fetchall()
        for pf in pfs:
            pf_id = pf['category_id']
            print(f"Processing Plastic-Free (ID: {pf_id})...")
            
            # Reassign Items
            cursor.execute("UPDATE tbl_item SET category_id = %s WHERE category_id = %s", (bio_id, pf_id))
            print(f"  - Reassigned {cursor.rowcount} items.")
            
            # Reassign Subcategories
            cursor.execute("UPDATE tbl_subcategory SET category_id = %s WHERE category_id = %s", (bio_id, pf_id))
            print(f"  - Reassigned {cursor.rowcount} subcategories.")
            
            # Delete Category
            cursor.execute("DELETE FROM tbl_category WHERE category_id = %s", (pf_id,))
            print(f"  - Deleted category.")
            conn.commit()
            
    except Exception as e:
        print(f"Error reassigning Plastic-Free: {e}")

    # 3. Remove Other Unwanted
    to_remove = ['Solar Gadgets', 'Fashion', 'Organic Clothing', 'Plastic Free', 'plastic free']
    for name in to_remove:
        try:
            cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = %s", (name,))
            cats = cursor.fetchall()
            for c in cats:
                 cid = c['category_id']
                 # Delete subcategories first
                 cursor.execute("DELETE FROM tbl_subcategory WHERE category_id = %s", (cid,))
                 # Delete category (if no items)
                 cursor.execute("DELETE FROM tbl_category WHERE category_id = %s", (cid,))
                 conn.commit()
                 print(f"Deleted {name} (ID: {cid})")
        except mysql.connector.Error as err:
             print(f"Failed to delete {name}: {err}")

    # 4. Deduplicate
    try:
        cursor.execute("SELECT category_name, COUNT(*) as c FROM tbl_category GROUP BY category_name HAVING c > 1")
        dups = cursor.fetchall()
        for d in dups:
            name = d['category_name']
            cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = %s ORDER BY category_id ASC", (name,))
            ids = [row['category_id'] for row in cursor.fetchall()]
            keep = ids[0]
            drop = ids[1:]
            
            for did in drop:
                 cursor.execute("UPDATE tbl_item SET category_id = %s WHERE category_id = %s", (keep, did))
                 cursor.execute("UPDATE tbl_subcategory SET category_id = %s WHERE category_id = %s", (keep, did))
                 cursor.execute("DELETE FROM tbl_category WHERE category_id = %s", (did,))
                 print(f"Merged duplicate {name} (Deleted {did}, Kept {keep})")
                 conn.commit()
    except Exception as e:
        print(f"Error deduplicating: {e}")

    conn.close()
    print("--- Final Fix Completed ---")

if __name__ == "__main__":
    final_fix()

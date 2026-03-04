
import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def reassign_and_delete():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)

    try:
        # Get IDs
        cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = 'Biodegradable'")
        bio = cursor.fetchone()
        
        cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = 'Plastic-Free'")
        pf = cursor.fetchone()
        
        if bio and pf:
            bio_id = bio['category_id']
            pf_id = pf['category_id']
            
            print(f"Reassigning items from Plastic-Free ({pf_id}) to Biodegradable ({bio_id})...")
            
            # Reassign Items
            cursor.execute("UPDATE tbl_item SET category_id = %s WHERE category_id = %s", (bio_id, pf_id))
            print(f"Reassigned items. Rows matched: {cursor.rowcount}") # Note: rowcount might be -1 or 0 if no change, checking logic
            
            # Reassign Subcategories (if any remain)
            cursor.execute("UPDATE tbl_subcategory SET category_id = %s WHERE category_id = %s", (bio_id, pf_id))
            
            # Delete Category
            cursor.execute("DELETE FROM tbl_category WHERE category_id = %s", (pf_id,))
            print(f"Deleted 'Plastic-Free' (ID: {pf_id})")
            
            conn.commit()
        else:
            print("Could not find both categories. Please check if they exist.")
            if not bio: print("Biodegradable not found.")
            if not pf: print("Plastic-Free not found.")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    reassign_and_delete()

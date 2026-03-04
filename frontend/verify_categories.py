
import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def verify_categories():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        print("--- Current Categories ---")
        cursor.execute("SELECT * FROM tbl_category")
        categories = cursor.fetchall()
        
        found_bio = False
        found_removed = []
        to_remove = ['Solar Gadgets', 'Fashion', 'Organic Clothing', 'Plastic Free', 'plastic free', 'Plastic-Free']
        
        category_counts = {}

        for c in categories:
            name = c['category_name']
            print(f"ID: {c['category_id']}, Name: {name}, Image: {c.get('image_url', 'N/A')}")
            
            if name == 'Biodegradable':
                found_bio = True
            
            if name in to_remove:
                found_removed.append(name)
                
            category_counts[name] = category_counts.get(name, 0) + 1
            
        print("\n--- Verification Results ---")
        if found_bio:
            print("[PASS] 'Biodegradable' category exists.")
        else:
            print("[FAIL] 'Biodegradable' category MISSING.")
            
        if not found_removed:
            print("[PASS] All unwanted categories removed.")
        else:
            print(f"[FAIL] Unwanted categories still present: {found_removed}")
            
        duplicates = [name for name, count in category_counts.items() if count > 1]
        if not duplicates:
            print("[PASS] No duplicate categories found.")
        else:
            print(f"[FAIL] Duplicates found: {duplicates}")

        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    verify_categories()


import mysql.connector
import json
import sys

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def add_category():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        print("--- EXISTING CATEGORIES ---")
        cursor.execute("SELECT * FROM tbl_category")
        categories = cursor.fetchall()
        # print(json.dumps(categories, indent=2))
        
        target = "Hair Care"
        found = False
        for c in categories:
            if c['category_name'].lower().replace(" ", "") == target.lower().replace(" ", ""):
                found = True
                print(f"\nCategory '{c['category_name']}' already exists.")
                break
        
        if not found:
            print(f"\nAdding '{target}'...")
            # Added description as it is NOT NULL
            cursor.execute("INSERT INTO tbl_category (category_name, description) VALUES (%s, %s)", (target, target))
            conn.commit()
            print("Category added successfully.")
            
            # Verify
            cursor.execute("SELECT * FROM tbl_category WHERE category_name = %s", (target,))
            new_cat = cursor.fetchone()
            print("New Category Record:", new_cat)
        
    except Exception as e:
        print(f"Error adding category: {e}", file=sys.stderr)
    finally:
        if 'conn' in locals() and conn.is_connected():
            conn.close()

if __name__ == "__main__":
    add_category()

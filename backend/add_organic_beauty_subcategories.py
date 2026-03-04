
import mysql.connector
import sys

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def add_subcategories():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        # 1. Get Organic Beauty Category ID
        cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = 'Organic Beauty'")
        category = cursor.fetchone()
        
        if not category:
            print("Error: 'Organic Beauty' category not found.")
            return

        category_id = category['category_id']
        print(f"Found 'Organic Beauty' with ID: {category_id}")
        
        # 2. Check existing subcategories (Skincare should be there)
        cursor.execute("SELECT * FROM tbl_subcategory WHERE category_id = %s", (category_id,))
        existing = cursor.fetchall()
        print("\nExisting subcategories:")
        for sub in existing:
            print(f"- {sub['subcategory_name']}")
        
        # 3. Subcategories to add
        subcategories = ["Lip Care", "Oils", "Tools"]
        
        for sub_name in subcategories:
            # Check if exists
            cursor.execute("SELECT * FROM tbl_subcategory WHERE subcategory_name = %s AND category_id = %s", (sub_name, category_id))
            if cursor.fetchone():
                print(f"Subcategory '{sub_name}' already exists.")
            else:
                print(f"Adding '{sub_name}'...")
                cursor.execute("INSERT INTO tbl_subcategory (subcategory_name, category_id) VALUES (%s, %s)", (sub_name, category_id))
                conn.commit()
                print(f"Added '{sub_name}' successfully.")
                
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
    finally:
        if 'conn' in locals() and conn.is_connected():
            conn.close()

if __name__ == "__main__":
    add_subcategories()

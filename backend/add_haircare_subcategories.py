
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
        
        # 1. Get Hair Care Category ID
        cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = 'Hair Care'")
        category = cursor.fetchone()
        
        if not category:
            print("Error: 'Hair Care' category not found. Please add it first.")
            return

        category_id = category['category_id']
        print(f"Found 'Hair Care' with ID: {category_id}")
        
        # 2. Subcategories to add
        subcategories = ["Hair Accessories", "Hairwash", "Mask", "Serums and Oils"]
        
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

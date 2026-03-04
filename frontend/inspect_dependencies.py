
import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def inspect_dependencies():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    
    to_remove = ['Solar Gadgets', 'Fashion', 'Organic Clothing', 'Plastic Free', 'plastic free', 'Plastic-Free']
    print(f"Checking dependencies for: {to_remove}")
    
    format_strings = ','.join(['%s'] * len(to_remove))
    # Get IDs first
    cursor.execute(f"SELECT category_id, category_name FROM tbl_category WHERE category_name IN ({format_strings})", tuple(to_remove))
    categories = cursor.fetchall()
    
    for cat in categories:
        cat_id = cat['category_id']
        cat_name = cat['category_name']
        print(f"\nCategory: {cat_name} (ID: {cat_id})")
        
        # Check Subcategories
        cursor.execute("SELECT COUNT(*) as count FROM tbl_subcategory WHERE category_id = %s", (cat_id,))
        sub_count = cursor.fetchone()['count']
        print(f"  - Linked Subcategories: {sub_count}")
        
        # Check Products
        cursor.execute("SELECT COUNT(*) as count FROM tbl_item WHERE category_id = %s", (cat_id,))
        item_count = cursor.fetchone()['count']
        print(f"  - Linked Products: {item_count}")

    conn.close()

if __name__ == "__main__":
    inspect_dependencies()


import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv('c:/Users/HP/ecomart/backend/.env')

try:
    conn = mysql.connector.connect(
        host=os.getenv('DB_HOST'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        database=os.getenv('DB_NAME')
    )
    cursor = conn.cursor()

    # Find Sustainable Home
    cursor.execute("SELECT category_id, category_name FROM tbl_category WHERE category_name = 'Sustainable Home'")
    result = cursor.fetchall()
    
    if result:
        print(f"Found Categories: {result}")
        for cat in result:
            cat_id = cat[0]
            print(f"Deleting Category ID: {cat_id}")
            # Delete from tbl_product_categories first (foreign key)
            cursor.execute("DELETE FROM tbl_product_categories WHERE category_id = %s", (cat_id,))
            # Delete from tbl_subcategory next
            cursor.execute("DELETE FROM tbl_subcategory WHERE category_id = %s", (cat_id,))
            # Update items using this category to NULL or default?
            # For now just set to NULL if possible, or another category.
            # However, tbl_item.category_id is likely NOT NULL.
            # Let's check schema/constraints. Assuming we can delete if no products use it as PRIMARY.
            
            # Check if any products use it as primary
            cursor.execute("SELECT count(*) FROM tbl_item WHERE category_id = %s", (cat_id,))
            count = cursor.fetchone()[0]
            if count > 0:
                print(f"Warning: {count} items use this as primary category. Cannot delete safely without reassigning.")
            else:
                cursor.execute("DELETE FROM tbl_category WHERE category_id = %s", (cat_id,))
                print("Deleted successfully.")
                conn.commit()
    else:
        print("Category 'Sustainable Home' not found.")

except Exception as e:
    print(f"Error: {e}")
finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()

import mysql.connector
import os
from dotenv import load_dotenv

backend_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(backend_dir, '.env'))

def check_dependencies(cat_id):
    conn = mysql.connector.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
        database=os.getenv('DB_NAME', 'ecomart')
    )
    cursor = conn.cursor(dictionary=True)
    
    # Check tbl_item (Primary Category)
    cursor.execute("SELECT COUNT(*) as count FROM tbl_item WHERE category_id = %s", (cat_id,))
    item_count = cursor.fetchone()['count']
    print(f"Products with Primary Category {cat_id}: {item_count}")
    
    # Check tbl_product_categories (Secondary/All Categories)
    cursor.execute("SELECT COUNT(*) as count FROM tbl_product_categories WHERE category_id = %s", (cat_id,))
    link_count = cursor.fetchone()['count']
    print(f"Products linked to Category {cat_id} in join table: {link_count}")
    
    # Check subcategories
    cursor.execute("SELECT COUNT(*) as count FROM tbl_subcategory WHERE category_id = %s", (cat_id,))
    sub_count = cursor.fetchone()['count']
    print(f"Subcategories under Category {cat_id}: {sub_count}")

    conn.close()

if __name__ == "__main__":
    check_dependencies(43)

import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="ecomart@1979",
        database="ecomart"
    )
    cursor = conn.cursor(dictionary=True)
    
    # Item 38 is the dish scrubber. We need to reset its category back to its original (Home & Kitchen, which is 5 and 42 based on original logs)
    # Let's just set it to 5 and remove it from 45 and 2
    
    item_id_to_remove = 38
    
    print(f"Resetting category for item {item_id_to_remove}")
    
    cursor.execute("UPDATE tbl_item SET category_id = 5 WHERE item_id = %s", (item_id_to_remove,))
    
    # Remove from tbl_product_categories for Clean Beauty (45) and Organic Beauty (2)
    categories_to_remove = [45, 2]
    for cat_id in categories_to_remove:
        cursor.execute("DELETE FROM tbl_product_categories WHERE item_id = %s AND category_id = %s", (item_id_to_remove, cat_id))
        print(f"Removed mapping for item {item_id_to_remove} to category {cat_id}")
    
    conn.commit()
    print("Database updated.")

except Exception as e:
    print("Error:", e)
finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()

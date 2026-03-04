import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="ecomart@1979",
        database="ecomart"
    )
    cursor = conn.cursor(dictionary=True)
    
    # Target Category IDs: 45 (Clean Beauty) or 2 (Organic Beauty)
    # The UI shows "Clean Beauty" is ID 45. Let's add them to 45 ("Clean Beauty") and 2 ("Organic Beauty").
    category_ids_to_add = [45, 2] 

    # Find the products
    cursor.execute("SELECT item_id, item_name, category_id FROM tbl_item WHERE item_id IN (38, 41, 48) OR item_name LIKE '%ORGANIC LIPBALM%' OR item_name LIKE '%Hemp Facial%'")
    products = cursor.fetchall()
    
    print("\nTarget Products:")
    for p in products:
        print(p)
        item_id = p['item_id']
        
        # Update main category_id to 45 (Clean Beauty)
        cursor.execute("UPDATE tbl_item SET category_id = 45 WHERE item_id = %s", (item_id,))
        
        # Add to tbl_product_categories
        for cat_id in category_ids_to_add:
            cursor.execute("SELECT * FROM tbl_product_categories WHERE item_id = %s AND category_id = %s", (item_id, cat_id))
            if not cursor.fetchone():
                cursor.execute("INSERT INTO tbl_product_categories (item_id, category_id) VALUES (%s, %s)", (item_id, cat_id))
                print(f"Mapped product {item_id} to category {cat_id}")
    
    conn.commit()
    print("\nUpdate complete.")

except Exception as e:
    print("Error:", e)
finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()

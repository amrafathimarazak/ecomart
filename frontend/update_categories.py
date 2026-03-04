import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="ecomart@1979",
        database="ecomart"
    )
    cursor = conn.cursor(dictionary=True)
    
    # 1. Get the "Clean Beauty" or "Organic Beauty" category ID
    cursor.execute("SELECT category_id, category_name FROM tbl_category WHERE category_name LIKE '%beauty%' OR category_name LIKE '%organic%'")
    categories = cursor.fetchall()
    print("Found Categories:", categories)
    
    target_category_id = None
    for cat in categories:
        if 'clean beauty' in cat['category_name'].lower() or 'organic beauty' in cat['category_name'].lower():
            target_category_id = cat['category_id']
            break
            
    if not target_category_id:
        print("Could not find Target Category!")
    else:
        print(f"Target Category ID: {target_category_id}")
        
    # 2. Update matching products
    cursor.execute("SELECT item_id, item_name, category_id FROM tbl_item WHERE item_name LIKE '%ORGANIC LIPBALM%' OR item_name LIKE '%Hemp Facial%'")
    products = cursor.fetchall()
    
    print("\nProducts before update:")
    for p in products:
        print(p)
        
    if target_category_id:
        # Update category_id in tbl_item
        update_query = "UPDATE tbl_item SET category_id = %s WHERE item_id = %s"
        for p in products:
            cursor.execute(update_query, (target_category_id, p['item_id']))
            print(f"Updated product {p['item_id']} ({p['item_name']}) to category {target_category_id}")
            
            # Also update tbl_product_categories if it's used
            cursor.execute("SELECT * FROM tbl_product_categories WHERE item_id = %s AND category_id = %s", (p['item_id'], target_category_id))
            if not cursor.fetchone():
                cursor.execute("INSERT INTO tbl_product_categories (item_id, category_id) VALUES (%s, %s)", (p['item_id'], target_category_id))
                print(f"Added mapping in tbl_product_categories for item {p['item_id']} and category {target_category_id}")
                
        conn.commit()
        print("\nDatabase changes committed.")

        print("\nProducts after update:")
        cursor.execute("SELECT item_id, item_name, category_id FROM tbl_item WHERE item_name LIKE '%ORGANIC LIPBALM%' OR item_name LIKE '%Hemp Facial%'")
        for p in cursor.fetchall():
            print(p)

except Exception as e:
    print("Error:", e)
finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()

import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="ecomart@1979",
        database="ecomart"
    )
    cursor = conn.cursor(dictionary=True)
    
    # 1. Find products
    print("--- PRODUCTS ---")
    cursor.execute("SELECT * FROM tbl_item WHERE item_name LIKE '%ORGANIC LIPBALM%' OR item_name LIKE '%Hemp Facial%'")
    for row in cursor:
        print(row)
        
    # 2. Find categories
    print("\n--- CATEGORIES ---")
    cursor.execute("SELECT * FROM tbl_category WHERE category_name LIKE '%beauty%' OR category_name LIKE '%organic%'")
    for row in cursor:
        print(row)

    print("\n--- SUBCATEGORIES ---")
    cursor.execute("SELECT * FROM tbl_subcategory WHERE subcategory_name LIKE '%beauty%' OR subcategory_name LIKE '%organic%'")
    for row in cursor:
        print(row)
        
    # 3. Check tbl_product_categories structure
    print("\n--- TBL_PRODUCT_CATEGORIES ---")
    cursor.execute("DESCRIBE tbl_product_categories")
    for row in cursor:
        print(row)
        
except Exception as e:
    print(e)
finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()

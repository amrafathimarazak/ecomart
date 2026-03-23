import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def verify_purchase():
    print("Testing purchase functionality directly via DB...")
    
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    
    try:
        # 1. Get a product ID and its current stock
        cursor.execute("SELECT item_id, item_stock, vendor_id, item_name FROM tbl_item LIMIT 1")
        item = cursor.fetchone()
        
        if not item:
            print("No items found.")
            return

        print(f"Initial: Product '{item['item_name']}' (ID: {item['item_id']}) has stock: {item['item_stock']}")
        original_stock = item['item_stock']
        vendor_id = item['vendor_id'] or 1 # fallback if null
        
        quantity = 5
        
        # 2. Emulate the backend logic 
        # Update stock
        cursor.execute("UPDATE tbl_item SET item_stock = item_stock + %s WHERE item_id = %s", (quantity, item['item_id']))
        
        # Insert purchase
        cursor.execute("INSERT INTO tbl_purchase (item_id, vendor_id, quantity) VALUES (%s, %s, %s)", (item['item_id'], vendor_id, quantity))
        conn.commit()
        
        # 3. Verify
        cursor.execute("SELECT item_stock FROM tbl_item WHERE item_id = %s", (item['item_id'],))
        new_item = cursor.fetchone()
        print(f"After purchase: Stock is {new_item['item_stock']}")
        
        if new_item['item_stock'] == original_stock + quantity:
            print("SUCCESS: Stock updated correctly.")
        else:
            print("ERROR: Stock update mismatch.")
            
        cursor.execute("SELECT * FROM tbl_purchase ORDER BY purchase_id DESC LIMIT 1")
        purchase = cursor.fetchone()
        print(f"Purchase Record: {purchase}")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    verify_purchase()

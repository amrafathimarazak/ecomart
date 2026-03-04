
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv(dotenv_path=r'c:\Users\HP\ecomart\backend\.env')

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', ''),
        database=os.getenv('DB_NAME', 'ecomart')
    )

def check_data():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    print("--- Categories ---")
    cursor.execute("SELECT * FROM categories")
    categories = cursor.fetchall()
    haircare_id = None
    for cat in categories:
        print(f"ID: {cat['id']}, Name: {cat['name']}")
        if cat['name'].lower() == 'haircare' or cat['name'].lower() == 'hair care':
            haircare_id = cat['id']

    if haircare_id:
        print(f"\n--- Products in Haircare (ID: {haircare_id}) ---")
        cursor.execute("SELECT * FROM products WHERE category_id = %s", (haircare_id,))
        products = cursor.fetchall()
        if products:
            for p in products:
                print(f"ID: {p['id']}, Name: {p['name']}, CategoryID: {p['category_id']}")
        else:
            print("No products found in Haircare category.")
            
            # Check if there are any products that might be intended for haircare but have wrong category
            print("\n--- Checking for potential Haircare products in other categories ---")
            cursor.execute("SELECT * FROM products WHERE name LIKE '%hair%' OR description LIKE '%hair%'")
            potential_products = cursor.fetchall()
            for p in potential_products:
                 print(f"ID: {p['id']}, Name: {p['name']}, CategoryID: {p['category_id']}")

    else:
        print("\n'Haircare' category not found.")

    conn.close()

if __name__ == '__main__':
    check_data()

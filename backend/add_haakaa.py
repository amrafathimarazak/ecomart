import mysql.connector
import os
import json
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        return connection
    except mysql.connector.Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def add_product():
    conn = get_db_connection()
    if not conn:
        print("Failed to connect.")
        return

    cursor = conn.cursor(buffered=True)
    
    # Ensure Categories
    categories = ["Kids", "Personal Care"]
    cat_id = 1 # Default
    
    # Try to find 'Kids' first, then 'Personal Care'
    for c in categories:
        cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = %s", (c,))
        res = cursor.fetchone()
        if res:
            cat_id = res[0]
            print(f"Found category: {c} (ID: {cat_id})")
            break
    else:
        # If not found, create 'Kids'
        cursor.execute("INSERT INTO tbl_category (category_name, image_url, description) VALUES ('Kids', 'default.jpg', 'Kids & Dry Goods')")
        cat_id = cursor.lastrowid
        print(f"Created category: Kids (ID: {cat_id})")

    # Subcategory
    sub_name = "Baby Care"
    cursor.execute("SELECT subcategory_id FROM tbl_subcategory WHERE subcategory_name = %s AND category_id = %s", (sub_name, cat_id))
    res_sub = cursor.fetchone()
    if res_sub:
        sub_id = res_sub[0]
    else:
        cursor.execute("INSERT INTO tbl_subcategory (category_id, subcategory_name) VALUES (%s, %s)", (cat_id, sub_name))
        sub_id = cursor.lastrowid
        print(f"Created subcategory: {sub_name} (ID: {sub_id})")

    # Product Data
    product = {
        "name": "Haakaa Goats Wool Wooden Baby Brush & Comb Set",
        "price": 19.99, # Estimated
        "stock": 50,
        "description": "Brush and care for your little one's delicate infant hair with the Haakaa Goat Wool Baby Hair Brush. Brushing your baby's hair has major benefits to their wellbeing, and with our eco-friendly 100% natural wood brush, you can keep their scalp stimulated while also assisting to prevent cradle cap. The Wooden Comb gently untangles delicate hair.",
        "sustainability": "Eco-friendly 100% natural wood. Non-toxic, harmless materials.",
        "packaging": "Plastic-free packaging.",
        "origin": "Ethically sourced.",
        "materials": "Goat Wool, Maple Wood, Natural Wood.",
        "care": "Store in a cool, dry place, out of humidity to prevent oxidation marks on the comb.",
        "end_of_life": "Biodegradable / Compostable.",
        "buying_options": json.dumps([{"name": "Set", "price": 19.99}])
    }

    try:
        query = """
            INSERT INTO tbl_item (
                item_name, item_price, item_stock, category_id, subcategory_id, description,
                sustainability_description, packaging, origin, materials, product_care, end_of_life, buying_options
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (
            product['name'], product['price'], product['stock'], cat_id, sub_id, product['description'],
            product['sustainability'], product['packaging'], product['origin'], product['materials'], product['care'], product['end_of_life'], product['buying_options']
        ))
        print(f"Added product: {product['name']}")
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"Error adding product: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    add_product()

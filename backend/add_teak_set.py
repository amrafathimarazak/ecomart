
import mysql.connector
import os
import json
import shutil
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

def add_teak_product():
    conn = None
    try:
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        cursor = conn.cursor(dictionary=True, buffered=True)
        
        # 1. Get Category ID and Subcategory ID
        cat_name = "Home & Kitchen"
        cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = %s", (cat_name,))
        cat = cursor.fetchone()
        
        if not cat:
            print(f"Category '{cat_name}' not found!")
            return

        cat_id = cat['category_id']
        
        # Find a suitable subcategory (e.g., "General Kitchen" or create/use first available)
        cursor.execute("SELECT subcategory_id FROM tbl_subcategory WHERE category_id = %s LIMIT 1", (cat_id,))
        sub = cursor.fetchone()
        
        if sub:
            sub_id = sub['subcategory_id']
        else:
            # Create if missing (fallback)
            cursor.execute("INSERT INTO tbl_subcategory (category_id, subcategory_name) VALUES (%s, 'Kitchen Tools')", (cat_id,))
            sub_id = cursor.lastrowid

        print(f"Using Category ID: {cat_id}, Subcategory ID: {sub_id}")

        # 2. Product Details
        product = {
            "name": "9 Piece Teak Wood Kitchen Tool Set",
            "price": 34.99,
            "stock": 50,
            "category_id": cat_id,
            "subcategory_id": sub_id,
            "description": "Stylish eco-friendly teak wood kitchen tools are plastic free cooking & serving utensils safe for use in non-stick pans. This 9-piece set includes everything you need for a sustainable kitchen.",
            "sustainability": "Made from 100% natural teak wood. Biodegradable and plastic-free.",
            "packaging": "Plastic-free cardboard box.",
            "origin": "Ethically sourced.",
            "materials": "Teak Wood.",
            "care": "Hand wash only. Do not soak. Treat with mineral oil occasionally.",
            "end_of_life": "Compostable.",
            "buying_options": json.dumps([{"name": "9-Piece Set", "price": 34.99}])
        }

        # 3. Handle Image
        # Assuming the generated image is moved to static/uploads/products/
        # We will name it 'teak_set.png' for now, and script execution should ensure it's there or we update it later.
        # For this script, we'll just set the DB record.
        image_filename = "teak_kitchen_tools.png" 
        
        # Check if product exists
        cursor.execute("SELECT item_id FROM tbl_item WHERE item_name = %s", (product['name'],))
        existing = cursor.fetchone()
        
        if existing:
            item_id = existing['item_id']
            print(f"Product already exists (ID: {item_id}). Updating...")
            query = """
                UPDATE tbl_item SET 
                    item_price=%s, item_stock=%s, category_id=%s, subcategory_id=%s, description=%s,
                    sustainability_description=%s, packaging=%s, origin=%s, materials=%s, product_care=%s, end_of_life=%s, buying_options=%s,
                    item_image=%s
                WHERE item_id=%s
            """
            cursor.execute(query, (
                product['price'], product['stock'], product['category_id'], product['subcategory_id'], product['description'],
                product['sustainability'], product['packaging'], product['origin'], product['materials'], product['care'], product['end_of_life'], product['buying_options'],
                image_filename, item_id
            ))
        else:
            print("Inserting new product...")
            query = """
                INSERT INTO tbl_item (
                    item_name, item_price, item_stock, category_id, subcategory_id, description,
                    sustainability_description, packaging, origin, materials, product_care, end_of_life, buying_options, item_image
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                product['name'], product['price'], product['stock'], product['category_id'], product['subcategory_id'], product['description'],
                product['sustainability'], product['packaging'], product['origin'], product['materials'], product['care'], product['end_of_life'], product['buying_options'],
                image_filename
            ))
            item_id = cursor.lastrowid
        
        # Add to product images table
        # Check if image linkage exists
        cursor.execute("SELECT * FROM tbl_product_images WHERE item_id = %s AND image_url = %s", (item_id, image_filename))
        if not cursor.fetchone():
            cursor.execute("INSERT INTO tbl_product_images (item_id, image_url) VALUES (%s, %s)", (item_id, image_filename))

        conn.commit()
        print(f"Successfully processed product: {product['name']} (ID: {item_id})")

    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    add_teak_product()


import mysql.connector
import os
import json
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

def add_product():
    conn = None
    try:
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        cursor = conn.cursor(dictionary=True, buffered=True)
        
        # 1. Category: Personal Care
        cat_name = "Personal Care"
        cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = %s", (cat_name,))
        cat = cursor.fetchone()
        
        if not cat:
            print(f"Creating category '{cat_name}'...")
            cursor.execute("INSERT INTO tbl_category (category_name) VALUES (%s)", (cat_name,))
            cat_id = cursor.lastrowid
        else:
            cat_id = cat['category_id']
            print(f"Found Category '{cat_name}' (ID: {cat_id})")

        # 2. Subcategory: Oral Care
        sub_name = "Oral Care"
        cursor.execute("SELECT subcategory_id FROM tbl_subcategory WHERE category_id = %s AND subcategory_name = %s", (cat_id, sub_name))
        sub = cursor.fetchone()
        
        if not sub:
            print(f"Creating subcategory '{sub_name}' under '{cat_name}'...")
            cursor.execute("INSERT INTO tbl_subcategory (category_id, subcategory_name) VALUES (%s, %s)", (cat_id, sub_name))
            sub_id = cursor.lastrowid
        else:
            sub_id = sub['subcategory_id']
            print(f"Found Subcategory '{sub_name}' (ID: {sub_id})")

        # 3. Product Details
        # "Biodegradable Natural Bamboo Wave Brush Soft Toothbrush - 4 Packs"
        product_name = "Biodegradable Natural Bamboo Wave Brush Soft Toothbrush - 4 Packs"
        # I'll use placeholders for fields not provided
        product = {
            "name": product_name,
            "price": 12.99, # Placeholder
            "stock": 100,  # Placeholder
            "category_id": cat_id,
            "subcategory_id": sub_id,
            "description": "Eco-friendly bamboo toothbrushes with soft bristles. 100% biodegradable handle.",
            "sustainability": "Handbook made from 100% biodegradable bamboo.",
            "packaging": "Recyclable cardboard box.",
            "origin": "Sustainably sourced.",
            "materials": "Bamboo, Nylon-4 bristles.",
            "care": "Store in a dry place.",
            "end_of_life": "Remove bristles to recycle, compost handle.",
            "buying_options": json.dumps([{"name": "4-Pack", "price": 12.99}])
        }
        
        image_filename = "bamboo_toothbrush_4pack.jpg" # Placeholder name

        # Check if product exists
        cursor.execute("SELECT item_id FROM tbl_item WHERE item_name = %s", (product['name'],))
        existing = cursor.fetchone()
        
        if existing:
            item_id = existing['item_id']
            print(f"Product already exists (ID: {item_id}). Updating details...")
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
    add_product()

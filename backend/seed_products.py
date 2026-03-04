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

def seed_products():
    conn = get_db_connection()
    if not conn:
        print("Failed to connect.")
        return

    cursor = conn.cursor(buffered=True)
    
    # 1. Ensure Categories and Subcategories Exist
    # Expected Categories and a default subcategory for each
    structure = {
        "Home & Kitchen": ["General Kitchen"],
        "Cleaning": ["Sponges & Brushes"],
        "Personal Care": ["Face & Body"],
        "Zero Waste": ["Kits"],
        "Food & Drink": ["Bottles"]
    }
    
    cat_map = {} # name -> id
    subcat_map = {} # cat_id -> valid_subcat_id (just take first one)

    try:
        for cat_name, subcats in structure.items():
            # Check/Insert Category
            cursor.execute("SELECT category_id FROM tbl_category WHERE category_name = %s", (cat_name,))
            res = cursor.fetchone()
            if res:
                cat_id = res[0]
            else:
                cursor.execute("INSERT INTO tbl_category (category_name, image_url, description) VALUES (%s, 'default.jpg', 'General Category')", (cat_name,))
                cat_id = cursor.lastrowid
                print(f"Created Category: {cat_name} (ID: {cat_id})")
            
            cat_map[cat_name] = cat_id
            
            # Check/Insert First Subcategory
            sub_name = subcats[0]
            cursor.execute("SELECT subcategory_id FROM tbl_subcategory WHERE subcategory_name = %s AND category_id = %s", (sub_name, cat_id))
            res_sub = cursor.fetchone()
            if res_sub:
                sub_id = res_sub[0]
            else:
                cursor.execute("INSERT INTO tbl_subcategory (category_id, subcategory_name) VALUES (%s, %s)", (cat_id, sub_name))
                sub_id = cursor.lastrowid
                print(f"Created Subcategory: {sub_name} for {cat_name} (ID: {sub_id})")
            
            subcat_map[cat_id] = sub_id

        conn.commit()

        # Product Data
        products = [
            {
                "name": "Walnut Scrubber Sponges (2pk)",
                "price": 4.49,
                "stock": 100,
                "category": "Home & Kitchen",
                "description": "Plant-based scouring pads made from walnut shells. A sustainable alternative to synthetic sponges.",
                "sustainability": "Made from walnut shells and cellulose. Biodegradable.",
                "packaging": "Recyclable paper sleeve.",
                "origin": "Ethically sourced.",
                "materials": "Walnut shells, cellulose.",
                "care": "Rinse after use. Dishwasher safe.",
                "end_of_life": "Compostable.",
                "buying_options": json.dumps([{"name": "2-Pack", "price": 4.49}])
            },
            {
                "name": "Copper Scouring Cloth - 2pk",
                "price": 10.99,
                "stock": 50,
                "category": "Cleaning",
                "description": "Fine copper threads gently remove persistent dirt without scratching. Great for pots and pans.",
                "sustainability": "Plastic-free, durable, recyclable.",
                "packaging": "Paper wrap.",
                "origin": "Germany.",
                "materials": "Woven copper.",
                "care": "Wash with warm soapy water. Not for non-stick surfaces.",
                "end_of_life": "Recyclable metal.",
                "buying_options": json.dumps([{"name": "2-Pack", "price": 10.99}])
            },
            {
                "name": "Splash Patrol Natural Latex Cleaning Gloves",
                "price": 9.99,
                "stock": 80,
                "category": "Cleaning",
                "description": "Protect your hands and the planet with these natural latex gloves. Cuffed design to catch water.",
                "sustainability": "Made from natural latex (rubber) and cotton flock lining.",
                "packaging": "Cardboard box.",
                "origin": "Responsible manufacturing.",
                "materials": "Latex, Cotton.",
                "care": "Rinse and hang dry.",
                "end_of_life": "Biodegradable (cut into pieces).",
                "buying_options": json.dumps([{"name": "One Size", "price": 9.99}])
            },
            {
                "name": "Zero Waste Sponge Cloth - Swedish Dishcloth",
                "price": 5.49,
                "stock": 150,
                "category": "Cleaning",
                "description": "Replaces up to 17 rolls of paper towels. Ultra-absorbent and quick-drying.",
                "sustainability": "100% biodegradable cellulose and cotton.",
                "packaging": "None (Label only).",
                "origin": "Sweden.",
                "materials": "70% Cellulose, 30% Cotton.",
                "care": "Machine wash or boil to sterilize.",
                "end_of_life": "Compostable.",
                "buying_options": json.dumps([{"name": "Lemon Print", "price": 5.49}, {"name": "Floral", "price": 5.49}])
            },
            {
                "name": "Dish Washing Block - Solid Dish Soap",
                "price": 10.99,
                "stock": 200,
                "category": "Cleaning",
                "description": "A powerhouse solid dish soap bar that cuts through grease without plastic bottles.",
                "sustainability": "Vegan, palm-oil free, plastic-free.",
                "packaging": "Paper box.",
                "origin": "USA.",
                "materials": "Coconut oil, aloe vera.",
                "care": "Keep dry between uses.",
                "end_of_life": "Dissolves completely.",
                "buying_options": json.dumps([{"name": "Standard", "price": 10.99}, {"name": "Huge", "price": 19.99}])
            },
            {
                "name": "Biodegradable Kitchen Sponges",
                "price": 6.49,
                "stock": 120,
                "category": "Cleaning",
                "description": "Plastic-free kitchen sponges made of 100% wood pulp. Absorb 10x their weight.",
                "sustainability": "Zero waste, plastic-free, women-owned brand.",
                "packaging": "Compostable cardboard box.",
                "origin": "China (Responsibly made).",
                "materials": "100% wood pulp.",
                "care": "Top rack dishwasher safe.",
                "end_of_life": "Compostable.",
                "buying_options": json.dumps([{"name": "2-Pack", "price": 6.49}, {"name": "4-Pack", "price": 11.99}])
            },
            {
                "name": "Bottle Service Refillable Glass Spray Bottle",
                "price": 13.99,
                "stock": 60,
                "category": "Cleaning",
                "description": "A beautiful, reusable glass spray bottle with a silicone boot for protection.",
                "sustainability": "Replaces single-use plastic bottles.",
                "packaging": "Minimal.",
                "origin": "Responsible manufacturing.",
                "materials": "Glass, Silicone, Bamboo.",
                "care": "Dishwasher safe glass base.",
                "end_of_life": "Recyclable glass.",
                "buying_options": json.dumps([{"name": "Green", "price": 13.99}])
            },
            {
                "name": "Bamboo Soap Shelf",
                "price": 9.99,
                "stock": 90,
                "category": "Home & Kitchen",
                "description": "Extend the life of your soap bars with this draining bamboo shelf.",
                "sustainability": "Renewable bamboo.",
                "packaging": "None.",
                "origin": "China.",
                "materials": "Bamboo.",
                "care": "Clean soap scum regularly.",
                "end_of_life": "Compostable.",
                "buying_options": json.dumps([{"name": "Standard", "price": 9.99}])
            },
            {
                 "name": "Loofah Facial Disc",
                 "price": 12.00,
                 "stock": 50,
                 "category": "Personal Care",
                 "description": "Gentle exfoliation for your face using natural loofah.",
                 "sustainability": "100% plant fiber.",
                 "packaging": "Paper.",
                 "origin": "Unknown.",
                 "materials": "Loofah.",
                 "care": "Rinse and hang dry.",
                 "end_of_life": "Compostable.",
                 "buying_options": json.dumps([{"name": "3-Pack", "price": 12.00}])
            }
        ]

        for p in products:
            cat_id = cat_map.get(p['category'])
            sub_id = subcat_map.get(cat_id)
            
            # Simple check if product already exists to avoid duplicates if run multiple times?
            # clear_products.py handles cleanup, so we just insert.
            
            query = """
                INSERT INTO tbl_item (
                    item_name, item_price, item_stock, category_id, subcategory_id, description,
                    sustainability_description, packaging, origin, materials, product_care, end_of_life, buying_options
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                p['name'], p['price'], p['stock'], cat_id, sub_id, p['description'],
                p['sustainability'], p['packaging'], p['origin'], p['materials'], p['care'], p['end_of_life'], p['buying_options']
            ))
            print(f"Added product: {p['name']}")
        
        conn.commit()
        print("Seeding completed successfully.")
        
    except Exception as e:
        conn.rollback()
        print(f"Error seeding: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    seed_products()

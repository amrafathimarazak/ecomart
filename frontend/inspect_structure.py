
import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def inspect_structure():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM tbl_category WHERE category_name IN ('Sustainable Home', 'Zero Waste')")
    cats = cursor.fetchall()
    
    print("--- Categories ---")
    for c in cats:
        print(f"ID: {c['category_id']}, Name: {c['category_name']}")
        
        cursor.execute("SELECT * FROM tbl_subcategory WHERE category_id = %s", (c['category_id'],))
        subs = cursor.fetchall()
        if subs:
            for s in subs:
                print(f"  -> Sub: {s['subcategory_name']} (ID: {s['subcategory_id']})")
        else:
            print("  -> No subcategories")

    conn.close()

if __name__ == "__main__":
    inspect_structure()

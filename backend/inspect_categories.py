
import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def inspect_categories():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        print("--- Current Categories ---")
        cursor.execute("SELECT * FROM tbl_category")
        categories = cursor.fetchall()
        for c in categories:
            print(f"ID: {c['category_id']}, Name: {c['category_name']}")
            
        print("\n--- Checking for Duplicates ---")
        cursor.execute("SELECT category_name, COUNT(*) as count FROM tbl_category GROUP BY category_name HAVING count > 1")
        duplicates = cursor.fetchall()
        if duplicates:
            for d in duplicates:
                print(f"Name: {d['category_name']}, Count: {d['count']}")
        else:
            print("No duplicates found.")

        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect_categories()

import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def check_schema():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        print("--- TABLES ---")
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        for t in tables:
            print(list(t.values())[0])
            
        print("\n--- tbl_category ---")
        cursor.execute("DESCRIBE tbl_category")
        cols = cursor.fetchall()
        for c in cols:
            print(f"{c['Field']}: {c['Type']}")
            
        print("\n--- tbl_subcategory ---")
        try:
            cursor.execute("DESCRIBE tbl_subcategory")
            cols = cursor.fetchall()
            for c in cols:
                print(f"{c['Field']}: {c['Type']}")
        except Exception as e:
            print(f"Error describing tbl_subcategory: {e}")
            
        conn.close()
    except Exception as e:
        print(f"Main Error: {e}")

if __name__ == "__main__":
    check_schema()

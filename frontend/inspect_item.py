
import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def inspect_item_schema():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    
    print("--- tbl_item Columns ---")
    try:
        cursor.execute("DESCRIBE tbl_item")
        columns = cursor.fetchall()
        for col in columns:
            print(f"{col['Field']} ({col['Type']})")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    inspect_item_schema()

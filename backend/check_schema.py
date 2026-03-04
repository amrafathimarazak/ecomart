
import mysql.connector
import json
import sys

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
        
        print("--- DESCRIBE tbl_item ---")
        cursor.execute("DESCRIBE tbl_item")
        columns = cursor.fetchall()
        print(json.dumps(columns, indent=2))
            
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
    finally:
        if 'conn' in locals() and conn.is_connected():
            conn.close()

if __name__ == "__main__":
    check_schema()

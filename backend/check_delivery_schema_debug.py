import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def check_delivery_schema():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        for table in ['tbl_delivery', 'tbl_courier', 'tbl_payment', 'tbl_login']:
            print(f"\n--- {table} ---")
            try:
                cursor.execute(f"DESCRIBE {table}")
                cols = cursor.fetchall()
                for c in cols:
                    print(f"{c['Field']}: {c['Type']} (Null: {c['Null']}, Key: {c['Key']}, Default: {c['Default']})")
            except Exception as e:
                print(f"Error describing {table}: {e}")
            
        conn.close()
    except Exception as e:
        print(f"Main Error: {e}")

if __name__ == "__main__":
    check_delivery_schema()

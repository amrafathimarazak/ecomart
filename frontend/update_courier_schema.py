import pymysql
import os

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

try:
    conn = pymysql.connect(**db_config)
    cursor = conn.cursor()
    
    print("Altering tbl_courier: Adding login_id...")
    try:
        # Check if column exists first to avoid error
        cursor.execute("DESCRIBE tbl_courier")
        columns = [c[0] for c in cursor.fetchall()]
        
        if 'login_id' not in columns:
            cursor.execute("ALTER TABLE tbl_courier ADD COLUMN login_id INT")
            print("Column 'login_id' added successfully.")
        else:
            print("Column 'login_id' already exists.")
            
    except Exception as e:
        print(f"Error altering table: {e}")

    conn.commit()
    conn.close()

except Exception as e:
    print(f"Connection Error: {e}")

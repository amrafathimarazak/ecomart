import pymysql
import os
from dotenv import load_dotenv

# Load .env explicitly
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

conn = pymysql.connect(
    host=os.getenv('DB_HOST', 'localhost'),
    user=os.getenv('DB_USER', 'root'),
    password=os.getenv('DB_PASSWORD', ''),
    database=os.getenv('DB_NAME', 'ecomart'),
    cursorclass=pymysql.cursors.DictCursor
)

try:
    with conn.cursor() as cursor:
        print("--- All Tables ---")
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        table_names = [list(t.values())[0] for t in tables]
        print(table_names)
        
        # Try to guess the correct names for key tables
        target_tables = ['tbl_category', 'tbl_item', 'tbl_login', 'tbl_customer', 'tblcategory', 'tblitem', 'tbllogin', 'tblcustomer']
        
        for table in table_names:
            print(f"DESCRIBE {table}")
            cursor.execute(f"DESCRIBE {table}")
            columns = cursor.fetchall()
            for col in columns:
                print(f"  {col['Field']} ({col['Type']})")
finally:
    conn.close()

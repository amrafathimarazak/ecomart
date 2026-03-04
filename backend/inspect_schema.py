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

tables = ['tblcategory', 'tblitem', 'tbllogin', 'tblcustomer']
try:
    with conn.cursor() as cursor:
        for table in tables:
            print(f"--- {table} ---")
            cursor.execute(f"DESCRIBE {table}")
            columns = cursor.fetchall()
            for col in columns:
                print(f"{col['Field']} ({col['Type']})")
            print("\n")
finally:
    conn.close()

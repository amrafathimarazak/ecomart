import sys
import os
sys.path.append(os.path.abspath('../backend'))
from db import get_db_connection

def check_schema():
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("DESCRIBE tbl_staff")
                columns = cursor.fetchall()
                print("Table: tbl_staff")
                for col in columns:
                    print(col)
                    
                cursor.execute("DESCRIBE tbl_login")
                columns = cursor.fetchall()
                print("\nTable: tbl_login")
                for col in columns:
                    print(col)
        finally:
            conn.close()

if __name__ == "__main__":
    check_schema()

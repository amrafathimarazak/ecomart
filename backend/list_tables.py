
import pymysql
import os
from dotenv import load_dotenv

load_dotenv('.env')

def list_tables():
    try:
        connection = pymysql.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart'),
            cursorclass=pymysql.cursors.DictCursor
        )
        
        with connection.cursor() as cursor:
            print("--- Tables in ecomart ---")
            cursor.execute("SHOW TABLES;")
            for table in cursor.fetchall():
                print(table)
                
        connection.close()

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    list_tables()

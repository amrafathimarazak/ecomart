import mysql.connector
import os
from dotenv import load_dotenv

# Load .env explicitly
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        return connection
    except mysql.connector.Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def update_schema():
    conn = get_db_connection()
    if not conn:
        print("Failed to connect to database.")
        return

    cursor = conn.cursor()
    
    # List of new columns to add
    new_columns = [
        "ADD COLUMN sustainability_description TEXT",
        "ADD COLUMN packaging TEXT",
        "ADD COLUMN origin TEXT",
        "ADD COLUMN materials TEXT",
        "ADD COLUMN product_care TEXT",
        "ADD COLUMN end_of_life TEXT",
        "ADD COLUMN buying_options JSON" 
    ]

    try:
        for col_sql in new_columns:
            try:
                # Basic check to see if column exists could be done, but simpler to try/except the ADD
                cursor.execute(f"ALTER TABLE tbl_item {col_sql}")
                print(f"Executed: ALTER TABLE tbl_item {col_sql}")
            except mysql.connector.Error as err:
                if err.errno == 1060: # Duplicate column name
                    print(f"Column already exists in SQL: {col_sql}")
                else:
                    print(f"Error adding column: {err}")
        
        conn.commit()
        print("Schema update completed successfully.")
        
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

if __name__ == "__main__":
    update_schema()

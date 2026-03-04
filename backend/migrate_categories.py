import mysql.connector
import os
from dotenv import load_dotenv

backend_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(backend_dir, '.env'))

def migrate_categories():
    conn = None
    try:
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        cursor = conn.cursor()

        # 1. Create Table
        print("Creating tbl_product_categories...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tbl_product_categories (
                id INT AUTO_INCREMENT PRIMARY KEY,
                item_id INT NOT NULL,
                category_id INT NOT NULL,
                FOREIGN KEY (item_id) REFERENCES tbl_item(item_id) ON DELETE CASCADE,
                FOREIGN KEY (category_id) REFERENCES tbl_category(category_id) ON DELETE CASCADE,
                UNIQUE KEY unique_item_cat (item_id, category_id)
            )
        """)
        
        # 2. Migrate Data
        print("Migrating existing category data...")
        cursor.execute("SELECT item_id, category_id FROM tbl_item WHERE category_id IS NOT NULL")
        items = cursor.fetchall()
        
        count = 0
        for item_id, category_id in items:
            # Insert if not exists (IGNORE)
            cursor.execute("""
                INSERT IGNORE INTO tbl_product_categories (item_id, category_id)
                VALUES (%s, %s)
            """, (item_id, category_id))
            count += 1
            
        conn.commit()
        print(f"Migration complete. Processed {count} items.")
        
    except Exception as e:
        print(f"Error: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    migrate_categories()

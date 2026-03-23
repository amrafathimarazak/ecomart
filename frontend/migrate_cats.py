import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def migrate():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        
        # 1. Ensure image_url exists in tbl_category
        cursor.execute("DESCRIBE tbl_category")
        cols = [c[0] for c in cursor.fetchall()]
        if 'image_url' not in cols:
            print("Adding image_url to tbl_category...")
            cursor.execute("ALTER TABLE tbl_category ADD COLUMN image_url VARCHAR(255) DEFAULT NULL")
        
        # 2. Ensure tbl_subcategory exists
        cursor.execute("SHOW TABLES LIKE 'tbl_subcategory'")
        if not cursor.fetchone():
            print("Creating tbl_subcategory...")
            cursor.execute("""
                CREATE TABLE tbl_subcategory (
                    subcat_id INT AUTO_INCREMENT PRIMARY KEY,
                    category_id INT NOT NULL,
                    subcat_name VARCHAR(100) NOT NULL,
                    image_url VARCHAR(255),
                    FOREIGN KEY (category_id) REFERENCES tbl_category(category_id) ON DELETE CASCADE
                )
            """)
        
        conn.commit()
        print("Database migration successful.")
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    migrate()

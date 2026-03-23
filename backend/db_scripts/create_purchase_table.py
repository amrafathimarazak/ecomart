import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def create_table():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tbl_purchase (
                purchase_id INT AUTO_INCREMENT PRIMARY KEY,
                item_id INT NOT NULL,
                vendor_id INT,
                quantity INT NOT NULL,
                purchase_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                status VARCHAR(50) DEFAULT 'completed',
                FOREIGN KEY (item_id) REFERENCES tbl_item(item_id),
                FOREIGN KEY (vendor_id) REFERENCES tbl_vendor(vendor_id)
            )
        """)
        conn.commit()
        print("Table 'tbl_purchase' created successfully.")
    except Exception as e:
        print(f"Error creating table: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    create_table()

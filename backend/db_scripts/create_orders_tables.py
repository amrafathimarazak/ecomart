import mysql.connector

def create_order_tables():
    config = {
        'host': 'localhost',
        'user': 'root',
        'password': 'ecomart@1979',
        'database': 'ecomart'
    }

    try:
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()

        # Create tbl_order_master
        order_master_query = """
        CREATE TABLE IF NOT EXISTS tbl_order_master (
            order_id INT AUTO_INCREMENT PRIMARY KEY,
            customer_id INT NOT NULL,
            total_amount DECIMAL(10, 2) NOT NULL,
            payment_mode VARCHAR(50) DEFAULT 'CASH',
            status VARCHAR(50) DEFAULT 'Pending',
            shipping_address TEXT NOT NULL,
            order_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES tbl_login(login_id) ON DELETE CASCADE
        )
        """
        cursor.execute(order_master_query)
        print("tbl_order_master checked/created successfully.")

        # Create tbl_order_details
        order_details_query = """
        CREATE TABLE IF NOT EXISTS tbl_order_details (
            detail_id INT AUTO_INCREMENT PRIMARY KEY,
            order_id INT NOT NULL,
            item_id INT NOT NULL,
            quantity INT NOT NULL,
            price_at_purchase DECIMAL(10, 2) NOT NULL,
            FOREIGN KEY (order_id) REFERENCES tbl_order_master(order_id) ON DELETE CASCADE,
            FOREIGN KEY (item_id) REFERENCES tbl_item(item_id) ON DELETE CASCADE
        )
        """
        cursor.execute(order_details_query)
        print("tbl_order_details checked/created successfully.")

        conn.commit()

    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    create_order_tables()


import pymysql
import os
from dotenv import load_dotenv

# Load .env
load_dotenv('.env')

def create_feedback_table():
    try:
        connection = pymysql.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart'),
            cursorclass=pymysql.cursors.DictCursor
        )
        
        with connection.cursor() as cursor:
            # Create tbl_feedback
            sql = """
            CREATE TABLE IF NOT EXISTS tbl_feedback (
                feedback_id INT AUTO_INCREMENT PRIMARY KEY,
                customer_id INT NOT NULL,
                rating INT NOT NULL CHECK (rating >= 1 AND rating <= 5),
                message TEXT,
                feedback_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES tbl_customer(customer_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
            cursor.execute(sql)
            print("Table 'tbl_feedback' created successfully (or already exists).")
            
        connection.commit()
        connection.close()

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    create_feedback_table()

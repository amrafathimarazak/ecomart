import mysql.connector
import os
from dotenv import load_dotenv

backend_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(backend_dir, '.env'))

def update_image():
    try:
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        cursor = conn.cursor()
        
        # Update image for product 37
        # The filename based on listing seems to be:
        new_image = "bamboo_toothbrush.jpg"
        
        cursor.execute("UPDATE tbl_item SET item_image = %s WHERE item_id = 37", (new_image,))
        conn.commit()
        print(f"Updated product 37 image to: {new_image}")
        
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    update_image()

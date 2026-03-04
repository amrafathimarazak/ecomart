import shutil
import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '../backend/.env'))

def copy_and_update():
    # Source: Latest artifact
    # Note: I need to use the absolute path from the previous turn's list_dir
    src = r"C:\Users\HP\.gemini\antigravity\brain\5bb5bbe2-6935-4308-a15f-b373676956b7\media__1771312339959.png"
    
    # Destination
    dest_dir = os.path.join(os.path.dirname(__file__), '../backend/static/uploads/products')
    if not os.path.exists(dest_dir):
        os.makedirs(dest_dir)
        
    dest_filename = "haakaa_brush.png"
    dest = os.path.join(dest_dir, dest_filename)
    
    try:
        shutil.copy2(src, dest)
        print(f"Copied {src} to {dest}")
        
        # Update DB
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'ecomart@1979'),
            database=os.getenv('DB_NAME', 'ecomart')
        )
        cursor = conn.cursor()
        cursor.execute("UPDATE tbl_item SET item_image = %s WHERE item_name LIKE %s", (dest_filename, '%Haakaa%'))
        conn.commit()
        print("Updated database record.")
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    copy_and_update()


import mysql.connector
from db_config import db_config

def list_users():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM tbl_login")
        users = cursor.fetchall()
        
        print("\n=== REGISTERED USERS ===")
        print(f"{'ID':<5} {'Email':<30} {'Password':<20} {'Type':<10}")
        print("-" * 65)
        for user in users:
            print(f"{user['login_id']:<5} {user['email']:<30} {user['password']:<20} {user['logintype']:<10}")
        print("-" * 65)
        
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    list_users()

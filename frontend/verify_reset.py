
import mysql.connector
import sys
import os
import json

# Add backend to path to import db_config
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))

try:
    from db_config import db_config
except ImportError:
    db_config = {
        'host': 'localhost',
        'user': 'root',
        'password': 'ecomart@1979',
        'database': 'ecomart'
    }

def inspect_user():
    print("--- DIAGNOSTIC START ---")
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        email = "amrafathimarazak@gmail.com"
        print(f"Searching for: {email}")
        
        cursor.execute("SELECT * FROM tbl_login WHERE email = %s", (email,))
        user = cursor.fetchone()
        
        if not user:
            print("CRITICAL: User NOT FOUND")
        else:
            print(f"ID: {user['login_id']}")
            print(f"Email: {user['email']}")
            print(f"Stored Password: '{user['password']}'")
            print(f"Logintype: {user['logintype']}")
            
            # Check length and hidden chars
            print(f"Password Length: {len(user['password'])}")
            print(f"Password Bytes: {list(user['password'].encode('utf-8'))}")
            
            # Simple check
            if user['password'] == '12345678':
                print("VERIFICATION: Password matches '12345678' exactly.")
            else:
                print("VERIFICATION: Password DOES NOT MATCH '12345678'.")
        
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Database Error: {e}")
    print("--- DIAGNOSTIC END ---")

if __name__ == "__main__":
    inspect_user()

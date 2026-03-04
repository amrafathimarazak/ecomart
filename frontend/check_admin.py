import pymysql
import os

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

try:
    conn = pymysql.connect(**db_config)
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM tbl_login WHERE logintype = 'admin'")
    admins = cursor.fetchall()
    
    if admins:
        print("Admin users found:")
        for a in admins:
            print(a)
    else:
        print("No admin users found.")
        # Create one
        print("Creating default admin: admin@ecomart.com / admin123")
        cursor.execute("INSERT INTO tbl_login (email, password, logintype) VALUES ('admin@ecomart.com', 'admin123', 'admin')")
        conn.commit()
    
    # Check for Staff
    cursor.execute("SELECT * FROM tbl_login WHERE logintype = 'staff'")
    staff = cursor.fetchall()
    if staff:
        print("Staff users found:")
        for s in staff:
            print(s)
            
    conn.close()

except Exception as e:
    print(f"Error: {e}")

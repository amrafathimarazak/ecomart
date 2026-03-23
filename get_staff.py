import mysql.connector

db_config = {
    "host": "localhost", 
    "user": "root", 
    "password": "ecomart@1979", 
    "database": "ecomart"
}

try:
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT staff_fname, staff_lname, email, password, designation FROM tbl_staff")
    staff = cursor.fetchall()
    
    if not staff:
        print("No staff members found in the database.")
    else:
        print("--- Staff Members ---")
        for s in staff:
            name = f"{s.get('staff_fname', '')} {s.get('staff_lname', '')}".strip()
            print(f"Name: {name} | Email: {s.get('email')} | Password: {s.get('password')} | Role: {s.get('designation')}")

except Exception as e:
    print("Error connecting to the database or running query:", e)
finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()

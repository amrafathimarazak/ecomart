import mysql.connector

try:
    conn = mysql.connector.connect(host='localhost', user='root', password='ecomart@1979', database='ecomart')
    cursor = conn.cursor()
    print("\n--- Let's do a simple insert ---")
    cursor.execute("INSERT INTO tbl_login (email, password, logintype) VALUES ('fastdeliveries@test.com', 'test', 'courier')")
    login_id = cursor.lastrowid
    
    # columns: ['courier_id', 'staff_id', 'email', 'courier_name', 'courier_addr', 'courier_ph', 'login_id']
    cursor.execute("""
        INSERT INTO tbl_courier (staff_id, email, courier_name, courier_addr, courier_ph, login_id) 
        VALUES (1, 'fastdeliveries@test.com', 'Rapid Delivery Bros', '123 Fake Street', '4567890123', %s)
    """, (login_id,))
    
    conn.commit()
    print("Test courier added successfully!")
except Exception as e:
    print("Error:", e)
finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()

import pymysql
import os

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

data = {
    'firstName': 'Amra',
    'lastName': 'Razak',
    'email': 'amrafathimarazak@gmail.com',
    'password': 'password123',
    'phone': '09847215125',
    'address': 'Mookkada (h) s.vallam ,reyounpuram ,',
    'pin': '683543'
}

try:
    conn = pymysql.connect(**db_config)
    cursor = conn.cursor()
    
    print(f"Attempting to register: {data['email']}")
    
    # 1. Check if email exists in tbl_login
    cursor.execute("SELECT * FROM tbl_login WHERE email = %s", (data['email'],))
    existing = cursor.fetchone()
    if existing:
        print(f"WARNING: Email already exists in tbl_login! ID: {existing}")
        # Cleanup for testing?
        # print("Deleting existing login for debugging...")
        # cursor.execute("DELETE FROM tbl_login WHERE email = %s", (data['email'],))
        # conn.commit()
    
    # 2. Simulate Insertion
    try:
        # Insert tbl_login
        if not existing:
            print("Inserting into tbl_login...")
            cursor.execute(
                "INSERT INTO tbl_login (email, password, logintype) VALUES (%s, %s, 'customer')",
                (data['email'], data['password'])
            )
            login_id = cursor.lastrowid
            print(f"Login ID created: {login_id}")
        else:
            login_id = existing[0] # tuple index 0 might be id? dict cursor? wait default is tuple
            # actually we used default cursor here which returns tuples. login_id is usually first col.
            # let's assume it is.
            login_id = existing[0]

        # Insert tbl_customer
        print("Inserting into tbl_customer...")
        print(f"Values: login_id={login_id}, fname={data['firstName']}, lname={data['lastName']}, phone={data['phone']}, addr={data['address']}, pin={data['pin']}")
        
        sql_cust = """
            INSERT INTO tbl_customer 
            (login_id, cust_fname, cust_lname, cust_mail, cust_phone, cust_address, cust_pin, createdat) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
        """
        cursor.execute(sql_cust, (
            login_id, 
            data['firstName'], 
            data['lastName'], 
            data['email'], 
            data['phone'],
            data['address'],
            data['pin']
        ))
        print("SUCCESS: Customer inserted successfully!")
        conn.rollback() # Rollback to not actually spam DB, just wanted to test constraints
        print("Rolled back simulation.")

    except Exception as inner_e:
        print(f"!!! INSERTION ERROR !!!: {inner_e}")

    conn.close()

except Exception as e:
    print(f"Connection Error: {e}")

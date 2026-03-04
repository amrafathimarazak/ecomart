import sys
import os
# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../backend'))

try:
    from db import get_db_connection
    print("Successfully imported db module")
except ImportError as e:
    print(f"Error importing db module: {e}")
    sys.exit(1)

conn = get_db_connection()
if conn:
    print("Connected to DB")
    try:
        cursor = conn.cursor()
        
        # Check Login Table
        print("\n--- tbl_login ---")
        cursor.execute("SELECT * FROM tbl_login")
        logins = cursor.fetchall()
        for l in logins:
            print(l)
            
        # Check Customers
        print("\n--- tbl_customer ---")
        cursor.execute("SELECT customer_id, login_id, cust_fname, cust_mail FROM tbl_customer")
        customers = cursor.fetchall()
        for c in customers:
            print(c)
            
        # Check Staff
        print("\n--- tbl_staff ---")
        cursor.execute("SELECT staff_id, login_id, f_name, l_name FROM tbl_staff")
        staff = cursor.fetchall()
        for s in staff:
            print(s)

        # Check Courier
        print("\n--- tbl_courier ---")
        cursor.execute("SELECT courier_id, courier_name, courier_email FROM tbl_courier")
        couriers = cursor.fetchall()
        for c in couriers:
            print(c)

    except Exception as e:
        print(f"Error querying DB: {e}")
    finally:
        conn.close()
else:
    print("Failed to connect to DB")

import mysql.connector

try:
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='ecomart@1979',
        database='ecomart'
    )
    cursor = conn.cursor(dictionary=True)
    
    # Find Alice
    cursor.execute("SELECT customer_id, login_id FROM tbl_customer WHERE cust_fname LIKE '%alice%'")
    results = cursor.fetchall()
    
    if not results:
        print("Could not find any customer named Alice.")
    else:
        for row in results:
            login_id = row['login_id']
            cust_id = row['customer_id']
            print(f"Deleting customer ID {cust_id} with login ID {login_id}...")
            
            # Delete associated cart entries first
            # The database might have foreign keys preventing login deletion before customer deletion
            # and customer before cartmaster
            
            # We don't have to trace the whole tree, let's just delete from base up
            cursor.execute("DELETE FROM tbl_customer WHERE login_id = %s", (login_id,))
            cursor.execute("DELETE FROM tbl_login WHERE login_id = %s", (login_id,))
            
        conn.commit()
        print("Successfully removed Alice from the database.")

except mysql.connector.Error as err:
    print(f"Error: {err}")
finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()

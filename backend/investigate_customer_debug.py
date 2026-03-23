import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def investigate_customer():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        print("--- All Customers ---")
        cursor.execute("SELECT customer_id, cust_fname, cust_lname, email_id FROM tbl_customer")
        customers = cursor.fetchall()
        for c in customers:
            print(f"ID: {c['customer_id']}, Name: {c['cust_fname']} {c['cust_lname']}, Email: {c['email_id']}")
            
        print("\n--- Orders summary for these names ---")
        cursor.execute("""
            SELECT cm.cart_id, c.cust_fname, c.cust_lname 
            FROM tbl_cartmaster cm 
            JOIN tbl_customer c ON cm.customer_id = c.customer_id 
            WHERE c.cust_fname LIKE 'Ann%' OR c.cust_lname LIKE 'Ldh%' OR c.cust_lname LIKE 'Eldho%'
        """)
        orders = cursor.fetchall()
        for o in orders:
            print(f"Cart ID: {o['cart_id']}, Name in Order: {o['cust_fname']} {o['cust_lname']}")

        conn.close()
    except Exception as e:
        print(f"Main Error: {e}")

if __name__ == "__main__":
    investigate_customer()

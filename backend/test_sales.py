import mysql.connector
import datetime

db_config = {'host': 'localhost', 'user': 'root', 'password': 'ecomart@1979', 'database': 'ecomart'}
conn = mysql.connector.connect(**db_config)
cursor = conn.cursor(dictionary=True)

try:
    for period in ['all', 'daily', 'weekly', 'monthly']:
        base_query = "SELECT SUM(totalamount) as total FROM tbl_cartmaster WHERE status != 'Cancelled'"
        count_query = "SELECT COUNT(*) as count FROM tbl_cartmaster WHERE status = 'Delivered'"
        list_query = """
            SELECT cm.cart_id as order_id, cm.totalamount as amount, cm.createddate as date, 
                   CONCAT(c.cust_fname, ' ', c.cust_lname) as customer
            FROM tbl_cartmaster cm
            JOIN tbl_customer c ON cm.customer_id = c.customer_id
            WHERE cm.status = 'Delivered'
        """
        if period == 'daily':
            date_filter = " AND DATE(cm.createddate) = CURDATE()"
            base_query += " AND DATE(createddate) = CURDATE()"
            count_query += " AND DATE(createddate) = CURDATE()"
            list_query += date_filter
        list_query += " ORDER BY cm.createddate DESC LIMIT 50"
        
        print(f"Executing {period} base: {base_query}")
        cursor.execute(base_query)
        result = cursor.fetchone()
        total_sales = result['total'] if result and result['total'] else 0.0
        
        print(f"Executing {period} list: {list_query}")
        cursor.execute(list_query)
        delivered_list_raw = cursor.fetchall()
        
        delivered_list = []
        for order in delivered_list_raw:
            delivered_list.append({
                'order_id': order['order_id'],
                'amount': float(order['amount']) if order['amount'] else 0.0,
                'date': str(order['date']) if order['date'] else '',
                'customer': order['customer']
            })
        print(f"{period} SUCCESS. Total Sales: {total_sales}")
except Exception as e:
    import traceback
    traceback.print_exc()
finally:
    cursor.close()
    conn.close()

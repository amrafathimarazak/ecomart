import mysql.connector
import sys

db_config = {'host': 'localhost', 'user': 'root', 'password': 'ecomart@1979', 'database': 'ecomart'}
conn = mysql.connector.connect(**db_config)
cursor = conn.cursor(dictionary=True)

period = 'all'

base_query = "SELECT SUM(totalamount) as total FROM tbl_cartmaster WHERE status = 'Delivered'"
count_query = "SELECT COUNT(*) as count FROM tbl_cartmaster WHERE status = 'Delivered'"
list_query = """
    SELECT cm.cart_id as order_id, cm.totalamount as amount, cm.createddate as date, 
           CONCAT(c.cust_fname, ' ', c.cust_lname) as customer
    FROM tbl_cartmaster cm
    JOIN tbl_customer c ON cm.customer_id = c.customer_id
    WHERE cm.status = 'Delivered'
"""

list_query += " ORDER BY cm.createddate DESC LIMIT 50"

try:
    print('Testing base_query...')
    cursor.execute(base_query)
    result = cursor.fetchone()
    total_sales = result['total'] if result and result['total'] else 0.0
    print('total_sales:', total_sales, type(total_sales))
    
    print('Testing count_query...')
    cursor.execute(count_query)
    cnt_result = cursor.fetchone()
    delivered_orders = cnt_result['count'] if cnt_result else 0
    print('delivered_orders:', delivered_orders)
    
    print('Testing list_query...')
    cursor.execute(list_query)
    delivered_list_raw = cursor.fetchall()
    print('delivered_list_raw size:', len(delivered_list_raw))
    
    # Try the JSON parsing simulation
    delivered_list = []
    for order in delivered_list_raw:
        delivered_list.append({
            'order_id': order['order_id'],
            'amount': float(order['amount']) if order['amount'] else 0.0,
            'date': str(order['date']) if order['date'] else '',
            'customer': order['customer']
        })
    print('OK, no serialization issues. Everything works!')

except Exception as e:
    import traceback
    traceback.print_exc()
finally:
    cursor.close()
    conn.close()

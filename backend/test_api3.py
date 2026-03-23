import mysql.connector
import json
import traceback
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '.'))

from config import db_config

def test_api():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        status_filter = 'all'
        period = 'all'

        base_query = "SELECT SUM(totalamount) as total FROM tbl_cartmaster WHERE 1=1"
        count_query = "SELECT COUNT(*) as count FROM tbl_cartmaster WHERE 1=1"
        list_query = """
            SELECT cm.cart_id as order_id, cm.totalamount as amount, cm.createddate as date, 
                   CONCAT(c.cust_fname, ' ', c.cust_lname) as customer
            FROM tbl_cartmaster cm
            JOIN tbl_customer c ON cm.customer_id = c.customer_id
            WHERE 1=1
        """
        
        time_query = """
            SELECT DATE(createddate) as date_val, SUM(totalamount) as daily_total
            FROM tbl_cartmaster
            WHERE 1=1
        """
        category_query = """
            SELECT cat.category_name, SUM(cc.price * cc.quantity) as category_total
            FROM tbl_cartchild cc
            JOIN tbl_cartmaster cm ON cc.cart_id = cm.cart_id
            JOIN tbl_item i ON cc.item_id = i.item_id
            JOIN tbl_category cat ON i.category_id = cat.category_id
            WHERE 1=1
        """
        
        if status_filter != 'all':
            status_sql = f" AND status = '{status_filter}'"
            base_query += status_sql
            count_query += status_sql
            time_query += status_sql
            list_query += f" AND cm.status = '{status_filter}'"
            category_query += f" AND cm.status = '{status_filter}'"
        else:
            status_sql = " AND status = 'Delivered'"
            base_query += status_sql
            count_query += status_sql
            time_query += status_sql
            list_query += " AND cm.status = 'Delivered'"
            category_query += " AND cm.status = 'Delivered'"

        time_query += " GROUP BY DATE(createddate) ORDER BY DATE(createddate) ASC"
        category_query += " GROUP BY cat.category_id, cat.category_name ORDER BY category_total DESC"
        list_query += " ORDER BY cm.createddate DESC LIMIT 50"

        print("Executing base_query:", base_query)
        cursor.execute(base_query)
        print("Done base_query")
        
        print("Executing count_query:", count_query)
        cursor.execute(count_query)
        print("Done count_query")
        
        print("Executing list_query:", list_query)
        cursor.execute(list_query)
        print("Done list_query")
        
        print("Executing time_query:", time_query)
        cursor.execute(time_query)
        print("Done time_query")
        
        print("Executing category_query:", category_query)
        cursor.execute(category_query)
        print("Done category_query")
        
        print("ALL QUERIES OK")

    except Exception as e:
        print("ERROR:")
        traceback.print_exc()

test_api()

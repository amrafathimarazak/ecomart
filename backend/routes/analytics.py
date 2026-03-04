from flask import Blueprint, jsonify
from db import get_db_connection
import datetime

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/api/admin/analytics', methods=['GET'])
def get_analytics():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        
        # 1. Total Sales Over Time (Last 6 Months)
        # We group by year and month from tbl_cartmaster where status is Shipped/Delivered
        six_months_ago = datetime.date.today() - datetime.timedelta(days=180)
        sales_query = """
            SELECT 
                DATE_FORMAT(createddate, '%Y-%m') as month,
                SUM(totalamount) as total_sales
            FROM tbl_cartmaster
            WHERE createddate >= %s AND status != 'Cancelled'
            GROUP BY DATE_FORMAT(createddate, '%Y-%m')
            ORDER BY month ASC
        """
        cursor.execute(sales_query, (six_months_ago,))
        sales_data = cursor.fetchall()

        # 2. Top 5 Selling Products (All Time)
        top_products_query = """
            SELECT 
                i.item_name,
                SUM(cc.quantity) as total_sold
            FROM tbl_cartchild cc
            JOIN tbl_cartmaster cm ON cc.cart_id = cm.cart_id
            JOIN tbl_item i ON cc.item_id = i.item_id
            WHERE cm.status != 'Cancelled'
            GROUP BY cc.item_id, i.item_name
            ORDER BY total_sold DESC
            LIMIT 5
        """
        cursor.execute(top_products_query)
        top_products = cursor.fetchall()

        # 3. User Growth (New Customers Last 6 Months)
        # Using tbl_login for simple creation tracking (assuming logintype='customer')
        # Wait, tbl_login doesn't have a created_at timestamp in the schema output. 
        # Let's count total active customers vs total staff as a simple pie chart instead.
        
        cursor.execute("SELECT COUNT(*) as count FROM tbl_customer")
        total_customers = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM tbl_staff")
        total_staff = cursor.fetchone()['count']
        
        user_distribution = [
            {'name': 'Customers', 'value': total_customers},
            {'name': 'Staff', 'value': total_staff}
        ]

        return jsonify({
            'sales_trend': sales_data,
            'top_products': top_products,
            'user_distribution': user_distribution
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        conn.close()

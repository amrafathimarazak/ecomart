from flask import Blueprint, request, jsonify
from db import get_db_connection
from utils.email import send_order_confirmation_email, send_order_shipped_email, send_order_cancelled_email

orders_bp = Blueprint('orders', __name__)

@orders_bp.route('/api/orders', methods=['POST'])
def place_order():
    data = request.get_json()
    
    # Expecting: customer_id, cart_items, total_amount, payment_mode
    customer_id = data.get('customer_id')
    cart_items = data.get('cart_items')
    total_amount = data.get('total_amount')
    payment_mode = data.get('payment_mode', 'cash')
    
    if not customer_id or not cart_items:
        return jsonify({'error': 'Missing required order data'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor()
        
        # 1. Create Cart Master
        sql_master = """
            INSERT INTO tbl_cartmaster (customer_id, createddate, totalamount, status)
            VALUES (%s, NOW(), %s, 'ordered')
        """
        cursor.execute(sql_master, (customer_id, total_amount))
        cart_id = cursor.lastrowid

        # 2. Create Cart Children and Update Stock
        sql_child = """
            INSERT INTO tbl_cartchild (cart_id, item_id, quantity, price)
            VALUES (%s, %s, %s, %s)
        """
        sql_update_stock = """
            UPDATE tbl_item SET item_stock = item_stock - %s 
            WHERE item_id = %s AND item_stock >= %s
        """

        for item in cart_items:
            # Check/Update Stock first
            cursor.execute(sql_update_stock, (item['quantity'], item['item_id'], item['quantity']))
            
            if cursor.rowcount == 0:
                conn.rollback()
                return jsonify({'error': f"Insufficient stock for item ID {item['item_id']}"}), 400
            
            # Insert Child
            price = item.get('item_price', 0)
            cursor.execute(sql_child, (cart_id, item['item_id'], item['quantity'], price))

        # 3. Create Payment Record
        sql_payment = """
            INSERT INTO tbl_payment (cart_id, payment_mode, payment_date, amount)
            VALUES (%s, %s, NOW(), %s)
        """
        cursor.execute(sql_payment, (cart_id, payment_mode, total_amount))

        # 4. Fetch User Details for Email
        cursor.execute("""
            SELECT l.email, IFNULL(c.cust_fname, 'Customer') as fname
            FROM tbl_login l
            JOIN tbl_customer c ON l.login_id = c.login_id
            WHERE c.customer_id = %s
        """, (customer_id,))
        user_info = cursor.fetchone()

        conn.commit()

        # Send Confirmation Email (Async)
        if user_info:
            send_order_confirmation_email(
                user_email=user_info[0], 
                user_name=user_info[1], 
                order_id=cart_id, 
                total_amount=total_amount
            )

        return jsonify({'message': 'Order placed successfully', 'order_id': cart_id}), 201

    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        conn.close()

@orders_bp.route('/api/customer/orders', methods=['GET'])
def get_customer_orders():
    customer_id = request.args.get('customer_id')
    if not customer_id:
        return jsonify({'error': 'Missing customer_id'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        sql = """
            SELECT 
                cm.cart_id AS order_id, 
                cm.createddate AS date, 
                cm.totalamount AS total, 
                cm.status
            FROM tbl_cartmaster cm
            WHERE cm.customer_id = %s
            ORDER BY cm.createddate DESC
        """
        cursor.execute(sql, (customer_id,))
        orders = cursor.fetchall()
        return jsonify(orders), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        conn.close()

@orders_bp.route('/api/admin/orders', methods=['GET'])
def get_all_orders():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        sql = """
            SELECT 
                cm.cart_id AS order_id, 
                cm.createddate AS date, 
                cm.totalamount AS total, 
                cm.status,
                c.cust_fname,
                c.cust_lname
            FROM tbl_cartmaster cm
            LEFT JOIN tbl_customer c ON cm.customer_id = c.customer_id
            ORDER BY cm.createddate DESC
        """
        cursor.execute(sql)
        orders = cursor.fetchall()
        return jsonify(orders), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        conn.close()

@orders_bp.route('/api/orders/update-status', methods=['POST'])
def update_order_status():
    data = request.get_json()
    order_id = data.get('order_id')
    new_status = data.get('status')
    
    if not order_id or not new_status:
        return jsonify({'error': 'Missing required fields'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        
        # Get old status and user info for email
        sql_info = """
            SELECT cm.status, l.email, c.cust_fname 
            FROM tbl_cartmaster cm
            JOIN tbl_customer c ON cm.customer_id = c.customer_id
            JOIN tbl_login l ON c.login_id = l.login_id
            WHERE cm.cart_id = %s
        """
        cursor.execute(sql_info, (order_id,))
        order_info = cursor.fetchone()
        
        if not order_info:
            return jsonify({'error': 'Order not found'}), 404

        old_status = order_info['status']

        sql = "UPDATE tbl_cartmaster SET status = %s WHERE cart_id = %s"
        cursor.execute(sql, (new_status, order_id))
        conn.commit()
        
        # Send Email if status changed to Shipped
        if old_status != 'Shipped' and new_status == 'Shipped':
            send_order_shipped_email(
                user_email=order_info['email'],
                user_name=order_info['cust_fname'] or 'Customer',
                order_id=order_id
            )

        return jsonify({'message': 'Order status updated successfully'}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        conn.close()

@orders_bp.route('/api/orders/cancel', methods=['POST'])
def cancel_order():
    data = request.get_json()
    order_id = data.get('order_id')
    reason = data.get('reason')
    
    if not order_id or not reason:
        return jsonify({'error': 'Missing required fields for cancellation'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        
        # Cancellable only if order hasn't shipped yet
        CANCELLABLE_STATUSES = ('ordered', 'Processing')
        cursor.execute("""
            SELECT cm.status, p.payment_mode
            FROM tbl_cartmaster cm
            LEFT JOIN tbl_payment p ON cm.cart_id = p.cart_id
            WHERE cm.cart_id = %s
        """, (order_id,))
        order = cursor.fetchone()
        
        if not order:
            return jsonify({'error': 'Order not found'}), 404
            
        if order['status'] not in CANCELLABLE_STATUSES:
            return jsonify({'error': f"Cancellation is not possible once an order has been shipped. Current status: {order['status']}"}), 400
            
        # 1. Update status and save reason
        update_sql = "UPDATE tbl_cartmaster SET status = 'Cancelled', cancel_reason = %s WHERE cart_id = %s"
        cursor.execute(update_sql, (reason, order_id))
        
        # 2. Restore item stock
        cursor.execute("SELECT item_id, quantity FROM tbl_cartchild WHERE cart_id = %s", (order_id,))
        cart_items = cursor.fetchall()
        
        restore_sql = "UPDATE tbl_item SET item_stock = item_stock + %s WHERE item_id = %s"
        for item in cart_items:
            cursor.execute(restore_sql, (item['quantity'], item['item_id']))
            
        # Get user info for email
        cursor.execute("""
            SELECT l.email, c.cust_fname 
            FROM tbl_cartmaster cm
            JOIN tbl_customer c ON cm.customer_id = c.customer_id
            JOIN tbl_login l ON c.login_id = l.login_id
            WHERE cm.cart_id = %s
        """, (order_id,))
        user_info = cursor.fetchone()

        conn.commit()

        # Send Cancellation Email
        if user_info:
            send_order_cancelled_email(
                user_email=user_info['email'],
                user_name=user_info['cust_fname'] or 'Customer',
                order_id=order_id
            )

        payment_mode = order.get('payment_mode', 'cash')
        return jsonify({
            'message': 'Order cancelled successfully',
            'payment_mode': payment_mode  # So frontend can show refund note for card payments
        }), 200
        
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        conn.close()

@orders_bp.route('/api/orders/track/<int:order_id>', methods=['GET'])
def track_order(order_id):
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        # Get basic order info
        cursor.execute("SELECT status, createddate, totalamount FROM tbl_cartmaster WHERE cart_id = %s", (order_id,))
        order_info = cursor.fetchone()
        
        if not order_info:
            return jsonify({'error': 'Order not found'}), 404
            
        # Get delivery info
        cursor.execute("""
            SELECT d.status as delivery_status, d.assigndate, d.delivery_address, c.courier_name, c.courier_ph
            FROM tbl_delivery d
            LEFT JOIN tbl_courier c ON d.courier_id = c.courier_id
            WHERE d.cart_id = %s
        """, (order_id,))
        delivery_info = cursor.fetchone()
        
        # Get order items
        cursor.execute("""
            SELECT cc.item_id, cc.quantity, cc.price, i.item_name, i.item_image 
            FROM tbl_cartchild cc
            JOIN tbl_item i ON cc.item_id = i.item_id
            WHERE cc.cart_id = %s
        """, (order_id,))
        items = cursor.fetchall()
        
        return jsonify({
            'order': order_info,
            'delivery': delivery_info,
            'items': items
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        conn.close()

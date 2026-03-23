from flask import Blueprint, request, jsonify
from db import get_db_connection

delivery_bp = Blueprint('delivery', __name__)

@delivery_bp.route('/api/couriers', methods=['GET'])
def get_couriers():
    """Fetch all active courier partners for assignment."""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT courier_id, courier_name, courier_ph FROM tbl_courier")
        couriers = cursor.fetchall()
        return jsonify(couriers), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        conn.close()

@delivery_bp.route('/api/delivery/courier/<int:courier_id>', methods=['GET'])
def get_courier_deliveries(courier_id):
    """Fetch all deliveries assigned to a specific courier."""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        # We join with cartmaster and customer to get the full view of the order
        sql = """
            SELECT d.delivery_id, d.cart_id, d.assigndate, d.delivery_address, d.status as delivery_status,
                   cm.totalamount, cm.status as order_status,
                   c.cust_fname, c.cust_lname, c.cust_phone
            FROM tbl_delivery d
            JOIN tbl_cartmaster cm ON d.cart_id = cm.cart_id
            JOIN tbl_customer c ON cm.customer_id = c.customer_id
            WHERE d.courier_id = %s
            ORDER BY d.assigndate DESC
        """
        cursor.execute(sql, (courier_id,))
        deliveries = cursor.fetchall()
        return jsonify(deliveries), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        conn.close()

@delivery_bp.route('/api/delivery/update-status', methods=['POST'])
def update_delivery_status():
    data = request.get_json()
    delivery_id = data.get('delivery_id')
    new_status = data.get('status')
    
    if not delivery_id or not new_status:
        return jsonify({'error': 'Missing required fields'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        
        # Verify delivery exists
        cursor.execute("SELECT cart_id FROM tbl_delivery WHERE delivery_id = %s", (delivery_id,))
        delivery = cursor.fetchone()
        
        if not delivery:
            return jsonify({'error': 'Delivery not found'}), 404

        cart_id = delivery['cart_id']

        # Update delivery status
        sql = "UPDATE tbl_delivery SET status = %s WHERE delivery_id = %s"
        cursor.execute(sql, (new_status, delivery_id))
        
        # If Delivered, also update the main order status to Delivered
        if new_status == 'Delivered':
            cursor.execute("UPDATE tbl_cartmaster SET status = 'Delivered' WHERE cart_id = %s", (cart_id,))

        conn.commit()
        return jsonify({'message': 'Delivery status updated successfully'}), 200

    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        conn.close()

@delivery_bp.route('/api/delivery/courier/accept', methods=['POST'])
def courier_accept_job():
    data = request.get_json()
    delivery_id = data.get('delivery_id')
    
    if not delivery_id:
        return jsonify({'error': 'Missing delivery_id'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT cart_id FROM tbl_delivery WHERE delivery_id = %s", (delivery_id,))
        row = cursor.fetchone()
        
        if not row:
            return jsonify({'error': 'Delivery not found'}), 404
            
        cart_id = row['cart_id']
        cursor.execute("UPDATE tbl_delivery SET status = 'Out for Delivery' WHERE delivery_id = %s", (delivery_id,))
        cursor.execute("UPDATE tbl_cartmaster SET status = 'Out for Delivery' WHERE cart_id = %s", (cart_id,))
        conn.commit()
        return jsonify({'message': 'Job accepted and marked Out for Delivery'}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        conn.close()

@delivery_bp.route('/api/delivery/courier/deliver', methods=['POST'])
def courier_mark_delivered():
    data = request.get_json()
    delivery_id = data.get('delivery_id')
    
    if not delivery_id:
        return jsonify({'error': 'Missing delivery_id'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT cart_id FROM tbl_delivery WHERE delivery_id = %s", (delivery_id,))
        row = cursor.fetchone()
        
        if not row:
            return jsonify({'error': 'Delivery not found'}), 404
            
        cart_id = row['cart_id']
        cursor.execute("UPDATE tbl_delivery SET status = 'Delivered' WHERE delivery_id = %s", (delivery_id,))
        cursor.execute("UPDATE tbl_cartmaster SET status = 'Delivered' WHERE cart_id = %s", (cart_id,))
        conn.commit()
        return jsonify({'message': 'Order marked as Delivered'}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        conn.close()

from flask import Blueprint, jsonify, request
import mysql.connector

wishlist_bp = Blueprint('wishlist', __name__)

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

@wishlist_bp.route('/api/wishlist', methods=['GET'])
def get_wishlist():
    customer_id = request.args.get('customer_id')
    if not customer_id:
        return jsonify({'error': 'customer_id is required'}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
            SELECT 
                w.wishlist_id, 
                i.*
            FROM tbl_wishlist w
            JOIN tbl_item i ON w.item_id = i.item_id
            WHERE w.customer_id = %s
            ORDER BY w.addeddate DESC
        """
        cursor.execute(query, (customer_id,))
        items = cursor.fetchall()
        return jsonify(items)
    except Exception as e:
        print(f"Error fetching wishlist: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@wishlist_bp.route('/api/wishlist/toggle', methods=['POST'])
def toggle_wishlist():
    data = request.json
    customer_id = data.get('customer_id')
    item_id = data.get('item_id')

    if not customer_id or not item_id:
        return jsonify({'error': 'customer_id and item_id are required'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Check if already in wishlist
        cursor.execute("SELECT wishlist_id FROM tbl_wishlist WHERE customer_id = %s AND item_id = %s", (customer_id, item_id))
        existing = cursor.fetchone()

        if existing:
            # Remove from wishlist
            cursor.execute("DELETE FROM tbl_wishlist WHERE wishlist_id = %s", (existing[0],))
            conn.commit()
            return jsonify({'message': 'Removed from wishlist', 'status': 'removed'})
        else:
            # Add to wishlist
            cursor.execute("INSERT INTO tbl_wishlist (customer_id, item_id) VALUES (%s, %s)", (customer_id, item_id))
            conn.commit()
            return jsonify({'message': 'Added to wishlist', 'status': 'added'})
    except Exception as e:
        conn.rollback()
        print(f"Error toggling wishlist: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

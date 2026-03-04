from flask import Blueprint, request, jsonify
from db import get_db_connection

addresses_bp = Blueprint('addresses', __name__)

@addresses_bp.route('/api/addresses/<int:customer_id>', methods=['GET'])
def get_addresses(customer_id):
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM tbl_address WHERE customer_id = %s ORDER BY is_default DESC, created_at DESC", (customer_id,))
        addresses = cursor.fetchall()
        return jsonify(addresses), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        conn.close()

@addresses_bp.route('/api/addresses', methods=['POST'])
def add_address():
    data = request.get_json()
    customer_id = data.get('customer_id')
    address_line = data.get('address_line')
    pin_code = data.get('pin_code')
    is_default = data.get('is_default', False)

    if not all([customer_id, address_line, pin_code]):
        return jsonify({'error': 'Missing required fields (customer_id, address_line, pin_code)'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor()

        # If this is set to default, unset other defaults
        if is_default:
            cursor.execute("UPDATE tbl_address SET is_default = FALSE WHERE customer_id = %s", (customer_id,))

        cursor.execute("""
            INSERT INTO tbl_address (customer_id, address_line, pin_code, is_default, created_at)
            VALUES (%s, %s, %s, %s, NOW())
        """, (customer_id, address_line, pin_code, is_default))
        
        # If this is the only address, make it default automatically
        if cursor.rowcount == 1:
            cursor.execute("SELECT COUNT(*) FROM tbl_address WHERE customer_id = %s", (customer_id,))
            if cursor.fetchone()[0] == 1:
                 address_id = cursor.lastrowid
                 cursor.execute("UPDATE tbl_address SET is_default = TRUE WHERE address_id = %s", (address_id,))
        
        conn.commit()
        return jsonify({'message': 'Address added successfully', 'address_id': cursor.lastrowid}), 201

    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        conn.close()

@addresses_bp.route('/api/addresses/<int:address_id>', methods=['DELETE'])
def delete_address(address_id):
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tbl_address WHERE address_id = %s", (address_id,))
        
        if cursor.rowcount == 0:
            return jsonify({'error': 'Address not found or already deleted'}), 404
            
        conn.commit()
        return jsonify({'message': 'Address deleted successfully'}), 200

    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        conn.close()

@addresses_bp.route('/api/addresses/<int:address_id>/default', methods=['POST'])
def set_default_address(address_id):
    data = request.get_json()
    customer_id = data.get('customer_id')

    if not customer_id:
        return jsonify({'error': 'Missing customer_id'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor()
        # Reset all to false
        cursor.execute("UPDATE tbl_address SET is_default = FALSE WHERE customer_id = %s", (customer_id,))
        # Set new default
        cursor.execute("UPDATE tbl_address SET is_default = TRUE WHERE address_id = %s AND customer_id = %s", (address_id, customer_id))
        
        if cursor.rowcount == 0:
             conn.rollback()
             return jsonify({'error': 'Address not found for this customer'}), 404
             
        conn.commit()
        return jsonify({'message': 'Default address updated'}), 200

    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        conn.close()

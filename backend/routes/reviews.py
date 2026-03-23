from flask import Blueprint, request, jsonify
from db import get_db_connection

reviews_bp = Blueprint('reviews', __name__)

@reviews_bp.route('/api/reviews/<int:item_id>', methods=['GET'])
def get_reviews(item_id):
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        # Fetch reviews with customer names (filtering out hidden ones)
        sql = """
            SELECT r.review_id, r.rating, r.comment, r.created_at, 
                   c.cust_fname, c.cust_lname
            FROM tbl_review r
            JOIN tbl_customer c ON r.customer_id = c.customer_id
            WHERE r.item_id = %s AND (r.is_hidden = 0 OR r.is_hidden IS NULL)
            ORDER BY r.created_at DESC
        """
        cursor.execute(sql, (item_id,))
        reviews = cursor.fetchall()

        # Format dates and calculate stats
        total_rating = 0
        for r in reviews:
            r['created_at'] = r['created_at'].strftime("%Y-%m-%d %H:%M:%S") if r['created_at'] else None
            total_rating += r['rating']
            
        avg_rating = round(total_rating / len(reviews), 1) if reviews else 0

        return jsonify({
            'reviews': reviews,
            'average_rating': avg_rating,
            'total_reviews': len(reviews)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        conn.close()

@reviews_bp.route('/api/reviews', methods=['POST'])
def add_review():
    data = request.get_json()
    item_id = data.get('item_id')
    customer_id = data.get('customer_id')
    rating = data.get('rating')
    comment = data.get('comment', '')

    if not all([item_id, customer_id, rating]):
        return jsonify({'error': 'Missing required fields (item_id, customer_id, rating)'}), 400

    try:
        rating = int(rating)
        if not (1 <= rating <= 5):
            return jsonify({'error': 'Rating must be between 1 and 5'}), 400
    except ValueError:
        return jsonify({'error': 'Invalid rating format'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        
        # Verify purchase: Check if the customer has completed an order containing this item
        verify_sql = """
            SELECT cm.cart_id 
            FROM tbl_cartmaster cm
            JOIN tbl_cartchild cc ON cm.cart_id = cc.cart_id
            WHERE cm.customer_id = %s AND cc.item_id = %s AND cm.status IN ('Shipped', 'Delivered')
            LIMIT 1
        """
        cursor.execute(verify_sql, (customer_id, item_id))
        if not cursor.fetchone():
            return jsonify({'error': 'You can only review products you have purchased.'}), 403

        # Check if already reviewed by this customer
        check_sql = "SELECT review_id FROM tbl_review WHERE customer_id = %s AND item_id = %s"
        cursor.execute(check_sql, (customer_id, item_id))
        if cursor.fetchone():
            return jsonify({'error': 'You have already reviewed this product.'}), 400

        # Insert review
        insert_sql = """
            INSERT INTO tbl_review (item_id, customer_id, rating, comment, created_at)
            VALUES (%s, %s, %s, %s, NOW())
        """
        cursor.execute(insert_sql, (item_id, customer_id, rating, comment))
        conn.commit()
        
        return jsonify({'message': 'Review submitted successfully', 'review_id': cursor.lastrowid}), 201

    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        conn.close()

from flask import Blueprint, jsonify
from db import get_db_connection

products_bp = Blueprint('products', __name__)

@products_bp.route('/api/categories', methods=['GET'])
def get_categories():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        with conn.cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM tbl_category WHERE status = 'active'")
            categories = cursor.fetchall()
            return jsonify(categories), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@products_bp.route('/api/products', methods=['GET'])
def get_products():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cur = conn.cursor(dictionary=True)
        # Join with category to get category name if needed, usually just item info is enough for listing
        # Updated to fetch multiple categories
        query = """
            SELECT i.*, c.category_name, 
                   GROUP_CONCAT(DISTINCT pc.category_id) as category_ids_str,
                   COALESCE(AVG(r.rating), 0) as average_rating
            FROM tbl_item i 
            LEFT JOIN tbl_category c ON i.category_id = c.category_id
            LEFT JOIN tbl_product_categories pc ON i.item_id = pc.item_id
            LEFT JOIN tbl_review r ON i.item_id = r.item_id AND (r.is_hidden = 0 OR r.is_hidden IS NULL)
            GROUP BY i.item_id
        """
        cur.execute(query)
        products = cur.fetchall()
        
        # Post-process to list
        for p in products:
            if p.get('category_ids_str'):
                p['category_ids'] = [int(x) for x in str(p['category_ids_str']).split(',')]
            else:
                p['category_ids'] = [p['category_id']] if p.get('category_id') else []
                
        cur.close()
        return jsonify(products), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@products_bp.route('/api/products/<int:id>', methods=['GET'])
def get_product(id):
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM tbl_item WHERE item_id = %s", (id,))
        product = cur.fetchone()
        
        if product:
            # Fetch additional images
            cur.execute("SELECT image_url FROM tbl_product_images WHERE item_id = %s", (id,))
            product['images'] = [row['image_url'] for row in cur.fetchall()]
            
        cur.close()
        if product:
            return jsonify(product), 200
        else:
            return jsonify({'error': 'Product not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()


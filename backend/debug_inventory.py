
import mysql.connector
import json
import sys
from decimal import Decimal

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super(DecimalEncoder, self).default(obj)

def check_inventory():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        print("--- LAST_5_ITEMS_RAW ---")
        cursor.execute("SELECT item_id, item_name, item_stock, item_price FROM tbl_item ORDER BY item_id DESC LIMIT 5")
        items = cursor.fetchall()
        print(json.dumps(items, cls=DecimalEncoder, indent=2))

        print("\n--- STAFF_INVENTORY_QUERY_RESULT ---")
        query = """
            SELECT i.item_id, i.item_name, i.item_stock, 
                   GROUP_CONCAT(DISTINCT cat.category_name SEPARATOR ', ') as category_names_str
            FROM tbl_item i
            LEFT JOIN tbl_product_categories pc ON i.item_id = pc.item_id
            LEFT JOIN tbl_category cat ON pc.category_id = cat.category_id
            GROUP BY i.item_id
            ORDER BY i.item_stock ASC
        """
        cursor.execute(query)
        staff_items = cursor.fetchall()
        # sort by id desc to see latest
        staff_items.sort(key=lambda x: x['item_id'], reverse=True)
        # print first 5
        print(json.dumps(staff_items[:5], cls=DecimalEncoder, indent=2))
            
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
    finally:
        if 'conn' in locals() and conn.is_connected():
            conn.close()

if __name__ == "__main__":
    check_inventory()

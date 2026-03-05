from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import hmac
import hashlib
from datetime import timedelta
from functools import wraps
import mysql.connector
from flask_cors import CORS
from routes.products import products_bp
from routes.auth import auth_bp
from routes.orders import orders_bp
from routes.wishlist import wishlist_bp
from routes.reviews import reviews_bp
from routes.addresses import addresses_bp
from routes.analytics import analytics_bp
from routes.delivery import delivery_bp
from utils.email import init_mail

app = Flask(__name__)
CORS(app, supports_credentials=True)
app.register_blueprint(products_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(orders_bp)
app.register_blueprint(wishlist_bp)
app.register_blueprint(reviews_bp)
app.register_blueprint(addresses_bp)
app.register_blueprint(analytics_bp)
app.register_blueprint(delivery_bp)

# -----------------------------------------------------------------------
# SECRET KEY — must never change; Flask sessions are signed cookies, so
# the same key is required across restarts to keep sessions valid.
# -----------------------------------------------------------------------
app.secret_key = 'ecomart_secret_key_2026'

# -----------------------------------------------------------------------
# SESSION CONFIG
#  • SameSite=Lax  — allows cookies on same-site top-level navigations
#                    (the /auth/session-bridge GET redirect).  'None'
#                    would need Secure=True (HTTPS), which breaks on
#                    plain localhost and is what caused the original glitch.
#  • HttpOnly=True — cookie is invisible to JS (XSS protection).
#  • 7-day lifetime — users stay logged in across browser restarts.
# -----------------------------------------------------------------------
app.config.update(
    SESSION_COOKIE_SAMESITE='Lax',
    SESSION_COOKIE_SECURE=False,       # set True only when on HTTPS
    SESSION_COOKIE_HTTPONLY=True,
    PERMANENT_SESSION_LIFETIME=timedelta(days=7),
)

# Initialize Mail
init_mail(app)

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

# ========== ROLE-BASED DECORATOR ==========
def role_required(role):
    """Decorator to protect routes by user role"""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if 'login_id' not in session:
                flash('Please log in first.', 'danger')
                return redirect(url_for('login'))
            if session.get('logintype') != role:
                flash('You are not authorized to access this page.', 'danger')
                return redirect(url_for('login'))
            return f(*args, **kwargs)
        return wrapper
    return decorator

# ========== LOGIN / LOGOUT ==========
# Login route is now handled by routes/auth.py
# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     # ... legacy code removed to use API auth ...
#     return render_template('login.html')

@app.route('/auth/session-bridge')
def session_bridge():
    """Receives login_id + type + HMAC token from the React frontend,
    validates signature, creates the Flask session, then redirects to the dashboard."""
    login_id = request.args.get('login_id')
    logintype = request.args.get('type')
    token = request.args.get('token')

    if not login_id or not logintype or not token:
        flash('Invalid session bridge request.', 'danger')
        return redirect("http://localhost:5173/login")

    # Verify HMAC token: sign(login_id + ':' + logintype) using secret key
    expected = hmac.new(
        app.secret_key.encode(),
        f"{login_id}:{logintype}".encode(),
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(expected, token):
        flash('Unauthorized session bridge attempt.', 'danger')
        return redirect("http://localhost:5173/login")

    # Establish session
    import mysql.connector as _mc
    conn = _mc.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        cursor.execute("SELECT * FROM tbl_login WHERE login_id = %s", (login_id,))
        user = cursor.fetchone()
        if not user:
            flash('User not found.', 'danger')
            return redirect("http://localhost:5173/login")

        session.permanent = True
        session['login_id'] = user['login_id']
        session['logintype'] = user['logintype']
        session['email'] = user['email']

        if logintype == 'admin':
            session['admin_id'] = user['login_id']
            return redirect(url_for('admin_dashboard'))
        elif logintype == 'staff':
            cursor.execute("SELECT * FROM tbl_staff WHERE login_id = %s", (login_id,))
            staff = cursor.fetchone()
            if staff:
                session['staff_id'] = staff.get('staff_id')
                session['staff_name'] = f"{staff.get('f_name', '')} {staff.get('l_name', '')}"
                session['staff_designation'] = staff.get('destination')
            return redirect(url_for('staff_dashboard'))
        elif logintype == 'courier':
            cursor.execute("SELECT * FROM tbl_courier WHERE login_id = %s", (login_id,))
            courier = cursor.fetchone()
            if courier:
                session['courier_id'] = courier.get('courier_id')
                session['courier_name'] = courier.get('courier_name', 'Courier')
            return redirect(url_for('courier_dashboard'))
        else:
            return redirect("http://localhost:5173/")
    except Exception as e:
        flash(f'Session bridge error: {str(e)}', 'danger')
        return redirect("http://localhost:5173/login")
    finally:
        cursor.close()
        conn.close()

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect("http://localhost:5173/login?logout=1")

# ========== ADMIN ROUTES ==========
@app.route('/admin/dashboard')
@role_required('admin')
def admin_dashboard():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)

    cursor.execute("SELECT COUNT(*) AS count FROM tbl_customer")
    total_customers = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) AS count FROM tbl_staff")
    total_staff = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) AS count FROM tbl_item")
    total_products = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) AS count FROM tbl_vendor")
    total_vendors = cursor.fetchone()['count']

    cursor.close()
    conn.close()

    stats = {
        'customers': total_customers,
        'staff': total_staff,
        'products': total_products,
        'vendors': total_vendors
    }

    return render_template('admin/dashboard.html', stats=stats)

@app.route('/admin/staff')
@role_required('admin')
def admin_staff():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    cursor.execute("""
        SELECT s.*, l.email FROM tbl_staff s
        JOIN tbl_login l ON s.login_id = l.login_id
    """)
    staff_list = cursor.fetchall()
    
    # Fetch departments for the modal dropdown
    cursor.execute("SELECT * FROM tbl_department")
    departments = cursor.fetchall()
    
    cursor.close()
    conn.close()
    return render_template('admin/staff_manage.html', staff=staff_list, departments=departments)

@app.route('/admin/staff/add', methods=['POST'])
@role_required('admin')
def admin_add_staff():
    if request.method == 'POST':
        f_name = request.form.get('f_name')
        l_name = request.form.get('l_name')
        email = request.form.get('email')
        password = request.form.get('password')
        phone = request.form.get('phone')
        address = request.form.get('address', 'Not Provided') # Address field
        dept_id = request.form.get('dept_id')
        
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        try:
            # Get Department Name to store as Designation (based on previous DB schema usage)
            cursor.execute("SELECT dept_name FROM tbl_department WHERE dept_id = %s", (dept_id,))
            dept = cursor.fetchone()
            destination = dept['dept_name'] if dept else 'Staff'

            # 1. Create Login
            cursor.execute("INSERT INTO tbl_login (email, password, logintype) VALUES (%s, %s, 'staff')", (email, password))
            login_id = cursor.lastrowid
            
            # 2. Create Staff Profile (Fixing missing NO NULL fields: staff_addr, hiredate, staff_mail)
            cursor.execute(
                "INSERT INTO tbl_staff (login_id, f_name, l_name, staff_mail, staff_phone, staff_addr, destination, hiredate) VALUES (%s, %s, %s, %s, %s, %s, %s, CURDATE())", 
                (login_id, f_name, l_name, email, phone, address, destination)
            )
            
            conn.commit()
            flash('Staff member created successfully!', 'success')
        except Exception as e:
            conn.rollback()
            print(f"STAFF INSERT ERROR: {str(e)}")
            flash(f'Error creating staff: {str(e)}', 'danger')
        finally:
            cursor.close()
            conn.close()
            
        return redirect(url_for('admin_staff'))

@app.route('/admin/staff/edit', methods=['POST'])
@role_required('admin')
def admin_edit_staff():
    if request.method == 'POST':
        staff_id = request.form.get('staff_id')
        f_name = request.form.get('f_name')
        l_name = request.form.get('l_name')
        email = request.form.get('email')
        
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        
        try:
            # 1. Get Login ID
            cursor.execute("SELECT login_id FROM tbl_staff WHERE staff_id = %s", (staff_id,))
            staff = cursor.fetchone()
            if staff:
                login_id = staff[0]
                
                # 2. Update Staff Details
                cursor.execute("UPDATE tbl_staff SET f_name=%s, l_name=%s WHERE staff_id=%s", (f_name, l_name, staff_id))
                
                # 3. Update Login Email
                cursor.execute("UPDATE tbl_login SET email=%s WHERE login_id=%s", (email, login_id))
                
                conn.commit()
                flash('Staff details updated successfully!', 'success')
            else:
                flash('Staff not found.', 'danger')
        except Exception as e:
            conn.rollback()
            flash(f'Error updating staff: {str(e)}', 'danger')
        finally:
            conn.close()
            
        return redirect(url_for('admin_staff'))

@app.route('/admin/customers')
@role_required('admin')
def admin_customers():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    cursor.execute("""
        SELECT c.*, l.email, COUNT(cm.cart_id) as order_count
        FROM tbl_customer c
        JOIN tbl_login l ON c.login_id = l.login_id
        LEFT JOIN tbl_cartmaster cm ON c.customer_id = cm.customer_id
        GROUP BY c.customer_id, l.email
    """)
    customers = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('admin/customers_manage.html', customers=customers)

@app.route('/admin/customers/add', methods=['POST'])
@role_required('admin')
def admin_add_customer():
    if request.method == 'POST':
        f_name = request.form.get('f_name')
        l_name = request.form.get('l_name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        address = request.form.get('address')
        pin = request.form.get('pin')
        password = request.form.get('password')
        
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        
        try:
            # 1. Create Login
            cursor.execute("INSERT INTO tbl_login (email, password, logintype) VALUES (%s, %s, 'customer')", (email, password))
            login_id = cursor.lastrowid
            
            # 2. Create Customer Profile
            cursor.execute("""
                INSERT INTO tbl_customer (login_id, cust_fname, cust_lname, cust_phone, cust_address, cust_pin) 
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (login_id, f_name, l_name, phone, address, pin))
            
            conn.commit()
            flash('Customer added successfully!', 'success')
        except Exception as e:
            conn.rollback()
            flash(f'Error adding customer: {str(e)}', 'danger')
        finally:
            conn.close()
            
        return redirect(url_for('admin_customers'))

@app.route('/admin/customers/edit', methods=['POST'])
@role_required('admin')
def admin_edit_customer():
    if request.method == 'POST':
        customer_id = request.form.get('customer_id')
        f_name = request.form.get('f_name')
        l_name = request.form.get('l_name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        address = request.form.get('address')
        pin = request.form.get('pin')

        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()

        try:
            # 1. Get Login ID
            cursor.execute("SELECT login_id FROM tbl_customer WHERE customer_id = %s", (customer_id,))
            cust = cursor.fetchone()
            if cust:
                login_id = cust[0]

                # 2. Update Customer Profile
                cursor.execute("""
                    UPDATE tbl_customer 
                    SET cust_fname=%s, cust_lname=%s, cust_phone=%s, cust_address=%s, cust_pin=%s
                    WHERE customer_id=%s
                """, (f_name, l_name, phone, address, pin, customer_id))

                # 3. Update Login Email
                cursor.execute("UPDATE tbl_login SET email=%s WHERE login_id=%s", (email, login_id))

                conn.commit()
                flash('Customer updated successfully!', 'success')
            else:
                flash('Customer not found.', 'danger')

        except Exception as e:
            conn.rollback()
            flash(f'Error updating customer: {str(e)}', 'danger')
        finally:
            conn.close()

        return redirect(url_for('admin_customers'))

@app.route('/admin/vendors')
@role_required('admin')
def admin_vendors():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    cursor.execute("SELECT * FROM tbl_vendor")
    vendors = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('admin/vendors_manage.html', vendors=vendors)

@app.route('/admin/products')
@role_required('admin')
def admin_products():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    
    filter_type = request.args.get('filter')
    where_clause = "WHERE i.item_stock < 10" if filter_type == 'low_stock' else ""
    
    cursor.execute(f"""
        SELECT i.*, 
               GROUP_CONCAT(DISTINCT cat.category_name SEPARATOR ', ') as category_names_str,
               GROUP_CONCAT(DISTINCT pc.category_id) as category_ids_str
        FROM tbl_item i
        LEFT JOIN tbl_product_categories pc ON i.item_id = pc.item_id
        LEFT JOIN tbl_category cat ON pc.category_id = cat.category_id
        {where_clause}
        GROUP BY i.item_id
        ORDER BY {"i.item_stock ASC" if filter_type == 'low_stock' else "i.item_id DESC"}
    """)
    products = cursor.fetchall()
    
    cursor.execute("SELECT * FROM tbl_category")
    categories = cursor.fetchall()
    
    cursor.execute("SELECT vendor_id, vendor_name FROM tbl_vendor")
    vendors = cursor.fetchall()
    
    cursor.close()
    conn.close()
    return render_template('admin/products.html', products=products, categories=categories, vendors=vendors)

@app.route('/api/subcategories/<int:category_id>')
def get_subcategories(category_id):
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT subcategory_id, subcategory_name FROM tbl_subcategory WHERE category_id = %s", (category_id,))
    subcategories = cursor.fetchall()
    conn.close()
    return {'subcategories': subcategories}

@app.route('/admin/products/add', methods=['POST'])
@role_required('admin')
def admin_add_product():
    if request.method == 'POST':
        item_name = request.form.get('item_name')
        item_price = request.form.get('item_price')
        item_stock = request.form.get('item_stock')
        category_id = request.form.get('category_id') # Primary
        vendor_id = request.form.get('vendor_id') # Vendor
        additional_category_ids = request.form.getlist('additional_category_ids') # Additional
        
        # Combine for tbl_product_categories
        all_category_ids = [category_id] + additional_category_ids if category_id else additional_category_ids
        
        subcategory_id = request.form.get('subcategory_id')
        description = request.form.get('description')
        
        sustainability = request.form.get('sustainability')
        packaging = request.form.get('packaging')
        origin = request.form.get('origin')
        materials = request.form.get('materials')
        care = request.form.get('care')
        end_of_life = request.form.get('end_of_life')
        buying_options = request.form.get('buying_options') # JSON string

        uploaded_files = request.files.getlist('images')
        
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        
        try:
            # Insert Product
            query = """
                INSERT INTO tbl_item (
                    item_name, item_price, item_stock, category_id, vendor_id, subcategory_id, description,
                    sustainability_description, packaging, origin, materials, product_care, end_of_life, buying_options
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                item_name, item_price, item_stock, category_id, vendor_id, subcategory_id, description,
                sustainability, packaging, origin, materials, care, end_of_life, buying_options
            ))
            item_id = cursor.lastrowid
            
            # Insert Multiple Categories
            # Use SET to avoid duplicates if user selects same in primary and additional
            unique_cat_ids = set(all_category_ids)
            for cat_id in unique_cat_ids:
                if cat_id: # Ensure not empty
                    cursor.execute("INSERT INTO tbl_product_categories (item_id, category_id) VALUES (%s, %s)", (item_id, cat_id))
            
            # Handle Images
            import os
            from werkzeug.utils import secure_filename
            upload_folder = os.path.join(app.root_path, 'static/uploads/products')
            os.makedirs(upload_folder, exist_ok=True)
            
            for i, file in enumerate(uploaded_files):
                if file and file.filename:
                    filename = secure_filename(f"{item_id}_{i}_{file.filename}")
                    file_path = os.path.join(upload_folder, filename)
                    file.save(file_path)
                    
                    # Save to tbl_product_images
                    cursor.execute("INSERT INTO tbl_product_images (item_id, image_url) VALUES (%s, %s)", (item_id, filename))
                    
                    # Update main image if it's the first one
                    if i == 0:
                        cursor.execute("UPDATE tbl_item SET item_image = %s WHERE item_id = %s", (filename, item_id))

            conn.commit()
            flash('Product added successfully!', 'success')
        except Exception as e:
            conn.rollback()
            flash(f'Error adding product: {str(e)}', 'danger')
        finally:
            conn.close()
            
        return redirect(url_for('admin_products'))

@app.route('/admin/products/edit', methods=['POST'])
@role_required('admin')
def admin_edit_product():
    if request.method == 'POST':
        item_id = request.form.get('item_id')
        item_name = request.form.get('item_name')
        item_price = request.form.get('item_price')
        item_stock = request.form.get('item_stock')
        
        category_id = request.form.get('category_id') # Primary
        vendor_id = request.form.get('vendor_id') # Vendor
        additional_category_ids = request.form.getlist('additional_category_ids') # Additional
        all_category_ids = [category_id] + additional_category_ids if category_id else additional_category_ids

        subcategory_id = request.form.get('subcategory_id')
        sustainability = request.form.get('sustainability')
        packaging = request.form.get('packaging')
        origin = request.form.get('origin')
        materials = request.form.get('materials')
        care = request.form.get('care')
        end_of_life = request.form.get('end_of_life')
        buying_options = request.form.get('buying_options')
        description = request.form.get('description')

        uploaded_files = request.files.getlist('images')
        
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        
        try:
            query = """
                UPDATE tbl_item SET 
                    item_name=%s, item_price=%s, item_stock=%s, category_id=%s, vendor_id=%s, subcategory_id=%s, description=%s,
                    sustainability_description=%s, packaging=%s, origin=%s, materials=%s, product_care=%s, end_of_life=%s, buying_options=%s
                WHERE item_id=%s
            """
            cursor.execute(query, (
                item_name, item_price, item_stock, category_id, vendor_id, subcategory_id, description,
                sustainability, packaging, origin, materials, care, end_of_life, buying_options, item_id
            ))
            
            # Update Categories
            # First delete existing mapping
            cursor.execute("DELETE FROM tbl_product_categories WHERE item_id = %s", (item_id,))
            # Insert new mapping
            unique_cat_ids = set(all_category_ids)
            for cat_id in unique_cat_ids:
                if cat_id:
                     cursor.execute("INSERT INTO tbl_product_categories (item_id, category_id) VALUES (%s, %s)", (item_id, cat_id))
            
            # Add New Images
            import os
            from werkzeug.utils import secure_filename
            upload_folder = os.path.join(app.root_path, 'static/uploads/products')
            os.makedirs(upload_folder, exist_ok=True)
            
            for i, file in enumerate(uploaded_files):
                if file and file.filename:
                    filename = secure_filename(f"{item_id}_{i}_{file.filename}") # Note: might overwrite if name collision, simpler for now
                    # Better naming: use timestamp or uuid
                    import time
                    timestamp = int(time.time())
                    filename = secure_filename(f"{item_id}_{timestamp}_{i}_{file.filename}")

                    file_path = os.path.join(upload_folder, filename)
                    file.save(file_path)
                    
                    cursor.execute("INSERT INTO tbl_product_images (item_id, image_url) VALUES (%s, %s)", (item_id, filename))
                    
                    # If item has no main image, set this one
                    # We can check simple logic: if we just uploaded, maybe update main image if null? 
                    # For now, let's keep it simple.

            conn.commit()
            flash('Product updated successfully!', 'success')
        except Exception as e:
            conn.rollback()
            flash(f'Error updating product: {str(e)}', 'danger')
        finally:
            conn.close()
            
        return redirect(url_for('admin_products'))

@app.route('/admin/orders')
@role_required('admin')
def admin_orders():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        sql = """
            SELECT 
                cm.cart_id, 
                cm.createddate, 
                cm.totalamount, 
                cm.status,
                c.cust_fname,
                c.cust_lname,
                d.delivery_id,
                d.courier_id as assigned_courier_id,
                co.courier_name as assigned_courier_name,
                d.status as delivery_status
            FROM tbl_cartmaster cm
            LEFT JOIN tbl_customer c ON cm.customer_id = c.customer_id
            LEFT JOIN tbl_delivery d ON cm.cart_id = d.cart_id
            LEFT JOIN tbl_courier co ON d.courier_id = co.courier_id
            ORDER BY cm.createddate DESC
        """
        cursor.execute(sql)
        orders = cursor.fetchall()

        # Fetch all couriers for assignment dropdown
        cursor.execute("SELECT courier_id, courier_name, courier_ph FROM tbl_courier ORDER BY courier_name")
        couriers = cursor.fetchall()

        return render_template('admin/orders_manage.html', orders=orders, couriers=couriers)
    except Exception as e:
        flash(f'Error fetching orders: {str(e)}', 'danger')
        return redirect(url_for('admin_dashboard'))
    finally:
        cursor.close()
        conn.close()

@app.route('/admin/orders/update-status', methods=['POST'])
@role_required('admin')
def admin_update_order_status():
    if request.method == 'POST':
        order_id = request.form.get('order_id')
        new_status = request.form.get('status')
        
        if not order_id or not new_status:
            flash('Missing required fields', 'danger')
            return redirect(url_for('admin_orders'))

        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        try:
            # 1. Fetch current details to check if email send is needed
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
                flash('Order not found', 'danger')
                return redirect(url_for('admin_orders'))

            old_status = order_info['status']

            # 2. Update status
            sql = "UPDATE tbl_cartmaster SET status = %s WHERE cart_id = %s"
            cursor.execute(sql, (new_status, order_id))
            conn.commit()
            
            # 3. Send Email if status changed to Shipped
            from utils.email import send_order_shipped_email
            if old_status != 'Shipped' and new_status == 'Shipped':
                send_order_shipped_email(
                    user_email=order_info['email'],
                    user_name=order_info['cust_fname'] or 'Customer',
                    order_id=order_id
                )
                
            flash('Order status updated successfully!', 'success')
        except Exception as e:
            conn.rollback()
            flash(f'Error updating order: {str(e)}', 'danger')
        finally:
            cursor.close()
            conn.close()

        return redirect(url_for('admin_orders'))

@app.route('/admin/orders/assign-courier', methods=['POST'])
@role_required('admin')
def admin_assign_courier():
    order_id = request.form.get('order_id')
    courier_id = request.form.get('courier_id')
    delivery_address = request.form.get('delivery_address', '')

    if not order_id or not courier_id:
        flash('Order and courier are required.', 'danger')
        return redirect(url_for('admin_orders'))

    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    try:
        # Check if delivery already exists for this order
        cursor.execute("SELECT delivery_id FROM tbl_delivery WHERE cart_id = %s", (order_id,))
        existing = cursor.fetchone()

        if existing:
            # Re-assign: update the existing delivery
            cursor.execute(
                "UPDATE tbl_delivery SET courier_id = %s, assigndate = CURDATE(), status = 'Assigned' WHERE cart_id = %s",
                (courier_id, order_id)
            )
        else:
            # New assignment
            cursor.execute(
                "INSERT INTO tbl_delivery (cart_id, courier_id, assigndate, delivery_address, status) VALUES (%s, %s, CURDATE(), %s, 'Assigned')",
                (order_id, courier_id, delivery_address)
            )

        # Update order status to Shipped
        cursor.execute("UPDATE tbl_cartmaster SET status = 'Shipped' WHERE cart_id = %s", (order_id,))
        conn.commit()
        flash('Courier assigned and order marked as Shipped!', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Error assigning courier: {str(e)}', 'danger')
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('admin_orders'))

@app.route('/admin/deliveries')
@role_required('admin')
def admin_deliveries():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        sql = """
            SELECT
                d.delivery_id,
                d.cart_id,
                d.assigndate,
                d.delivery_address,
                d.status as delivery_status,
                co.courier_name,
                co.courier_ph,
                cm.totalamount,
                cm.status as order_status,
                CONCAT(c.cust_fname, ' ', c.cust_lname) as customer_name
            FROM tbl_delivery d
            JOIN tbl_courier co ON d.courier_id = co.courier_id
            JOIN tbl_cartmaster cm ON d.cart_id = cm.cart_id
            JOIN tbl_customer c ON cm.customer_id = c.customer_id
            ORDER BY d.assigndate DESC
        """
        cursor.execute(sql)
        deliveries = cursor.fetchall()
        return render_template('admin/deliveries.html', deliveries=deliveries)
    except Exception as e:
        flash(f'Error fetching deliveries: {str(e)}', 'danger')
        return redirect(url_for('admin_dashboard'))
    finally:
        cursor.close()
        conn.close()

# ========== COURIER DASHBOARD ROUTES ==========
@app.route('/courier/dashboard')
@role_required('courier')
def courier_dashboard():
    courier_id = session.get('courier_id')
    courier_name = session.get('courier_name', 'Courier')

    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        sql = """
            SELECT
                d.delivery_id,
                d.cart_id,
                d.assigndate,
                d.delivery_address,
                d.status as delivery_status,
                cm.totalamount,
                cm.status as order_status,
                CONCAT(c.cust_fname, ' ', c.cust_lname) as customer_name,
                c.cust_phone
            FROM tbl_delivery d
            JOIN tbl_cartmaster cm ON d.cart_id = cm.cart_id
            JOIN tbl_customer c ON cm.customer_id = c.customer_id
            WHERE d.courier_id = %s
            ORDER BY d.assigndate DESC
        """
        cursor.execute(sql, (courier_id,))
        deliveries = cursor.fetchall()

        pending = [d for d in deliveries if d['delivery_status'] != 'Delivered']
        done = [d for d in deliveries if d['delivery_status'] == 'Delivered']

        return render_template('courier/dashboard.html',
                               courier_name=courier_name,
                               pending=pending,
                               done=done)
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('login'))
    finally:
        cursor.close()
        conn.close()

@app.route('/courier/mark-delivered', methods=['POST'])
@role_required('courier')
def courier_mark_delivered():
    delivery_id = request.form.get('delivery_id')
    if not delivery_id:
        flash('Missing delivery ID.', 'danger')
        return redirect(url_for('courier_dashboard'))

    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT cart_id FROM tbl_delivery WHERE delivery_id = %s", (delivery_id,))
        row = cursor.fetchone()
        if not row:
            flash('Delivery not found.', 'danger')
            return redirect(url_for('courier_dashboard'))

        cart_id = row['cart_id']
        cursor.execute("UPDATE tbl_delivery SET status = 'Delivered' WHERE delivery_id = %s", (delivery_id,))
        cursor.execute("UPDATE tbl_cartmaster SET status = 'Delivered' WHERE cart_id = %s", (cart_id,))
        conn.commit()
        flash('Order marked as Delivered!', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Error: {str(e)}', 'danger')
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('courier_dashboard'))

@app.route('/admin/products/delete/<int:id>', methods=['POST'])
@role_required('admin')
def admin_delete_product(id):
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM tbl_item WHERE item_id = %s", (id,))
        conn.commit()
        flash('Product deleted successfully.', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Error deleting product: {str(e)}', 'danger')
    finally:
        conn.close()
    return redirect(url_for('admin_products'))

# ========== STAFF ROUTES ==========
@app.route('/staff/dashboard')
@role_required('staff')
def staff_dashboard():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)

    cursor.execute("SELECT COUNT(*) AS count FROM tbl_item WHERE item_stock < 10")
    low_stock = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) AS count FROM tbl_customer")
    total_customers = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) AS count FROM tbl_staff")
    total_staff = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) AS count FROM tbl_item")
    total_products = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) AS count FROM tbl_vendor")
    total_vendors = cursor.fetchone()['count']

    cursor.close()
    conn.close()

    stats = {
        'low_stock_items': low_stock,
        'customers': total_customers,
        'staff': total_staff,
        'products': total_products,
        'vendors': total_vendors
    }

    return render_template('staff/dashboard.html', stats=stats, staff_name=session.get('staff_name'))

@app.route('/staff/inventory')
@role_required('staff')
def staff_inventory():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    
    filter_type = request.args.get('filter')
    where_clause = "WHERE i.item_stock < 10" if filter_type == 'low_stock' else ""
    
    cursor.execute(f"""
        SELECT i.*, 
               GROUP_CONCAT(DISTINCT cat.category_name SEPARATOR ', ') as category_names_str,
               GROUP_CONCAT(DISTINCT pc.category_id) as category_ids_str
        FROM tbl_item i
        LEFT JOIN tbl_product_categories pc ON i.item_id = pc.item_id
        LEFT JOIN tbl_category cat ON pc.category_id = cat.category_id
        {where_clause}
        GROUP BY i.item_id
        ORDER BY i.item_stock ASC
    """)
    items = cursor.fetchall()
    
    cursor.execute("SELECT * FROM tbl_category")
    categories = cursor.fetchall()
    
    cursor.execute("SELECT vendor_id, vendor_name FROM tbl_vendor")
    vendors = cursor.fetchall()
    
    cursor.close()
    conn.close()
    return render_template('staff/inventory.html', items=items, categories=categories, vendors=vendors)

@app.route('/staff/inventory/add', methods=['POST'])
@role_required('staff')
def staff_add_product():
    if request.method == 'POST':
        item_name = request.form.get('item_name')
        item_price = request.form.get('item_price')
        item_stock = request.form.get('item_stock')
        category_id = request.form.get('category_id')
        vendor_id = request.form.get('vendor_id')
        subcategory_id = request.form.get('subcategory_id')
        sustainability = request.form.get('sustainability')
        packaging = request.form.get('packaging')
        origin = request.form.get('origin')
        materials = request.form.get('materials')
        care = request.form.get('care')
        end_of_life = request.form.get('end_of_life')
        buying_options = request.form.get('buying_options')
        description = request.form.get('description')
        
        uploaded_files = request.files.getlist('images')
        
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        try:
            # CHECK FOR DUPLICATE ITEM NAME
            cursor.execute("SELECT * FROM tbl_item WHERE LOWER(item_name) = LOWER(%s)", (item_name,))
            if cursor.fetchone():
                flash(f"Error: An item named '{item_name}' already exists in the system.", "danger")
                return redirect(url_for('staff_inventory')) # Changed from admin_products to staff_inventory
            
            query = """
                INSERT INTO tbl_item (
                    item_name, item_price, item_stock, category_id, vendor_id, subcategory_id, description,
                    sustainability_description, packaging, origin, materials, product_care, end_of_life, buying_options
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                item_name, item_price, item_stock, category_id, vendor_id, subcategory_id, description,
                sustainability, packaging, origin, materials, care, end_of_life, buying_options
            ))
            item_id = cursor.lastrowid
            
            # Additional Categories
            additional_category_ids = request.form.getlist('additional_category_ids')
            all_category_ids = [category_id] + additional_category_ids if category_id else additional_category_ids
            
            if all_category_ids:
                unique_ids = list(set(all_category_ids))
                for cat_id in unique_ids:
                    if cat_id:
                        cursor.execute("INSERT INTO tbl_product_categories (item_id, category_id) VALUES (%s, %s)", (item_id, cat_id))
            
            import os
            from werkzeug.utils import secure_filename
            upload_folder = os.path.join(app.root_path, 'static/uploads/products')
            os.makedirs(upload_folder, exist_ok=True)
            
            for i, file in enumerate(uploaded_files):
                if file and file.filename:
                    filename = secure_filename(f"{item_id}_{i}_{file.filename}")
                    file_path = os.path.join(upload_folder, filename)
                    file.save(file_path)
                    
                    cursor.execute("INSERT INTO tbl_product_images (item_id, image_url) VALUES (%s, %s)", (item_id, filename))
                    
                    if i == 0:
                        cursor.execute("UPDATE tbl_item SET item_image = %s WHERE item_id = %s", (filename, item_id))

            conn.commit()
            flash('Product added successfully!', 'success')
        except Exception as e:
            conn.rollback()
            flash(f'Error adding product: {str(e)}', 'danger')
        finally:
            conn.close()
            
        return redirect(url_for('staff_inventory'))

@app.route('/staff/inventory/edit', methods=['POST'])
@role_required('staff')
def staff_edit_product():
    if request.method == 'POST':
        item_id = request.form.get('item_id')
        item_name = request.form.get('item_name')
        item_price = request.form.get('item_price')
        item_stock = request.form.get('item_stock')
        category_id = request.form.get('category_id')
        vendor_id = request.form.get('vendor_id')
        subcategory_id = request.form.get('subcategory_id')
        sustainability = request.form.get('sustainability')
        packaging = request.form.get('packaging')
        origin = request.form.get('origin')
        materials = request.form.get('materials')
        care = request.form.get('care')
        end_of_life = request.form.get('end_of_life')
        buying_options = request.form.get('buying_options')
        description = request.form.get('description')
        
        uploaded_files = request.files.getlist('images')
        
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        try:
            query = """
                UPDATE tbl_item SET 
                    item_name=%s, item_price=%s, item_stock=%s, category_id=%s, vendor_id=%s, subcategory_id=%s, description=%s,
                    sustainability_description=%s, packaging=%s, origin=%s, materials=%s, product_care=%s, end_of_life=%s, buying_options=%s
                WHERE item_id=%s
            """
            cursor.execute(query, (
                item_name, item_price, item_stock, category_id, vendor_id, subcategory_id, description,
                sustainability, packaging, origin, materials, care, end_of_life, buying_options, item_id
            ))
            
            # Update tbl_product_categories
            cursor.execute("DELETE FROM tbl_product_categories WHERE item_id = %s", (item_id,))
            
            additional_category_ids = request.form.getlist('additional_category_ids')
            all_category_ids = [category_id] + additional_category_ids if category_id else additional_category_ids
            
            if all_category_ids:
                unique_ids = list(set(all_category_ids))
                for cat_id in unique_ids:
                    if cat_id:
                        cursor.execute("INSERT INTO tbl_product_categories (item_id, category_id) VALUES (%s, %s)", (item_id, cat_id))
            
            import os
            from werkzeug.utils import secure_filename
            upload_folder = os.path.join(app.root_path, 'static/uploads/products')
            os.makedirs(upload_folder, exist_ok=True)
            
            for i, file in enumerate(uploaded_files):
                if file and file.filename:
                    import time
                    timestamp = int(time.time())
                    filename = secure_filename(f"{item_id}_{timestamp}_{i}_{file.filename}")
                    
                    file_path = os.path.join(upload_folder, filename)
                    file.save(file_path)
                    cursor.execute("INSERT INTO tbl_product_images (item_id, image_url) VALUES (%s, %s)", (item_id, filename))

            conn.commit()
            flash('Product details updated successfully.', 'success')
        except Exception as e:
            conn.rollback()
            flash(f'Error updating product: {str(e)}', 'danger')
        finally:
            conn.close()
            
        return redirect(url_for('staff_inventory'))

@app.route('/staff/profile', methods=['GET', 'POST'])
@role_required('staff')
def staff_profile():
    staff_id = session.get('staff_id')
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    
    if request.method == 'POST':
        f_name = request.form.get('f_name')
        l_name = request.form.get('l_name')
        staff_phone = request.form.get('staff_phone')
        staff_addr = request.form.get('staff_addr')
        staff_mail = request.form.get('staff_mail')
        
        try:
            # 1. Update tbl_staff
            cursor.execute(
                "UPDATE tbl_staff SET f_name=%s, l_name=%s, staff_phone=%s, staff_addr=%s, staff_mail=%s WHERE staff_id=%s",
                (f_name, l_name, staff_phone, staff_addr, staff_mail, staff_id)
            )
            
            # 2. Get login_id to update login email
            cursor.execute("SELECT login_id FROM tbl_staff WHERE staff_id = %s", (staff_id,))
            result = cursor.fetchone()
            if result and result['login_id']:
                cursor.execute(
                    "UPDATE tbl_login SET email=%s WHERE login_id=%s",
                    (staff_mail, result['login_id'])
                )
                
            conn.commit()
            flash('Profile updated successfully!', 'success')
        except Exception as e:
            conn.rollback()
            flash(f'Error updating profile: {str(e)}', 'danger')
            
    # Fetch updated/current data to display
    cursor.execute("SELECT * FROM tbl_staff WHERE staff_id = %s", (staff_id,))
    staff = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template('staff/profile.html', staff=staff)

@app.route('/staff/orders')
@role_required('staff')
def staff_orders():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    cursor.execute("""
        SELECT p.*, cm.status, cm.totalamount, c.cust_fname, c.cust_lname
        FROM tbl_payment p
        JOIN tbl_cartmaster cm ON p.cart_id = cm.cart_id
        JOIN tbl_customer c ON cm.customer_id = c.customer_id
        ORDER BY p.payment_date DESC
    """)
    rows = cursor.fetchall()
    # Connection kept open for next query

    orders = []
    for r in rows:
        r['customer_name'] = f"{r['cust_fname']} {r['cust_lname']}"
        orders.append(r)

    # Fetch Couriers for Assignment Modal
    # Ensure cursor is fresh or reset if needed, but standard cursor can be reused.
    # The error 'Cursor is not connected' typically happens if conn.close() was called essentially.
    
    cursor.execute("SELECT * FROM tbl_courier")
    couriers = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template('staff/orders.html', orders=orders, couriers=couriers)

@app.route('/staff/orders/assign', methods=['POST'])
@role_required('staff')
def staff_assign_courier():
    if request.method == 'POST':
        cart_id = request.form.get('cart_id')
        courier_id = request.form.get('courier_id')
        
        if not cart_id or not courier_id:
             flash('Invalid selection.', 'danger')
             return redirect(url_for('staff_orders'))

        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        try:
            # Check if delivery already exists for this cart to prevent duplicates
            cursor.execute("SELECT delivery_id FROM tbl_delivery WHERE cart_id = %s", (cart_id,))
            existing = cursor.fetchone()
            
            if existing:
                flash('This order is already assigned!', 'warning')
            else:
                # Fetch address and payment info
                cursor.execute("""
                    SELECT p.payment_id, c.cust_address, c.cust_pin 
                    FROM tbl_payment p
                    JOIN tbl_cartmaster cm ON p.cart_id = cm.cart_id
                    JOIN tbl_customer c ON cm.customer_id = c.customer_id
                    WHERE p.cart_id = %s
                """, (cart_id,))
                
                info = cursor.fetchone()
                payment_id = info[0] if info else None
                address = f"{info[1]}, PIN: {info[2]}" if info else "Address not provided"

                import datetime
                assign_date = datetime.date.today()
                
                # Insert properly with address and payment ID
                cursor.execute("""
                    INSERT INTO tbl_delivery (cart_id, payment_id, courier_id, assigndate, delivery_address, status) 
                    VALUES (%s, %s, %s, %s, %s, 'Assigned')
                """, (cart_id, payment_id, courier_id, assign_date, address))
                
                # Update Order Status
                cursor.execute("UPDATE tbl_cartmaster SET status = 'Shipped' WHERE cart_id = %s", (cart_id,))
                
                conn.commit()
                flash('Order assigned to courier successfully!', 'success')
                
        except Exception as e:
            conn.rollback()
            flash(f'Error assigning courier: {str(e)}', 'danger')
        finally:
            cursor.close()
            conn.close()
            
        return redirect(url_for('staff_orders'))

@app.route('/staff/deliveries')
@role_required('staff')
def staff_deliveries():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    cursor.execute("""
        SELECT d.*, c.courier_name
        FROM tbl_delivery d
        JOIN tbl_courier c ON d.courier_id = c.courier_id
        ORDER BY d.assigndate DESC
    """)
    deliveries = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('staff/deliveries.html', deliveries=deliveries)

@app.route('/staff/deliveries/mark-delivered', methods=['POST'])
@role_required('staff')
def staff_mark_delivered():
    if request.method == 'POST':
        delivery_id = request.form.get('delivery_id')
        
        if not delivery_id:
            flash('Invalid request.', 'danger')
            return redirect(url_for('staff_deliveries'))
            
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        try:
            # 1. Update Delivery Status
            cursor.execute("UPDATE tbl_delivery SET status = 'Delivered' WHERE delivery_id = %s", (delivery_id,))
            
            # 2. Get Cart ID to update main order
            cursor.execute("SELECT cart_id FROM tbl_delivery WHERE delivery_id = %s", (delivery_id,))
            result = cursor.fetchone()
            
            if result:
                cart_id = result[0]
                cursor.execute("UPDATE tbl_cartmaster SET status = 'Delivered' WHERE cart_id = %s", (cart_id,))
                
            conn.commit()
            flash('Success! Delivery marked as Delivered.', 'success')
        except Exception as e:
            conn.rollback()
            flash(f'Error updating status: {str(e)}', 'danger')
        finally:
            cursor.close()
            conn.close()
            
        return redirect(url_for('staff_deliveries'))

@app.route('/staff/vendors')
@role_required('staff')
def staff_vendors():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    cursor.execute("""
        SELECT vendor_id      AS vendor_id,
               vendor_name    AS vendor_name,
               vendor_phone   AS vendor_phone,
               vendor_email   AS vendor_email,
               vendor_address AS vendor_address,
               ecocertified   AS eco_certified
        FROM tbl_vendor
    """)
    vendors = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('staff/vendors.html', vendors=vendors)

@app.route('/staff/vendors/add', methods=['POST'])
@role_required('staff')
def staff_add_vendor():
    if request.method == 'POST':
        name = request.form.get('vendor_name')
        phone = request.form.get('vendor_phone')
        email = request.form.get('vendor_email')
        address = request.form.get('vendor_address')
        eco = request.form.get('eco_certified', 0) # Returns '1' if checked, else None -> default 0
        
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO tbl_vendor (vendor_name, vendor_phone, vendor_email, vendor_address, ecocertified) 
                VALUES (%s, %s, %s, %s, %s)
            """, (name, phone, email, address, eco))
            conn.commit()
            flash('Vendor added successfully!', 'success')
        except Exception as e:
            conn.rollback()
            flash(f'Error adding vendor: {str(e)}', 'danger')
        finally:
            conn.close()
        return redirect(url_for('staff_vendors'))

@app.route('/staff/vendors/edit', methods=['POST'])
@role_required('staff')
def staff_edit_vendor():
    if request.method == 'POST':
        vendor_id = request.form.get('vendor_id')
        name = request.form.get('vendor_name')
        phone = request.form.get('vendor_phone')
        email = request.form.get('vendor_email')
        address = request.form.get('vendor_address')
        eco = request.form.get('eco_certified', 0)
        
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE tbl_vendor 
                SET vendor_name=%s, vendor_phone=%s, vendor_email=%s, vendor_address=%s, ecocertified=%s 
                WHERE vendor_id=%s
            """, (name, phone, email, address, eco, vendor_id))
            conn.commit()
            flash('Vendor details updated successfully!', 'success')
        except Exception as e:
            conn.rollback()
            flash(f'Error updating vendor: {str(e)}', 'danger')
        finally:
            conn.close()
        return redirect(url_for('staff_vendors'))

@app.route('/staff/couriers')
@role_required('staff')
def staff_couriers():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    cursor.execute("SELECT * FROM tbl_courier ORDER BY courier_id DESC")
    couriers = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('staff/couriers.html', couriers=couriers)

@app.route('/staff/couriers/add', methods=['POST'])
@role_required('staff')
def staff_add_courier():
    name = request.form.get('courier_name')
    phone = request.form.get('courier_ph')
    email = request.form.get('email')
    address = request.form.get('courier_addr')

    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    try:
        # Check if login needs to be created or if it's optional
        # Wait, the prompt says "instead of inserting them directly via Python/SQL". Let's insert into tbl_login if needed.
        # But we don't have password. For now, leave login_id NULL or default if possible, or create a dummy login.
        # Let's create a login record first so they can actually log in.
        import bcrypt
        hashed_pw = bcrypt.hashpw('password123'.encode('utf-8'), bcrypt.gensalt())
        cursor.execute("INSERT INTO tbl_login (email, password, type) VALUES (%s, %s, 'courier')", (email, hashed_pw.decode('utf-8')))
        login_id = cursor.lastrowid
        
        staff_id = session.get('staff_id')
        cursor.execute("""
            INSERT INTO tbl_courier (staff_id, login_id, email, courier_name, courier_addr, courier_ph) 
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (staff_id, login_id, email, name, address, phone))
        conn.commit()
        flash('Courier added successfully! Default password is "password123".', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Error adding courier: {str(e)}', 'danger')
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for('staff_couriers'))

@app.route('/staff/couriers/edit', methods=['POST'])
@role_required('staff')
def staff_edit_courier():
    courier_id = request.form.get('courier_id')
    name = request.form.get('courier_name')
    phone = request.form.get('courier_ph')
    email = request.form.get('email')
    address = request.form.get('courier_addr')

    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    try:
        # Get login_id to update email in tbl_login too if changed
        cursor.execute("SELECT login_id FROM tbl_courier WHERE courier_id = %s", (courier_id,))
        res = cursor.fetchone()
        
        cursor.execute("""
            UPDATE tbl_courier 
            SET courier_name=%s, courier_ph=%s, email=%s, courier_addr=%s 
            WHERE courier_id=%s
        """, (name, phone, email, address, courier_id))
        
        if res and res[0]:
            cursor.execute("UPDATE tbl_login SET email = %s WHERE login_id = %s", (email, res[0]))
            
        conn.commit()
        flash('Courier details updated!', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Error updating courier: {str(e)}', 'danger')
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for('staff_couriers'))

@app.route('/staff/couriers/delete/<int:id>', methods=['POST'])
@role_required('staff')
def staff_delete_courier(id):
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT login_id FROM tbl_courier WHERE courier_id = %s", (id,))
        res = cursor.fetchone()
        
        cursor.execute("DELETE FROM tbl_courier WHERE courier_id = %s", (id,))
        
        if res and res[0]:
            cursor.execute("DELETE FROM tbl_login WHERE login_id = %s", (res[0],))
            
        conn.commit()
        flash('Courier deleted successfully.', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Error deleting courier: {str(e)}', 'danger')
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for('staff_couriers'))




@app.route('/customer/dashboard')
@role_required('customer')
def customer_home():
    return render_template('customer/dashboard.html', customer_name=session.get('customer_name'))

@app.route('/customer/profile')
@role_required('customer')
def customer_profile():
    customer_id = session.get('customer_id')
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    cursor.execute(
        "SELECT * FROM tbl_customer WHERE customer_id = %s",
        (customer_id,)
    )
    customer = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template('customer/profile.html', customer=customer)

@app.route('/customer/orders')
@role_required('customer')
def customer_orders():
    customer_id = session.get('customer_id')
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    cursor.execute("""
        SELECT p.*
        FROM tbl_payment p
        JOIN tbl_cartmaster cm ON p.cart_id = cm.cart_id
        WHERE cm.customer_id = %s
        ORDER BY p.payment_date DESC
    """, (customer_id,))
    orders = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('customer/orders.html', orders=orders)

@app.route('/customer/feedback', methods=['GET', 'POST'])
@role_required('customer')
def customer_feedback():
    customer_id = session.get('customer_id')
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)

    # Check if customer has purchased anything
    cursor.execute("SELECT COUNT(*) as order_count FROM tbl_cartmaster WHERE customer_id = %s AND status = 'ordered'", (customer_id,))
    order_count = cursor.fetchone()['order_count']
    has_ordered = order_count > 0

    if request.method == 'POST':
        if not has_ordered:
             flash("You must purchase a product to leave feedback.", "warning")
             cursor.close()
             conn.close()
             return redirect(url_for('customer_feedback'))

        rating = request.form.get('rating')
        message = request.form.get('message')
        
        if not rating or not message:
            flash("Please provide a rating and message.", "danger")
        else:
            try:
                cursor.execute("INSERT INTO tbl_feedback (customer_id, rating, message) VALUES (%s, %s, %s)", 
                               (customer_id, rating, message))
                conn.commit()
                flash("Thank you for your feedback!", "success")
            except Exception as e:
                conn.rollback()
                flash(f"Error submitting feedback: {e}", "danger")
            
            return redirect(url_for('customer_feedback'))
        
    # GET request
    cursor.execute("SELECT * FROM tbl_feedback WHERE customer_id = %s ORDER BY feedbackdate DESC", (customer_id,))
    my_feedbacks = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('customer/feedback.html', my_feedbacks=my_feedbacks, has_ordered=has_ordered)

@app.route('/admin/feedbacks')
@role_required('admin')
def admin_feedbacks():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    
    cursor.execute("""
        SELECT f.*, c.cust_fname, c.cust_lname 
        FROM tbl_feedback f 
        JOIN tbl_customer c ON f.customer_id = c.customer_id 
        ORDER BY f.feedbackdate DESC
    """)
    feedbacks = cursor.fetchall()
    
    cursor.close()
    conn.close()
    return render_template('admin/feedback_manage.html', feedbacks=feedbacks)

@app.route('/admin/feedback/delete/<int:id>', methods=['POST'])
@role_required('admin')
def admin_delete_feedback(id):
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM tbl_feedback WHERE feedback_id = %s", (id,))
        conn.commit()
        flash("Feedback deleted successfully.", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error deleting feedback: {e}", "danger")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for('admin_feedbacks'))

@app.route('/staff/feedbacks')
@role_required('staff')
def staff_feedbacks():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)
    cursor.execute("""
        SELECT f.*, c.cust_fname, c.cust_lname 
        FROM tbl_feedback f 
        JOIN tbl_customer c ON f.customer_id = c.customer_id 
        ORDER BY f.feedbackdate DESC
    """)
    feedbacks = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('staff/feedback_manage.html', feedbacks=feedbacks)

@app.route('/staff/feedback/delete/<int:id>', methods=['POST'])
@role_required('staff')
def staff_delete_feedback(id):
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM tbl_feedback WHERE feedback_id = %s", (id,))
        conn.commit()
        flash("Feedback deleted successfully.", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error deleting feedback: {e}", "danger")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for('staff_feedbacks'))

@app.route('/api/customer/orders')
# @role_required('customer') # Optional: enforce role if using auth headers, but for now we trust session or move to auth_bp
def api_customer_orders():
    # Since this is an API called by React, we might getting customer_id from request or session
    # For now, let's try to get it from session if cookies are shared, OR pass it as a query param
    # Best practice: React sends it or token.
    # Let's assume we pass customer_id in query for simplicity or session if it works
    
    customer_id = request.args.get('customer_id') # fetching from query param sent by frontend
    
    if not customer_id:
        return jsonify({'error': 'Customer ID required'}), 400

    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    
    # Query matching orders.py insert logic:
    # tbl_cartmaster (id, customer_id, total, status)
    # tbl_payment (payment_id, cart_id, date, amount)
    # We want to list orders.
    
    cursor.execute("""
        SELECT 
            cm.cart_id as order_id, 
            cm.createddate as date, 
            cm.totalamount as total, 
            cm.status as status
        FROM tbl_cartmaster cm
        WHERE cm.customer_id = %s
        ORDER BY cm.createddate DESC
    """, (customer_id,))
    
    orders = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return jsonify(orders)

# ========== ADMIN ANALYTICS ROUTES ==========
@app.route('/api/admin/sales_test_unguarded', methods=['GET'])
def get_admin_sales_test():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT SUM(totalamount) as total FROM tbl_cartmaster WHERE status = 'Delivered'")
        return jsonify({'total_sales': float(cursor.fetchone()['total'] or 0)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/sales')
@role_required('admin')
def admin_sales():
    return render_template('admin/sales.html')

@app.route('/staff/sales')
@role_required('staff')
def staff_sales():
    return render_template('staff/sales.html')


@app.route('/api/admin/sales', methods=['GET'])
@role_required('admin')
def get_admin_sales():
    period = request.args.get('period', 'all')
    
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    
    base_query = "SELECT SUM(totalamount) as total FROM tbl_cartmaster WHERE status = 'Delivered'"
    count_query = "SELECT COUNT(*) as count FROM tbl_cartmaster WHERE status = 'Delivered'"
    list_query = """
        SELECT cm.cart_id as order_id, cm.totalamount as amount, cm.createddate as date, 
               CONCAT(c.cust_fname, ' ', c.cust_lname) as customer
        FROM tbl_cartmaster cm
        JOIN tbl_customer c ON cm.customer_id = c.customer_id
        WHERE cm.status = 'Delivered'
    """
    
    # Queries for Analytics Charts
    # 1. Timeline Sales Data
    time_query = """
        SELECT DATE(createddate) as date_val, SUM(totalamount) as daily_total
        FROM tbl_cartmaster
        WHERE status = 'Delivered'
    """
    
    # 2. Category Pie Chart Data
    category_query = """
        SELECT cat.category_name, SUM(cc.price * cc.quantity) as category_total
        FROM tbl_cartchild cc
        JOIN tbl_cartmaster cm ON cc.cart_id = cm.cart_id
        JOIN tbl_item i ON cc.item_id = i.item_id
        JOIN tbl_category cat ON i.category_id = cat.category_id
        WHERE cm.status = 'Delivered'
    """
    
    if period == 'daily':
        date_filter = " AND DATE(cm.createddate) = CURDATE()"
        base_query += " AND DATE(createddate) = CURDATE()"
        count_query += " AND DATE(createddate) = CURDATE()"
        time_query += " AND DATE(createddate) = CURDATE()"
        category_query += " AND DATE(cm.createddate) = CURDATE()"
        list_query += date_filter
    elif period == 'weekly':
        date_filter = " AND YEARWEEK(cm.createddate, 1) = YEARWEEK(CURDATE(), 1)"
        base_query += " AND YEARWEEK(createddate, 1) = YEARWEEK(CURDATE(), 1)"
        count_query += " AND YEARWEEK(createddate, 1) = YEARWEEK(CURDATE(), 1)"
        time_query += " AND YEARWEEK(createddate, 1) = YEARWEEK(CURDATE(), 1)"
        category_query += " AND YEARWEEK(cm.createddate, 1) = YEARWEEK(CURDATE(), 1)"
        list_query += date_filter
    elif period == 'monthly':
        date_filter = " AND MONTH(cm.createddate) = MONTH(CURDATE()) AND YEAR(cm.createddate) = YEAR(CURDATE())"
        base_query += " AND MONTH(createddate) = MONTH(CURDATE()) AND YEAR(createddate) = YEAR(CURDATE())"
        count_query += " AND MONTH(createddate) = MONTH(CURDATE()) AND YEAR(createddate) = YEAR(CURDATE())"
        time_query += " AND MONTH(createddate) = MONTH(CURDATE()) AND YEAR(createddate) = YEAR(CURDATE())"
        category_query += " AND MONTH(cm.createddate) = MONTH(CURDATE()) AND YEAR(cm.createddate) = YEAR(CURDATE())"
        list_query += date_filter
        
    time_query += " GROUP BY DATE(createddate) ORDER BY DATE(createddate) ASC"
    category_query += " GROUP BY cat.category_id, cat.category_name ORDER BY category_total DESC"
        
    list_query += " ORDER BY cm.createddate DESC LIMIT 50"
        
    try:
        cursor.execute(base_query)
        result = cursor.fetchone()
        total_sales = result['total'] if result and result['total'] else 0.0
        
        cursor.execute(count_query)
        cnt_result = cursor.fetchone()
        delivered_orders = cnt_result['count'] if cnt_result else 0
        
        cursor.execute(list_query)
        delivered_list_raw = cursor.fetchall()
        
        # Convert Decimal and datetime for JSON serialization
        delivered_list = []
        for order in delivered_list_raw:
            delivered_list.append({
                'order_id': order['order_id'],
                'amount': float(order['amount']) if order['amount'] else 0.0,
                'date': str(order['date']) if order['date'] else '',
                'customer': order['customer']
            })
            
        # Fetch Timeline Sales
        cursor.execute(time_query)
        timeline_raw = cursor.fetchall()
        timeline_data = {
            'labels': [str(row['date_val']) for row in timeline_raw],
            'values': [float(row['daily_total']) for row in timeline_raw]
        }
        
        # Fetch Category Sales
        cursor.execute(category_query)
        category_raw = cursor.fetchall()
        category_data = {
            'labels': [row['category_name'] for row in category_raw],
            'values': [float(row['category_total'] or 0) for row in category_raw]
        }
        
        return jsonify({
            'total_sales': float(total_sales),
            'delivered_orders': delivered_orders,
            'delivered_list': delivered_list,
            'timeline': timeline_data,
            'category_distribution': category_data
        })
    except Exception as e:
        print("API ERR:", str(e))
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()


@app.route('/api/staff/sales', methods=['GET'])
@role_required('staff')
def get_staff_sales():
    period = request.args.get('period', 'all')
    
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    
    base_query = "SELECT SUM(totalamount) as total FROM tbl_cartmaster WHERE status = 'Delivered'"
    count_query = "SELECT COUNT(*) as count FROM tbl_cartmaster WHERE status = 'Delivered'"
    list_query = """
        SELECT cm.cart_id as order_id, cm.totalamount as amount, cm.createddate as date, 
               CONCAT(c.cust_fname, ' ', c.cust_lname) as customer
        FROM tbl_cartmaster cm
        JOIN tbl_customer c ON cm.customer_id = c.customer_id
        WHERE cm.status = 'Delivered'
    """
    
    # Queries for Analytics Charts
    # 1. Timeline Sales Data
    time_query = """
        SELECT DATE(createddate) as date_val, SUM(totalamount) as daily_total
        FROM tbl_cartmaster
        WHERE status = 'Delivered'
    """
    
    # 2. Category Pie Chart Data
    category_query = """
        SELECT cat.category_name, SUM(cc.price * cc.quantity) as category_total
        FROM tbl_cartchild cc
        JOIN tbl_cartmaster cm ON cc.cart_id = cm.cart_id
        JOIN tbl_item i ON cc.item_id = i.item_id
        JOIN tbl_category cat ON i.category_id = cat.category_id
        WHERE cm.status = 'Delivered'
    """
    
    if period == 'daily':
        date_filter = " AND DATE(cm.createddate) = CURDATE()"
        base_query += " AND DATE(createddate) = CURDATE()"
        count_query += " AND DATE(createddate) = CURDATE()"
        time_query += " AND DATE(createddate) = CURDATE()"
        category_query += " AND DATE(cm.createddate) = CURDATE()"
        list_query += date_filter
    elif period == 'weekly':
        date_filter = " AND YEARWEEK(cm.createddate, 1) = YEARWEEK(CURDATE(), 1)"
        base_query += " AND YEARWEEK(createddate, 1) = YEARWEEK(CURDATE(), 1)"
        count_query += " AND YEARWEEK(createddate, 1) = YEARWEEK(CURDATE(), 1)"
        time_query += " AND YEARWEEK(createddate, 1) = YEARWEEK(CURDATE(), 1)"
        category_query += " AND YEARWEEK(cm.createddate, 1) = YEARWEEK(CURDATE(), 1)"
        list_query += date_filter
    elif period == 'monthly':
        date_filter = " AND MONTH(cm.createddate) = MONTH(CURDATE()) AND YEAR(cm.createddate) = YEAR(CURDATE())"
        base_query += " AND MONTH(createddate) = MONTH(CURDATE()) AND YEAR(createddate) = YEAR(CURDATE())"
        count_query += " AND MONTH(createddate) = MONTH(CURDATE()) AND YEAR(createddate) = YEAR(CURDATE())"
        time_query += " AND MONTH(createddate) = MONTH(CURDATE()) AND YEAR(createddate) = YEAR(CURDATE())"
        category_query += " AND MONTH(cm.createddate) = MONTH(CURDATE()) AND YEAR(cm.createddate) = YEAR(CURDATE())"
        list_query += date_filter
        
    time_query += " GROUP BY DATE(createddate) ORDER BY DATE(createddate) ASC"
    category_query += " GROUP BY cat.category_id, cat.category_name ORDER BY category_total DESC"
        
    list_query += " ORDER BY cm.createddate DESC LIMIT 50"
        
    try:
        cursor.execute(base_query)
        result = cursor.fetchone()
        total_sales = result['total'] if result and result['total'] else 0.0
        
        cursor.execute(count_query)
        cnt_result = cursor.fetchone()
        delivered_orders = cnt_result['count'] if cnt_result else 0
        
        cursor.execute(list_query)
        delivered_list_raw = cursor.fetchall()
        
        # Convert Decimal and datetime for JSON serialization
        delivered_list = []
        for order in delivered_list_raw:
            delivered_list.append({
                'order_id': order['order_id'],
                'amount': float(order['amount']) if order['amount'] else 0.0,
                'date': str(order['date']) if order['date'] else '',
                'customer': order['customer']
            })
            
        # Fetch Timeline Sales
        cursor.execute(time_query)
        timeline_raw = cursor.fetchall()
        timeline_data = {
            'labels': [str(row['date_val']) for row in timeline_raw],
            'values': [float(row['daily_total']) for row in timeline_raw]
        }
        
        # Fetch Category Sales
        cursor.execute(category_query)
        category_raw = cursor.fetchall()
        category_data = {
            'labels': [row['category_name'] for row in category_raw],
            'values': [float(row['category_total'] or 0) for row in category_raw]
        }
        
        return jsonify({
            'total_sales': float(total_sales),
            'delivered_orders': delivered_orders,
            'delivered_list': delivered_list,
            'timeline': timeline_data,
            'category_distribution': category_data
        })
    except Exception as e:
        print("API ERR:", str(e))
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# ========== COURIER ROUTES ==========
# ========== COURIER ROUTES (ALREADY DEFINED ABOVE) ==========
# Duplicate removed.

# ========== PUBLIC ROUTES ==========
@app.route('/')
def home():
    return "Ecomart Backend Running"

@app.route('/login', methods=['GET', 'POST'])
def login():
    # Deprecated legacy backend login form. Redirect all to React frontend single login page.
    return redirect("http://localhost:5173/login")

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/categories')
def categories():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True, buffered=True)

    cursor.execute("SELECT * FROM tbl_item")
    items = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template('category.html', items=items)

if __name__ == '__main__':
    app.run(debug=True)

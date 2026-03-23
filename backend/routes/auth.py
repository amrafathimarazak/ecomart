from flask import Blueprint, request, jsonify, session, current_app
from db import get_db_connection
import mysql.connector
import hmac
import hashlib
import secrets
from datetime import datetime, timedelta
from utils.email import send_email

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    
    # Extended validation to include address and pin
    required_fields = ['email', 'password', 'firstName', 'lastName', 'phone', 'address', 'pin']
    if not all(k in data for k in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    cursor = None
    try:
        cursor = conn.cursor(dictionary=True, buffered=True)
        # check if email exists
        cursor.execute("SELECT * FROM tbl_login WHERE email = %s", (data['email'],))
        if cursor.fetchone():
            return jsonify({'error': 'Email already exists'}), 409

        # 1. Insert into tbl_login
        # Note: In production, password MUST be hashed!
        sql_login = "INSERT INTO tbl_login (email, password, logintype) VALUES (%s, %s, 'customer')"
        cursor.execute(sql_login, (data['email'], data['password']))
        login_id = cursor.lastrowid

        # 2. Insert into tbl_customer with new fields
        sql_cust = """
            INSERT INTO tbl_customer 
            (login_id, cust_fname, cust_lname, cust_mail, cust_phone, cust_address, cust_pin, createdat) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
        """
        cursor.execute(sql_cust, (
            login_id, 
            data['firstName'], 
            data['lastName'], 
            data['email'], 
            data['phone'],
            data['address'],
            data['pin']
        ))
        
        conn.commit()
        return jsonify({'message': 'User registered successfully', 'login_id': login_id}), 201

    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if cursor:
            cursor.close()
        conn.close()

@auth_bp.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'error': 'Email and password required'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True, buffered=True)
        # Query tbl_login - check if email exists first
        sql = "SELECT * FROM tbl_login WHERE email = %s"
        cursor.execute(sql, (email,))
        user = cursor.fetchone()
        
        # Debug logging
        if user:
            print(f"User found: {email}, password from DB: {user.get('password')}, password sent: {password}")
        else:
            print(f"No user found with email: {email}")
        
        # Check if user exists and password matches
        if user and user['password'] == password:


            # Fetch customer details based on login type
            customer_info = {}
            if user['logintype'] == 'customer':
                cursor.execute("SELECT * FROM tbl_customer WHERE login_id = %s", (user['login_id'],))
                cust = cursor.fetchone()
                if cust:
                    customer_info = cust
            elif user['logintype'] == 'admin':
                # Admin doesn't have additional details table
                customer_info = {'admin_id': user['login_id']}
            elif user['logintype'] == 'staff':
                cursor.execute("SELECT * FROM tbl_staff WHERE login_id = %s", (user['login_id'],))
                staff = cursor.fetchone()
                if staff:
                    customer_info = staff
            elif user['logintype'] == 'courier':
                cursor.execute("SELECT * FROM tbl_courier WHERE login_id = %s", (user['login_id'],))
                courier = cursor.fetchone()
                if courier:
                    customer_info = courier

            # Save to Session
            session.permanent = True
            session['login_id'] = user['login_id']
            session['logintype'] = user['logintype']
            session['email'] = user['email']
            
            if user['logintype'] == 'customer' and customer_info:
                session['customer_id'] = customer_info.get('customer_id')
                session['customer_name'] = f"{customer_info.get('cust_fname', '')} {customer_info.get('cust_lname', '')}"
            elif user['logintype'] == 'admin':
                session['admin_id'] = user['login_id']
            elif user['logintype'] == 'staff' and customer_info:
                session['staff_id'] = customer_info.get('staff_id')
                session['staff_name'] = f"{customer_info.get('f_name', '')} {customer_info.get('l_name', '')}"
                session['staff_designation'] = customer_info.get('destination')
            elif user['logintype'] == 'courier' and customer_info:
                session['courier_id'] = customer_info.get('courier_id')

            # Generate a bridge token so React can redirect to Flask & create server session
            bridge_token = hmac.new(
                current_app.secret_key.encode(),
                f"{user['login_id']}:{user['logintype']}".encode(),
                hashlib.sha256
            ).hexdigest()

            return jsonify({
                'message': 'Login successful',
                'bridge_token': bridge_token,
                'user': {
                    'id': user['login_id'],
                    'email': user['email'],
                    'type': user['logintype'],
                    'details': customer_info
                }
            }), 200
        else:
            # DETAILED DEBUGGING
            if not user:
               return jsonify({'error': f'DEBUG: Email {email} not found in tbl_login'}), 401
            
            db_pass = user['password']
            return jsonify({
                'error': f'DEBUG: Password mismatch. DB len={len(db_pass)} vs Input len={len(password)}. DB val="{db_pass}" vs Input val="{password}"'
            }), 401
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if cursor:
            cursor.close()
        conn.close()

@auth_bp.route('/api/profile/update', methods=['POST'])
def update_profile():
    data = request.get_json()
    login_id = data.get('login_id')
    user_type = data.get('type')
    new_email = data.get('email')
    
    if not login_id or not user_type:
        return jsonify({'error': 'User identification required'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    cursor = None
    try:
        cursor = conn.cursor(dictionary=True, buffered=True)
        
        # 1. Update Email if changed
        if new_email:
            # Check if email is already taken by another user
            cursor.execute("SELECT login_id FROM tbl_login WHERE email = %s AND login_id != %s", (new_email, login_id))
            if cursor.fetchone():
                return jsonify({'error': 'Email already in use by another account'}), 409
            
            # Update tbl_login
            cursor.execute("UPDATE tbl_login SET email = %s WHERE login_id = %s", (new_email, login_id))
            
            # Sync with detail tables
            if user_type == 'customer':
                cursor.execute("UPDATE tbl_customer SET cust_mail = %s WHERE login_id = %s", (new_email, login_id))
            elif user_type == 'staff':
                cursor.execute("UPDATE tbl_staff SET staff_mail = %s WHERE login_id = %s", (new_email, login_id))
            elif user_type == 'courier':
                cursor.execute("UPDATE tbl_courier SET email = %s WHERE login_id = %s", (new_email, login_id))

        # 2. Update Password if provided
        if data.get('password'):
            sql_pass = "UPDATE tbl_login SET password = %s WHERE login_id = %s"
            cursor.execute(sql_pass, (data['password'], login_id))

        # 3. Update Details based on type
        if user_type == 'staff':
            sql_staff = """
                UPDATE tbl_staff 
                SET f_name = %s, l_name = %s, staff_phone = %s 
                WHERE login_id = %s
            """
            f_name = data.get('f_name') or data.get('firstName')
            l_name = data.get('l_name') or data.get('lastName')
            phone = data.get('phone')
            
            if f_name or l_name or phone:
                cursor.execute(sql_staff, (f_name, l_name, phone, login_id))

        elif user_type == 'customer':
            sql_cust = """
                UPDATE tbl_customer 
                SET cust_fname = %s, cust_lname = %s, cust_phone = %s, cust_address = %s
                WHERE login_id = %s
            """
            f_name = data.get('firstName') or data.get('f_name')
            l_name = data.get('lastName') or data.get('l_name')
            phone = data.get('phone')
            address = data.get('address')
            
            cursor.execute(sql_cust, (f_name, l_name, phone, address, login_id))
        
        elif user_type == 'courier':
            sql_courier = """
                UPDATE tbl_courier 
                SET courier_name = %s, courier_ph = %s, courier_addr = %s
                WHERE login_id = %s
            """
            name = data.get('f_name') or data.get('firstName')
            phone = data.get('phone')
            address = data.get('address')
            
            cursor.execute(sql_courier, (name, phone, address, login_id))

        conn.commit()
        
        # Fetch updated user to return
        # Re-using login logic to fetch full object would be best, or just return success
        # Let's return success for now.
        return jsonify({'message': 'Profile updated successfully'}), 200

    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if cursor:
            cursor.close()
        conn.close()

@auth_bp.route('/api/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json()
    email = data.get('email')

    if not email:
        return jsonify({'error': 'Email is required'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    cursor = None
    try:
        cursor = conn.cursor(dictionary=True, buffered=True)
        # Check if email exists
        cursor.execute("SELECT * FROM tbl_login WHERE email = %s", (email,))
        user = cursor.fetchone()

        if not user:
            # Return success even if not found to prevent email enumeration
            return jsonify({'message': 'If an account exists with this email, a reset link has been sent.'}), 200

        # Generate a secure token
        token = secrets.token_urlsafe(32)

        # Store the token
        cursor.execute(
            "INSERT INTO tbl_password_resets (email, token) VALUES (%s, %s)",
            (email, token)
        )
        conn.commit()

        # Get user's first name for the email (optional, but nice)
        first_name = "Customer"
        if user['logintype'] == 'customer':
            cursor.execute("SELECT cust_fname FROM tbl_customer WHERE login_id = %s", (user['login_id'],))
            cust = cursor.fetchone()
            if cust:
                first_name = cust['cust_fname']

        # Send the email
        reset_link = f"http://localhost:5173/reset-password?token={token}"
        subject = "Ecomart Password Reset Request"
        body = f"""
        <h2>Password Reset Request</h2>
        <p>Hi {first_name},</p>
        <p>We received a request to reset your Ecomart password.</p>
        <p>Click the link below to set a new password. This link will be valid for a short time.</p>
        <p><a href="{reset_link}">{reset_link}</a></p>
        <br/>
        <p>If you didn't request this, you can safely ignore this email.</p>
        <p>Best regards,<br/>The Ecomart Team</p>
        """
        send_email(subject, email, body)

        return jsonify({'message': 'If an account exists with this email, a reset link has been sent.'}), 200

    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if cursor:
            cursor.close()
        conn.close()


@auth_bp.route('/api/reset-password', methods=['POST'])
def reset_password():
    data = request.get_json()
    token = data.get('token')
    new_password = data.get('new_password')

    if not token or not new_password:
        return jsonify({'error': 'Token and new password are required'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    cursor = None
    try:
        cursor = conn.cursor(dictionary=True, buffered=True)
        
        # Validate token and check expiration (e.g., valid for 1 hour)
        expiration_time = datetime.now() - timedelta(hours=1)
        cursor.execute(
            "SELECT email FROM tbl_password_resets WHERE token = %s AND created_at >= %s ORDER BY created_at DESC LIMIT 1",
            (token, expiration_time)
        )
        reset_record = cursor.fetchone()

        if not reset_record:
            return jsonify({'error': 'Invalid or expired token'}), 400

        email = reset_record['email']

        # Update the password
        cursor.execute("UPDATE tbl_login SET password = %s WHERE email = %s", (new_password, email))
        
        # Delete used token (and any other expired tokens for cleanup)
        cursor.execute("DELETE FROM tbl_password_resets WHERE email = %s", (email,))
        
        conn.commit()
        return jsonify({'message': 'Password has been successfully reset. You can now log in.'}), 200

    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if cursor:
            cursor.close()
        conn.close()


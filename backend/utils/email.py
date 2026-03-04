from flask_mail import Mail, Message
from flask import current_app
import os
import threading

mail = Mail()

def init_mail(app):
    # Configure mail settings. 
    # Use environment variables or default to a testing configuration
    app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'True').lower() in ['true', '1']
    app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', 'your_email@gmail.com')
    app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', 'your_app_password')
    app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER', 'your_email@gmail.com')
    
    mail.init_app(app)

def send_async_email(app, msg):
    with app.app_context():
        try:
            mail.send(msg)
            print(f"Email sent to {msg.recipients}")
        except Exception as e:
            print(f"Failed to send email: {e}")

def send_email(subject, recipients, html_body):
    """
    Utility function to send emails asynchronously so it doesn't block the API response.
    """
    if not isinstance(recipients, list):
        recipients = [recipients]
        
    msg = Message(
        subject=subject,
        recipients=recipients,
        html=html_body
    )
    
    # We use threading to send the email asynchronously
    app = current_app._get_current_object()
    thread = threading.Thread(target=send_async_email, args=[app, msg])
    thread.start()

# --- Email Templates ---

def send_order_confirmation_email(user_email, user_name, order_id, total_amount):
    subject = f"Ecomart Order Confirmation - #{order_id}"
    body = f"""
    <h2>Thank you for your order, {user_name}!</h2>
    <p>We've successfully received your order <strong>#{order_id}</strong>.</p>
    <p>Total Amount: <strong>₹{total_amount}</strong></p>
    <p>We'll notify you once it ships.</p>
    <br/>
    <p>Thank you for shopping sustainably with Ecomart!</p>
    """
    send_email(subject, user_email, body)

def send_order_shipped_email(user_email, user_name, order_id):
    subject = f"Your Ecomart Order #{order_id} has shipped!"
    body = f"""
    <h2>Good news, {user_name}!</h2>
    <p>Your order <strong>#{order_id}</strong> is on its way to you.</p>
    <p>You can track the status on your profile page.</p>
    <br/>
    <p>Thank you for shopping sustainably with Ecomart!</p>
    """
    send_email(subject, user_email, body)

def send_order_cancelled_email(user_email, user_name, order_id):
    subject = f"Ecomart Order Cancelled - #{order_id}"
    body = f"""
    <h2>Hi {user_name},</h2>
    <p>Your order <strong>#{order_id}</strong> has been cancelled.</p>
    <p>If you have any questions, please contact our support team.</p>
    <br/>
    <p>Best regards,<br/>The Ecomart Team</p>
    """
    send_email(subject, user_email, body)

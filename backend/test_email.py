from flask import Flask
from flask_mail import Mail, Message
import os

app = Flask(__name__)
# This exactly mirrors what is in your utils/email.py
app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'True').lower() in ['true', '1']
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', 'your_email@gmail.com')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', 'your_app_password')
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER', 'your_email@gmail.com')

mail = Mail(app)

with app.app_context():
    try:
        msg = Message('Test Email', recipients=['customer@ecomart.com'], body='This is a test run.')
        mail.send(msg)
        print('Email sent successfully')
    except Exception as e:
        print(f'Error sending email: {e}')

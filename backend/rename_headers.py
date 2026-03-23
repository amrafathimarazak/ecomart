import os
import glob
import re

directory = r'c:\Users\HP\ecomart\backend\templates\admin'
files = glob.glob(os.path.join(directory, '*.html'))

replacements = [
    # Orders
    (r'<title>Manage Orders', r'<title>Courier Assignment'),
    (r'<h2>Manage Orders</h2>', r'<h2>Courier Assignment</h2>'),
    
    # Staff - staff is already Staff Management in titles mostly, but let's check
    (r'<title>Manage Staff', r'<title>Staff Management'),
    (r'<h2>Manage Staff</h2>', r'<h2>Staff Management</h2>'),
    
    # Customers
    (r'<title>Manage Customers', r'<title>Customer Management'),
    (r'<h2>Manage Customers</h2>', r'<h2>Customer Management</h2>'),
    
    # Deliveries
    (r'<title>Delivery Management', r'<title>Courier & Delivery Management'),
    (r'<h2>Delivery Management</h2>', r'<h2>Courier & Delivery Management</h2>'),
    
    # Feedbacks
    (r'<title>Customer Feedbacks', r'<title>Review & Feedback Management'),
    (r'<h2>Customer Feedbacks</h2>', r'<h2>Review & Feedback Management</h2>')
]

for filepath in files:
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    new_content = content
    for pattern, repl in replacements:
        new_content = re.sub(pattern, repl, new_content)
        
    if content != new_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f'Updated headers in {os.path.basename(filepath)}')

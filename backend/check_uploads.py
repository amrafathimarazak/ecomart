import os
from flask import Flask

# Create a dummy app to load config or manual check
# Better to read app.py but let's try to inspect directory structure relative to app.py
backend_dir = os.path.dirname(os.path.abspath(__file__))
static_dir = os.path.join(backend_dir, 'static')
uploads_dir = os.path.join(static_dir, 'uploads')
products_dir = os.path.join(uploads_dir, 'products')

print(f"Backend Dir: {backend_dir}")
print(f"Products Upload Dir: {products_dir}")

if os.path.exists(products_dir):
    print("Directory exists.")
    files = os.listdir(products_dir)
    print(f"Files in directory: {files}")
else:
    print("Directory does NOT exist.")

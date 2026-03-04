import os

backend_dir = os.path.dirname(os.path.abspath(__file__))
uploads_dir = os.path.join(backend_dir, 'static', 'uploads', 'products')

files = os.listdir(uploads_dir)
for f in files:
    if "Toothbrush" in f and "Bamboo" in f:
        old_path = os.path.join(uploads_dir, f)
        new_path = os.path.join(uploads_dir, "bamboo_toothbrush.jpg")
        os.rename(old_path, new_path)
        print(f"Renamed {f} to bamboo_toothbrush.jpg")
        break

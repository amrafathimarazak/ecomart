import zipfile
import os

def zipdir(path, ziph):
    # ziph is zipfile handle
    for root, dirs, files in os.walk(path):
        # Exclude directories
        dirs[:] = [d for d in dirs if d not in ['node_modules', 'venv', '__pycache__', '.git', '.vscode', '.gemini', 'dist']]
        for file in files:
            file_path = os.path.join(root, file)
            # Calculate relative path for archive - relative to ecomart root
            # path is c:\Users\HP\ecomart
            # rel_path should be ecomart/backend/app.py etc.
            rel_path = os.path.relpath(file_path, os.path.dirname(path))
            
            # Skip the zip file itself if it's being written inside
            if file.endswith('.zip'):
                continue
                
            print(f"Adding {rel_path}")
            try:
                ziph.write(file_path, rel_path)
            except OSError as e:
                print(f"Skipping {file_path}: {e}")

# Save zip in frontend directory where we have permissions
output_path = os.path.join(os.path.dirname(__file__), 'ecomart_backup.zip')
source_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')) # c:\Users\HP\ecomart

print(f"Zipping {source_path} to {output_path}")

try:
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipdir(source_path, zipf)
    print(f"Zip created successfully at {output_path}")
except Exception as e:
    print(f"Error creating zip: {e}")

import requests

try:
    response = requests.get('http://localhost:5000/api/products')
    if response.status_code == 200:
        data = response.json()
        print(f"Fetched {len(data)} products.")
        for p in data:
            print(f"ID: {p['item_id']}, Name: {p['item_name']}, Categories: {p.get('category_ids')}")
    else:
        print(f"Error: {response.status_code}")
except Exception as e:
    print(f"Exception: {e}")

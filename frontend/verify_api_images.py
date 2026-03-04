import requests

try:
    response = requests.get('http://localhost:5000/api/products/37')
    if response.status_code == 200:
        data = response.json()
        print("Product Name:", data.get('item_name'))
        print("Main Image:", data.get('item_image'))
        print("Additional Images:", data.get('images'))
    else:
        print(f"Error: {response.status_code}")
except Exception as e:
    print(f"Exception: {e}")

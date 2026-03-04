import requests
import json

def test_api():
    # Need to know a product ID. Let's guess 1 or find max ID.
    # Or just list products first.
    try:
        r = requests.get('http://127.0.0.1:5000/api/products')
        if r.status_code == 200:
            products = r.json()
            if len(products) > 0:
                pid = products[0]['item_id']
                print(f"Testing Product ID: {pid}")
                
                r_detail = requests.get(f'http://127.0.0.1:5000/api/products/{pid}')
                if r_detail.status_code == 200:
                    detail = r_detail.json()
                    print(json.dumps(detail, indent=2))
                    
                    if 'buying_options' in detail:
                        print("\nBuying Options present!")
                    else:
                        print("\nBuying Options MISSING!")
                        
                    if 'sustainability_description' in detail:
                        print("Sustainability Description present!")
                    else:
                        print("Sustainability Description MISSING!")
                else:
                    print(f"Failed to get details: {r_detail.status_code}")
            else:
                print("No products found.")
        else:
            print(f"Failed to list products: {r.status_code}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_api()

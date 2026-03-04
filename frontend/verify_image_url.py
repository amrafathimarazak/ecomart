import requests

def verify_image():
    url = "http://localhost:5000/static/uploads/products/haakaa_brush.png"
    try:
        r = requests.head(url)
        print(f"Checking {url}...")
        if r.status_code == 200:
            print("Image accessible! (200 OK)")
            print(f"Content-Type: {r.headers.get('Content-Type')}")
            print(f"Content-Length: {r.headers.get('Content-Length')}")
        else:
            print(f"Image NOT found! Status: {r.status_code}")
    except Exception as e:
        print(f"Error checking URL: {e}")

if __name__ == "__main__":
    verify_image()

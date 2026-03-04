import urllib.request, json
try:
    req2 = urllib.request.Request('http://localhost:5000/api/admin/sales_test_unguarded?period=all')
    with urllib.request.urlopen(req2) as f2:
        print("Analytics response:", f2.read().decode('utf-8'))
except urllib.error.HTTPError as e:
    print(f"HTTP ERROR: {e.code}")
    print(e.read().decode('utf-8', errors='ignore'))
except Exception as e:
    print("OTHER ERROR:", e)

import urllib.request, urllib.parse, json, http.cookiejar

cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

# Login via the correct /api/login route with JSON payload
req = urllib.request.Request('http://localhost:5000/api/login', 
                             data=json.dumps({'email': 'amrafathimarazak@gmail.com', 'password': '111', 'logintype': 'admin'}).encode('utf-8'),
                             headers={'Content-Type': 'application/json'})
try:
    with opener.open(req) as f:
        resp = f.read().decode('utf-8')
        print("Login response:", resp)
    
    # Now fetch analytics
    req2 = urllib.request.Request('http://localhost:5000/api/admin/sales?period=all')
    with opener.open(req2) as f2:
        print("Analytics response:", f2.read().decode('utf-8'))
except urllib.error.HTTPError as e:
    print(f"HTTP ERROR: {e.code}")
    print(e.read().decode('utf-8', errors='ignore'))
except Exception as e:
    print("OTHER ERROR:", e)

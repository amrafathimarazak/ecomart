import mysql.connector

try:
    conn = mysql.connector.connect(host='localhost', user='root', password='ecomart@1979', database='ecomart')
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT email, password FROM tbl_login WHERE logintype='staff'")
    creds = cursor.fetchall()
    print("STAFF CREDENTIALS:", creds)
except Exception as e:
    print("Error:", e)
finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()

import mysql.connector

conn = mysql.connector.connect(host='localhost', user='root', password='ecomart@1979', database='ecomart')
cursor = conn.cursor(dictionary=True)

cursor.execute("""
    SELECT c.courier_name, c.courier_ph, l.email, l.password 
    FROM tbl_courier c
    JOIN tbl_login l ON c.login_id = l.login_id
""")
rows = cursor.fetchall()

print("COURIER CREDENTIALS:")
for row in rows:
    print(f"  Name     : {row['courier_name']}")
    print(f"  Email    : {row['email']}")
    print(f"  Password : {row['password']}")
    print(f"  Phone    : {row['courier_ph']}")
    print()

conn.close()

import mysql.connector

conn = mysql.connector.connect(host='localhost', user='root', password='ecomart@1979', database='ecomart')
cursor = conn.cursor(dictionary=True)

# Individual delivery partners who work for Ecomart (short emails to fit DB column)
partners = [
    ('Arjun Sharma', 'arjun@eco.com', '9876501234', 'Koramangala, Bangalore'),
    ('Priya Menon',  'priya@eco.com', '9123456780', 'Indiranagar, Bangalore'),
    ('Ravi Kumar',   'ravi@eco.com',  '9988001122', 'Whitefield, Bangalore'),
]

try:
    for name, email, phone, addr in partners:
        cursor.execute('SELECT login_id FROM tbl_login WHERE email=%s', (email,))
        if cursor.fetchone():
            print(f'Skipped (exists): {name}')
            continue

        cursor.execute(
            "INSERT INTO tbl_login (email, password, logintype) VALUES (%s, %s, 'courier')",
            (email, 'delivery123')
        )
        login_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO tbl_courier (staff_id, email, courier_name, courier_addr, courier_ph, login_id) VALUES (1, %s, %s, %s, %s, %s)",
            (email, name, addr, phone, login_id)
        )
        print(f'Added: {name}  |  Email: {email}  |  Password: delivery123')

    conn.commit()
    print('All done!')
except Exception as e:
    conn.rollback()
    print('Error:', e)
finally:
    cursor.close()
    conn.close()

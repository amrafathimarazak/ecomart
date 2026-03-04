import mysql.connector
try:
    conn = mysql.connector.connect(host='localhost', user='root', password='ecomart@1979', database='ecomart')
    cursor = conn.cursor()
    tables = ['tbl_delivery', 'tbl_cartmaster', 'tbl_payment', 'tbl_customer', 'tbl_courier']
    with open('db_schema.txt', 'w') as f:
        for t in tables:
            cursor.execute('DESCRIBE ' + t)
            f.write(f"--- {t} ---\n")
            for row in cursor.fetchall():
                f.write(f"  {row[0]} ({row[1]})\n")
except Exception as e:
    with open('db_schema.txt', 'w') as f:
        f.write(str(e))

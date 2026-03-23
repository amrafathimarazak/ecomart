import mysql.connector
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}
conn = mysql.connector.connect(**db_config)
cursor = conn.cursor()
cursor.execute('DESCRIBE tbl_staff')
for row in cursor.fetchall():
    print(row)
cursor.execute('DESCRIBE tbl_login')
for row in cursor.fetchall():
    print(row)

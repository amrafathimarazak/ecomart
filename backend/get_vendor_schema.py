import mysql.connector
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}
conn = mysql.connector.connect(**db_config)
cursor = conn.cursor()
cursor.execute('DESCRIBE tbl_vendor')
print('tbl_vendor:')
for row in cursor.fetchall():
    print(row)
cursor.execute('SELECT logintype FROM tbl_login GROUP BY logintype')
print('logintypes:')
for row in cursor.fetchall():
    print(row)
conn.close()

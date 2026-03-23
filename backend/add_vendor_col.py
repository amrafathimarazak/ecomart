import mysql.connector
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}
conn = mysql.connector.connect(**db_config)
cursor = conn.cursor()
try:
    cursor.execute('ALTER TABLE tbl_vendor ADD COLUMN status VARCHAR(20) DEFAULT "active"')
    conn.commit()
    print("Added status to tbl_vendor")
except Exception as e:
    print("Error:", e)
conn.close()

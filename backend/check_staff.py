import mysql.connector

conn = mysql.connector.connect(host='localhost',user='root',password='ecomart@1979',database='ecomart')
cursor = conn.cursor(dictionary=True)
cursor.execute('DESCRIBE tbl_staff')
for row in cursor.fetchall():
    print(f"{row['Field']} - {row['Type']} - Nullable: {row['Null']}")

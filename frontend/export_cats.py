import mysql.connector
db_config = {'host': 'localhost', 'user': 'root', 'password': 'ecomart@1979', 'database': 'ecomart'}
conn = mysql.connector.connect(**db_config)
cursor = conn.cursor(dictionary=True)
cursor.execute('SELECT category_id, category_name, image_url FROM tbl_category')
rows = cursor.fetchall()
with open('cat_results.txt', 'w', encoding='utf-8') as f:
    for row in rows:
        f.write(str(row) + '\n')
conn.close()
print("DONE")

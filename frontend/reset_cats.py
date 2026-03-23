import mysql.connector
db_config = {'host': 'localhost', 'user': 'root', 'password': 'ecomart@1979', 'database': 'ecomart'}
conn = mysql.connector.connect(**db_config)
cursor = conn.cursor()
# Reset problematic image URLs to NULL to trigger defaults in Home.jsx
cursor.execute("UPDATE tbl_category SET image_url = NULL WHERE category_id IN (5, 6, 41, 42)")
conn.commit()
conn.close()
print("SUCCESS")

import mysql.connector

conn = mysql.connector.connect(host='localhost', user='root', password='ecomart@1979', database='ecomart')
cur = conn.cursor()
try:
    cur.execute("ALTER TABLE tbl_item ADD COLUMN is_active TINYINT(1) NOT NULL DEFAULT 1")
    conn.commit()
    print("Column is_active added successfully.")
except mysql.connector.Error as e:
    if "Duplicate column" in str(e):
        print("Column already exists — skipping.")
    else:
        print(f"Error: {e}")
finally:
    conn.close()

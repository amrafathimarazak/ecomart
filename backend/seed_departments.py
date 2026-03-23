import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

departments = [
    'Operations',
    'Warehouse',
    'Customer Support',
    'Logistics',
    'Marketing',
    'Finance',
    'IT',
    'HR',
]

conn = mysql.connector.connect(**db_config)
cursor = conn.cursor()

# Check if table exists and if there are already rows
try:
    cursor.execute("SELECT COUNT(*) FROM tbl_department")
    count = cursor.fetchone()[0]
    print(f"tbl_department already has {count} rows.")
    if count == 0:
        for d in departments:
            cursor.execute("INSERT INTO tbl_department (dept_name) VALUES (%s)", (d,))
        conn.commit()
        print(f"Inserted {len(departments)} departments.")
    else:
        cursor.execute("SELECT * FROM tbl_department")
        rows = cursor.fetchall()
        print("Existing departments:")
        for r in rows:
            print(r)
except Exception as e:
    print(f"Error: {e}")
finally:
    cursor.close()
    conn.close()

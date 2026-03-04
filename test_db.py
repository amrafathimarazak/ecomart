from db_config import get_db_connection

conn = get_db_connection()
if conn:
    print("✓ Successfully connected to ecomart database!")
    cursor = conn.cursor()
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    print(f"\nFound {len(tables)} tables:")
    for table in tables:
        print(f"  - {table[0]}")
    conn.close()
else:
    print("✗ Failed to connect to database")

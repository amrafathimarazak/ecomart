
import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def check_cols():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM tbl_category LIMIT 1")
        row = cursor.fetchone()
        if row:
            print("--- Columns ---")
            for col in row.keys():
                print(col)
            print("--- End Columns ---")
        else:
            print("Table is empty, checking description")
            cursor.execute("DESCRIBE tbl_category")
            print(cursor.fetchall())
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_cols()

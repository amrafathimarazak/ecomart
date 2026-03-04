
import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ecomart@1979',
    'database': 'ecomart'
}

def add_description_column():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()

    try:
        print("Adding 'description' column to tbl_item...")
        cursor.execute("ALTER TABLE tbl_item ADD COLUMN description TEXT")
        conn.commit()
        print("Column added successfully.")
    except mysql.connector.Error as err:
        if err.errno == 1060: # Duplicate column name
            print("Column 'description' already exists.")
        else:
            print(f"Error: {err}")
    finally:
        conn.close()

if __name__ == "__main__":
    add_description_column()

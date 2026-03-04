import mysql.connector

conn = mysql.connector.connect(host='localhost', user='root', password='ecomart@1979', database='ecomart')
cursor = conn.cursor()

try:
    cursor.execute("SELECT courier_id, login_id FROM tbl_courier WHERE courier_name LIKE '%Rapid%'")
    row = cursor.fetchone()
    
    if row:
        courier_id, login_id = row
        print(f'Found: courier_id={courier_id}, login_id={login_id}')
        
        # Remove delivery assignments for this courier
        cursor.execute('DELETE FROM tbl_delivery WHERE courier_id = %s', (courier_id,))
        print(f'Removed {cursor.rowcount} delivery assignment(s)')
        
        # Delete from tbl_courier
        cursor.execute('DELETE FROM tbl_courier WHERE courier_id = %s', (courier_id,))
        
        # Delete login account
        cursor.execute('DELETE FROM tbl_login WHERE login_id = %s', (login_id,))
        
        conn.commit()
        print('Rapid Delivery Bros deleted successfully!')
    else:
        print('Not found in database')

except Exception as e:
    conn.rollback()
    print('Error:', e)
finally:
    cursor.close()
    conn.close()

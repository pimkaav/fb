import pymysql


def get_connection():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='root',
        database='shoes',
        cursorclass=pymysql.cursors.DictCursor
    )


def run_query(query, params=(), fetch=None):
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute(query, params)
            if fetch == 'one': return cursor.fetchone()
            if fetch == 'all': return cursor.fetchall()
            conn.commit()
            return cursor.lastrowid
    finally:
        conn.close()


def auth(login, password):
    query = """
        SELECT u.user_id, u.username, u.first_name, r.role_name 
        FROM Users u 
        JOIN Roles r ON r.role_id = u.role_id
        WHERE u.username = %s AND u.passw = %s
    """

    return run_query(query, (login, password), fetch='one')
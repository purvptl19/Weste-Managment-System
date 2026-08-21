
import oracledb

DB_USER = "scott"
DB_PASSWORD = "tiger"
DB_HOST = "localhost"
DB_PORT = 1521
DB_SERVICE_NAME = "ORCL"

DSN = oracledb.makedsn(DB_HOST, DB_PORT, service_name=DB_SERVICE_NAME)

def get_connection():

    connection = oracledb.connect(
        user=DB_USER,
        password=DB_PASSWORD,
        dsn=DSN,
    )
    return connection

def test_connection():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 'Connected to ' || sys_context('USERENV','DB_NAME') FROM dual")
        print(cursor.fetchone()[0])
        cursor.close()
        conn.close()
    except oracledb.Error as e:
        print("Connection failed:", e)

if __name__ == "__main__":
    test_connection()

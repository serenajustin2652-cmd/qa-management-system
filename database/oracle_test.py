import oracledb

try:
    connection = oracledb.connect(
        user="system",
        password="admin",
        dsn="192.168.1.57:1521/xepdb1"
    )

    print("Oracle Connected Successfully!")

    connection.close()

except Exception as e:
    print("Connection Failed:")
    print(e)
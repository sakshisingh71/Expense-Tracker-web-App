import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        port=3307,
        user="root",
        password="your password"
    )

    print("✅ Connected successfully!")

    conn.close()

except mysql.connector.Error as err:
    print("❌", err)

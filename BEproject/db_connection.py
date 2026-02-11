import mysql.connector

def get_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Arthaay20@",
            database="crop_system"
        )

       # if conn.is_connected():
        #    print("✅ Database connected successfully")

        return conn

    except mysql.connector.Error as e:
        print("❌ Database connection failed:", e)
        return None


# Test connection
if __name__ == "__main__":
    connection = get_connection()

    if connection:
        connection.close()
        print("🔒 Connection closed")

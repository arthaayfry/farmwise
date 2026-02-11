from db_connection import get_connection
import hashlib
import re
import mysql.connector


# ----------------------------
# Hash Password
# ----------------------------
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# ----------------------------
# SIGN UP
# ----------------------------
def signup():
    print("\n=== SIGN UP ===")

    contact = input("Enter Contact Number (10 digits): ").strip()
    username = input("Enter Username: ").strip()
    password = input("Enter Password: ").strip()

    # Validation
    if not re.fullmatch(r"\d{10}", contact):
        print("❌ Contact number must be exactly 10 digits")
        return

    if len(password) < 4:
        print("❌ Password must be at least 4 characters")
        return

    hashed_pw = hash_password(password)

    conn = get_connection()

    if not conn:
        print("❌ Database not connected")
        return

    cursor = conn.cursor()

    try:
        query = """
        INSERT INTO users (contact_no, username, password)
        VALUES (%s, %s, %s)
        """

        cursor.execute(query, (contact, username, hashed_pw))
        conn.commit()

        print("✅ Account created successfully")

    except mysql.connector.errors.IntegrityError as e:

        # Duplicate primary key
        if "Duplicate" in str(e):
            print("❌ Contact number is already in use")
        else:
            print("❌ Signup failed:", e)

    finally:
        conn.close()


# ----------------------------
# LOGIN
# ----------------------------
def login():
    print("\n=== LOGIN ===")

    contact = input("Enter Contact Number: ").strip()
    password = input("Enter Password: ").strip()

    hashed_pw = hash_password(password)

    conn = get_connection()

    if not conn:
        print("❌ Database not connected")
        return None

    cursor = conn.cursor()

    # SQL Injection Safe Query
    query = """
    SELECT contact_no
    FROM users
    WHERE contact_no = %s AND password = %s
    """

    cursor.execute(query, (contact, hashed_pw))
    user = cursor.fetchone()

    conn.close()

    if user:
        print("✅ Login successful")
        return contact   # Store logged-in user
    else:
        print("❌ Invalid contact number or password")
        return None


# ----------------------------
# MAIN MENU
# ----------------------------
def main():

    logged_in_user = None

    while True:

        print("\n====================")
        print(" CROP SYSTEM LOGIN ")
        print("====================")
        print("1. Sign Up")
        print("2. Login")
        print("3. Exit")
        print("====================")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            signup()

        elif choice == "2":
            user = login()

            if user:
                logged_in_user = user
                print("\n➡️ Logged in as:", logged_in_user)
                break

        elif choice == "3":
            print("👋 Exiting system")
            return

        else:
            print("❌ Invalid choice")


    # After successful login
    print("\n🔓 Access granted. Continue to main system here.")
    # Example:
    # run_system(logged_in_user)


if __name__ == "__main__":
    main()

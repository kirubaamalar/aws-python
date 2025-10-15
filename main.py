from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import bcrypt

app = Flask(__name__)
CORS(app)  # allow frontend requests (from React)

# ---------- MySQL Configuration ----------
db_config = {
    "host": "localhost",
    "user": "root",           # change this to your MySQL username
    "password": "root",  # change this to your MySQL password
    "database": "registration"
}

# ---------- Create Table (Run Once) ----------
def create_table():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100),
                email VARCHAR(100) UNIQUE,
                password_hash VARCHAR(255)
            )
        """)
        conn.commit()
        cursor.close()
        conn.close()
        print("✅ users table ready.")
    except Error as e:
        print("Error while creating table:", e)

# ---------- Register API ----------
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    name = data.get('name')
    email = data.get('email')
    password = data.get('password')

    if not all([name, email, password]):
        return jsonify({"error": "All fields are required"}), 400

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()

        # Check if email already exists
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        existing_user = cursor.fetchone()
        if existing_user:
            return jsonify({"error": "Email already registered"}), 400

        # Hash the password before storing
        hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        # Insert into database
        cursor.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
            (name, email, hashed_pw)
        )
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message": "Registration successful"}), 201

    except Error as e:
        print("Database Error:", e)
        return jsonify({"error": "Database error"}), 500


if __name__ == '__main__':
    create_table()
    app.run(host='0.0.0.0', port=5000, debug=True)

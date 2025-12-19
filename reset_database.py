import sqlite3
import os
import sys

def reset_database():
    print("Resetting database...", flush=True)
    print("", flush=True)
    
    # Delete existing database
    if os.path.exists("database.db"):
        os.remove("database.db")
        print("✓ Old database deleted", flush=True)
    else:
        print("• No existing database found", flush=True)
    
    # Create new database
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)
    print("✓ Users table created", flush=True)
    
    # Create tasks table
    cursor.execute("""
        CREATE TABLE tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT,
            description TEXT,
            priority TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    print("✓ Tasks table created", flush=True)
    
    # Insert admin user
    cursor.execute(
        "INSERT INTO users(username, password) VALUES (?, ?)",
        ("admin", "admin123")
    )
    conn.commit()
    print("✓ Admin user created", flush=True)
    
    # Verify admin user
    cursor.execute("SELECT * FROM users WHERE username='admin'")
    user = cursor.fetchone()
    
    print("", flush=True)
    if user:
        print("="*50, flush=True)
        print("DATABASE READY!", flush=True)
        print("="*50, flush=True)
        print(f"User ID: {user[0]}", flush=True)
        print(f"Username: {user[1]}", flush=True)
        print(f"Password: {user[2]}", flush=True)
        print("="*50, flush=True)
        print("", flush=True)
        print("You can now login with:", flush=True)
        print("  Username: admin", flush=True)
        print("  Password: admin123", flush=True)
        print("="*50, flush=True)
    else:
        print("✗ ERROR: Admin user not created!", flush=True)
    
    conn.close()
    print("", flush=True)
    print("Press Enter to exit...", flush=True)
    input()

if __name__ == "__main__":
    try:
        reset_database()
    except Exception as e:
        print(f"ERROR: {e}", flush=True)
        print("Press Enter to exit...", flush=True)
        input()
        sys.exit(1)
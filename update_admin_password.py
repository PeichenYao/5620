#!/usr/bin/env python3
"""
Update admin password in database
"""

import sqlite3
import werkzeug.security

def update_admin_password():
    """Update admin password in database"""

    password = "111111"
    new_hash = werkzeug.security.generate_password_hash(password)

    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Update the admin user password
        cursor.execute("""
            UPDATE users
            SET password_hash = ?
            WHERE username = 'admin'
        """, (new_hash,))

        conn.commit()
        conn.close()

        print(f"✅ Admin password updated successfully!")
        print(f"Username: admin")
        print(f"Password: {password}")
        print(f"Hash: {new_hash}")

        # Verify the update
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()
        cursor.execute("SELECT username, password_hash FROM users WHERE username = 'admin'")
        result = cursor.fetchone()
        conn.close()

        if result:
            print(f"\n✅ Verification successful:")
            print(f"Username: {result[0]}")
            print(f"Hash updated: {result[1][:50]}...")
        else:
            print("❌ Verification failed: admin user not found")

    except Exception as e:
        print(f"❌ Error updating password: {e}")

if __name__ == "__main__":
    update_admin_password()
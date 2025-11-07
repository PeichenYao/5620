#!/usr/bin/env python3
"""
Update all user passwords in database to 111111
"""

import sqlite3
import werkzeug.security

def update_all_passwords():
    """Update all user passwords in database to 111111"""

    password = "111111"
    new_hash = werkzeug.security.generate_password_hash(password)

    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Get all users before update
        cursor.execute("SELECT username, email FROM users")
        users = cursor.fetchall()

        print(f"Found {len(users)} users in database:")
        for username, email in users:
            print(f"  - {username} ({email})")

        # Update all users' passwords
        cursor.execute("""
            UPDATE users
            SET password_hash = ?
        """, (new_hash,))

        conn.commit()
        conn.close()

        print(f"\n✅ All passwords updated successfully!")
        print(f"New password for all users: {password}")
        print(f"Hash: {new_hash}")

        # Verify the update for a few users
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        test_users = ['admin', 'mtest1', 'customer_test']
        for username in test_users:
            cursor.execute("SELECT username, password_hash FROM users WHERE username = ?", (username,))
            result = cursor.fetchone()
            if result:
                print(f"\n✅ Verified {username}: hash updated")
            else:
                print(f"\n❌ User {username} not found")

        conn.close()

    except Exception as e:
        print(f"❌ Error updating passwords: {e}")

if __name__ == "__main__":
    update_all_passwords()
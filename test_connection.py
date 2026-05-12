"""
MariaDB Connection Test Script
Requirements: pip install PyMySQL
"""

import pymysql
import sys

def test_connection():
    print("Connecting to DB...")
    try:
        conn = pymysql.connect(
            host='host',        # Host where the server is located
            user='username',    # Username to log in as
            password='pwd',     # Password for the user
            database='db',      # Database to use
            port=247,           # Default MySQL port is 3306
            charset='utf8mb4',  # Standard character set
        )

        print("✅ Connection successful!")

        with conn.cursor() as cursor:
            # Check server version
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            print(f"   Server version : {version[0]}")

            # Check current database
            cursor.execute("SELECT DATABASE()")
            db = cursor.fetchone()
            print(f"   Current database: {db[0]}")

            # Create a test table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS test_ping (
                    id   INT AUTO_INCREMENT PRIMARY KEY,
                    msg  VARCHAR(100),
                    ts   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Insert a row
            cursor.execute("INSERT INTO test_ping (msg) VALUES (%s)", ("hello from python",))
            conn.commit()

            # Read it back
            cursor.execute("SELECT id, msg, ts FROM test_ping ORDER BY id DESC LIMIT 1")
            row = cursor.fetchone()
            print(f"   Last test row   : id={row[0]}, msg='{row[1]}', ts={row[2]}")

        conn.close()
        print("\n🎉 All checks passed — MariaDB is ready for your app.")

    except pymysql.err.OperationalError as e:
        print(f"\n❌ Connection failed: {e}")
        print("\nTroubleshooting tips:")
        print("  • Is the container running?  →  docker compose up -d")
        print("  • Wait a few seconds for MariaDB to fully start, then retry.")
        print("  • Double-check credentials in DB_CONFIG match docker-compose.yml.")
        sys.exit(1)


if __name__ == "__main__":
    test_connection()

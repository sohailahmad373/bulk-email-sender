#!/usr/bin/env python3
"""
Database Migration Runner
Applies SQL migration files to the database
"""

import os
import sys
from pathlib import Path

# Add parent directory to path to import config
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    import psycopg2
    from config import Config
except ImportError as e:
    print(f"Error: Missing required dependencies: {e}")
    print("Please install: pip install psycopg2-binary python-dotenv")
    sys.exit(1)


def get_db_connection():
    """Get database connection from config"""
    try:
        conn = psycopg2.connect(
            host=Config.DB_HOST,
            database=Config.DB_NAME,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            port=Config.DB_PORT
        )
        return conn
    except Exception as e:
        print(f"Error connecting to database: {e}")
        print("\nPlease ensure:")
        print("1. PostgreSQL is running")
        print("2. Database exists")
        print("3. .env file has correct DATABASE_URL or DB_* variables")
        sys.exit(1)


def run_migration(migration_file: str, rollback: bool = False):
    """Run a migration file"""
    file_path = Path(__file__).parent / migration_file
    
    if not file_path.exists():
        print(f"Error: Migration file not found: {migration_file}")
        sys.exit(1)
    
    print(f"\n{'Rolling back' if rollback else 'Applying'} migration: {migration_file}")
    print("=" * 60)
    
    # Read SQL file
    with open(file_path, 'r') as f:
        sql = f.read()
    
    # Execute migration
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        conn.commit()
        print(f"✓ Migration {'rolled back' if rollback else 'applied'} successfully!")
        
        # Show created tables
        if not rollback:
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                ORDER BY table_name
            """)
            tables = cursor.fetchall()
            print(f"\nDatabase tables ({len(tables)}):")
            for table in tables:
                print(f"  - {table[0]}")
        
        cursor.close()
    except Exception as e:
        conn.rollback()
        print(f"✗ Error running migration: {e}")
        sys.exit(1)
    finally:
        conn.close()


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: py run_migration.py <migration_file> [--rollback]")
        print("\nExample:")
        print("  py run_migration.py 001_initial_schema.sql")
        print("  py run_migration.py 001_initial_schema_rollback.sql")
        sys.exit(1)
    
    migration_file = sys.argv[1]
    rollback = '--rollback' in sys.argv or 'rollback' in migration_file.lower()
    
    # Confirm rollback
    if rollback:
        print("\n⚠️  WARNING: This will DELETE data from your database!")
        response = input("Are you sure you want to rollback? (yes/no): ")
        if response.lower() != 'yes':
            print("Rollback cancelled.")
            sys.exit(0)
    
    run_migration(migration_file, rollback)
    print("\n✓ Done!")


if __name__ == '__main__':
    main()

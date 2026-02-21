from sqlalchemy import text, create_engine
import os

DB_URL = "sqlite:///./fleet_management.db"
engine = create_engine(DB_URL)

print("Starting DB fix...")

try:
    with engine.connect() as conn:
        print("Checking maintenance_logs table...")
        # Add is_completed column if it doesn't exist
        try:
            conn.execute(text("ALTER TABLE maintenance_logs ADD COLUMN is_completed INTEGER DEFAULT 0"))
            print("Added is_completed column.")
        except Exception as e:
            print(f"is_completed column might already exist: {e}")

        # Update vehicle statuses
        print("Migrating vehicle statuses...")
        conn.execute(text("UPDATE vehicles SET status = 'Idle' WHERE status = 'Available'"))
        conn.execute(text("UPDATE vehicles SET status = 'In Shop' WHERE status = 'In Service'"))
        conn.execute(text("UPDATE vehicles SET status = 'Out of Service' WHERE status = 'Retired'"))
        
        conn.commit()
        print("DB fix applied successfully.")
except Exception as e:
    print(f"Error fixing DB: {e}")

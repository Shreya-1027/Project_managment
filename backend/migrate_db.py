#!/usr/bin/env python3
"""Quick database migration script to add archived_by and archived_at columns"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import engine
from sqlalchemy import text

def migrate():
    with engine.connect() as conn:
        try:
            # Add archived_by column if it doesn't exist
            conn.execute(text("""
                ALTER TABLE projects 
                ADD COLUMN IF NOT EXISTS archived_by VARCHAR,
                ADD COLUMN IF NOT EXISTS archived_at TIMESTAMP
            """))
            conn.commit()
            print("✓ Database migration completed successfully")
            print("✓ Added columns: archived_by, archived_at")
        except Exception as e:
            print(f"✗ Migration failed: {e}")
            sys.exit(1)

if __name__ == "__main__":
    migrate()

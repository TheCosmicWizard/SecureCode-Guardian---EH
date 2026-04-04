"""
Database Migration Script for SecureCode Guardian
Adds new columns and tables for version comparison and issue tracking
"""

import sqlite3
import os

def migrate_database(db_path='database/securecode.db'):
    """Migrate database to support new features"""
    
    print("🔄 Starting database migration...")
    
    # Backup existing database
    if os.path.exists(db_path):
        backup_path = db_path + '.backup'
        import shutil
        shutil.copy2(db_path, backup_path)
        print(f"📁 Database backed up to {backup_path}")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if new columns exist
        cursor.execute("PRAGMA table_info(scan_results)")
        columns = [column[1] for column in cursor.fetchall()]
        
        # Add new columns to scan_results if they don't exist
        new_columns = [
            ('issue_status', 'TEXT'),
            ('issue_hash', 'TEXT'),
            ('introduced_version_id', 'INTEGER'),
            ('resolved_version_id', 'INTEGER'),
            ('updated_at', 'TIMESTAMP')
        ]
        
        for column_name, column_def in new_columns:
            if column_name not in columns:
                cursor.execute(f"ALTER TABLE scan_results ADD COLUMN {column_name} {column_def}")
                print(f"✅ Added column {column_name} to scan_results")
        
        # Set default values for new columns
        cursor.execute("UPDATE scan_results SET issue_status = 'new' WHERE issue_status IS NULL")
        cursor.execute("UPDATE scan_results SET updated_at = CURRENT_TIMESTAMP WHERE updated_at IS NULL")
        
        # Create issue_tracking table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS issue_tracking (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                issue_hash TEXT NOT NULL,
                issue_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                file_path TEXT NOT NULL,
                line_number INTEGER,
                description TEXT NOT NULL,
                first_seen_version_id INTEGER NOT NULL,
                last_seen_version_id INTEGER,
                resolved_version_id INTEGER,
                status TEXT DEFAULT 'active',
                occurrence_count INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects (id),
                FOREIGN KEY (first_seen_version_id) REFERENCES project_versions (id),
                FOREIGN KEY (last_seen_version_id) REFERENCES project_versions (id),
                FOREIGN KEY (resolved_version_id) REFERENCES project_versions (id),
                UNIQUE(project_id, issue_hash)
            )
        """)
        print("✅ Created issue_tracking table")
        
        # Create version_comparisons table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS version_comparisons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                base_version_id INTEGER NOT NULL,
                compare_version_id INTEGER NOT NULL,
                new_issues_count INTEGER DEFAULT 0,
                existing_issues_count INTEGER DEFAULT 0,
                resolved_issues_count INTEGER DEFAULT 0,
                comparison_data TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects (id),
                FOREIGN KEY (base_version_id) REFERENCES project_versions (id),
                FOREIGN KEY (compare_version_id) REFERENCES project_versions (id),
                UNIQUE(base_version_id, compare_version_id)
            )
        """)
        print("✅ Created version_comparisons table")
        
        # Create new indexes
        indexes = [
            ("idx_scan_results_issue_hash", "scan_results", "issue_hash"),
            ("idx_scan_results_issue_status", "scan_results", "issue_status"),
            ("idx_issue_tracking_project_id", "issue_tracking", "project_id"),
            ("idx_issue_tracking_hash", "issue_tracking", "issue_hash"),
            ("idx_issue_tracking_status", "issue_tracking", "status"),
            ("idx_version_comparisons_project", "version_comparisons", "project_id"),
            ("idx_version_comparisons_versions", "version_comparisons", "base_version_id, compare_version_id")
        ]
        
        for index_name, table_name, columns in indexes:
            try:
                cursor.execute(f"CREATE INDEX IF NOT EXISTS {index_name} ON {table_name}({columns})")
                print(f"✅ Created index {index_name}")
            except sqlite3.Error as e:
                print(f"⚠️  Index {index_name} already exists or error: {e}")
        
        # Update existing scan results with issue hashes
        cursor.execute("SELECT COUNT(*) FROM scan_results WHERE issue_hash IS NULL")
        null_hash_count = cursor.fetchone()[0]
        
        if null_hash_count > 0:
            print(f"🔄 Updating {null_hash_count} existing scan results with issue hashes...")
            
            cursor.execute("""
                SELECT id, file_path, issue_type, description, line_number 
                FROM scan_results 
                WHERE issue_hash IS NULL
            """)
            
            results = cursor.fetchall()
            
            import hashlib
            for result_id, file_path, issue_type, description, line_number in results:
                # Generate issue hash
                hash_input = f"{file_path}:{issue_type}:{description}"
                if line_number:
                    hash_input += f":{line_number}"
                issue_hash = hashlib.sha256(hash_input.encode()).hexdigest()[:16]
                
                cursor.execute(
                    "UPDATE scan_results SET issue_hash = ? WHERE id = ?",
                    (issue_hash, result_id)
                )
            
            print(f"✅ Updated {len(results)} scan results with issue hashes")
        
        conn.commit()
        print("🎉 Database migration completed successfully!")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Migration failed: {e}")
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()
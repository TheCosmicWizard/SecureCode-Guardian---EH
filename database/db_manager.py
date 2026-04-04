import sqlite3
import os
from datetime import datetime
from typing import Optional, Dict

class DatabaseManager:
    def __init__(self, db_path='database/securecode.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database with schema"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        with sqlite3.connect(self.db_path) as conn:
            with open('database/schema.sql', 'r') as f:
                conn.executescript(f.read())
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def create_project(self, name, description=''):
        """Create new project"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO projects (name, description) VALUES (?, ?)",
                (name, description)
            )
            return cursor.lastrowid
    
    def get_projects(self):
        """Get all projects"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.*, 
                       COUNT(pv.id) as version_count,
                       MAX(pv.created_at) as last_scan
                FROM projects p
                LEFT JOIN project_versions pv ON p.id = pv.project_id
                GROUP BY p.id
                ORDER BY p.updated_at DESC
            """)
            return [dict(row) for row in cursor.fetchall()]
    
    def create_version(self, project_id, version, file_path):
        """Create new project version with auto-increment if version exists"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Check if version already exists
            cursor.execute(
                "SELECT COUNT(*) as count FROM project_versions WHERE project_id = ? AND version = ?",
                (project_id, version)
            )
            
            if cursor.fetchone()['count'] > 0:
                # Auto-increment version
                cursor.execute(
                    "SELECT version FROM project_versions WHERE project_id = ? ORDER BY created_at DESC LIMIT 1",
                    (project_id,)
                )
                last_version = cursor.fetchone()
                if last_version:
                    try:
                        # Try to parse version as semantic version
                        parts = last_version['version'].split('.')
                        if len(parts) >= 3:
                            parts[2] = str(int(parts[2]) + 1)
                            version = '.'.join(parts)
                        else:
                            # Fallback: append timestamp
                            import time
                            version = f"{version}.{int(time.time()) % 10000}"
                    except:
                        # Fallback: append timestamp
                        import time
                        version = f"{version}.{int(time.time()) % 10000}"
            
            cursor.execute(
                "INSERT INTO project_versions (project_id, version, file_path) VALUES (?, ?, ?)",
                (project_id, version, file_path)
            )
            return cursor.lastrowid, version
    
    def get_project_versions(self, project_id):
        """Get versions for a project"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT pv.*, 
                       COUNT(sr.id) as issue_count,
                       COUNT(CASE WHEN sr.severity = 'Critical' THEN 1 END) as critical_count
                FROM project_versions pv
                LEFT JOIN scan_results sr ON pv.id = sr.version_id AND sr.status = 'open'
                WHERE pv.project_id = ?
                GROUP BY pv.id
                ORDER BY pv.created_at DESC
            """, (project_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def save_scan_results(self, version_id, results):
        """Save scan results with issue tracking support"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            for result in results:
                # Generate issue hash for tracking
                import hashlib
                hash_input = f"{result['file']}:{result['type']}:{result['description']}"
                if result.get('line'):
                    hash_input += f":{result['line']}"
                issue_hash = hashlib.sha256(hash_input.encode()).hexdigest()[:16]
                
                cursor.execute("""
                    INSERT INTO scan_results 
                    (version_id, issue_type, severity, file_path, line_number, 
                     description, details, issue_hash, introduced_version_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    version_id,
                    result['type'],
                    result['severity'],
                    result['file'],
                    result.get('line', 0),
                    result['description'],
                    result.get('details', ''),
                    issue_hash,
                    version_id  # First time seeing this issue
                ))
    
    def get_previous_version(self, project_id: int, current_version_id: int) -> Optional[int]:
        """Get the previous version ID for comparison"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id FROM project_versions 
                WHERE project_id = ? AND id < ? AND scan_status = 'completed'
                ORDER BY created_at DESC 
                LIMIT 1
            """, (project_id, current_version_id))
            
            result = cursor.fetchone()
            return result['id'] if result else None
    
    def get_version_comparison_data(self, base_version_id: int, compare_version_id: int) -> Optional[Dict]:
        """Get saved version comparison data"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT comparison_data, created_at FROM version_comparisons
                WHERE base_version_id = ? AND compare_version_id = ?
            """, (base_version_id, compare_version_id))
            
            result = cursor.fetchone()
            if result:
                import json
                return {
                    'data': json.loads(result['comparison_data']),
                    'created_at': result['created_at']
                }
            return None
    
    def get_scan_results(self, version_id):
        """Get scan results for version"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM scan_results 
                WHERE version_id = ? 
                ORDER BY severity DESC, file_path
            """, (version_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def update_version_status(self, version_id, status, risk_score=0):
        """Update version scan status and risk score"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE project_versions SET scan_status = ?, risk_score = ? WHERE id = ?",
                (status, risk_score, version_id)
            )
    
    def get_project_versions_by_version_id(self, version_id):
        """Get project version info by version ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT pv.*, p.name as project_name
                FROM project_versions pv
                JOIN projects p ON pv.project_id = p.id
                WHERE pv.id = ?
            """, (version_id,))
            result = cursor.fetchone()
            return [dict(result)] if result else []
    
    def validate_project_name(self, name):
        """Validate project name - moved from security utils for database context"""
        if not name or len(name) < 1 or len(name) > 100:
            return False
        
        # Allow alphanumeric, spaces, hyphens, underscores
        import re
        if not re.match(r'^[a-zA-Z0-9\s\-_]+$', name):
            return False
        
        return True
        """Get dashboard statistics"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Total projects
            cursor.execute("SELECT COUNT(*) as count FROM projects")
            total_projects = cursor.fetchone()['count']
            
            # Total issues
            cursor.execute("SELECT COUNT(*) as count FROM scan_results WHERE status = 'open'")
            total_issues = cursor.fetchone()['count']
            
            # Issues by severity
            cursor.execute("""
                SELECT severity, COUNT(*) as count 
                FROM scan_results 
                WHERE status = 'open' 
                GROUP BY severity
            """)
            severity_stats = {row['severity']: row['count'] for row in cursor.fetchall()}
            
            # Recent scans
            cursor.execute("""
                SELECT p.name, pv.version, pv.risk_score, pv.created_at
                FROM project_versions pv
                JOIN projects p ON pv.project_id = p.id
                ORDER BY pv.created_at DESC
                LIMIT 5
            """)
            recent_scans = [dict(row) for row in cursor.fetchall()]
            
            return {
                'total_projects': total_projects,
                'total_issues': total_issues,
                'severity_stats': severity_stats,
                'recent_scans': recent_scans
            }
    
    def get_project_versions_by_version_id(self, version_id):
        """Get project version info by version ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT pv.*, p.name as project_name
                FROM project_versions pv
                JOIN projects p ON pv.project_id = p.id
                WHERE pv.id = ?
            """, (version_id,))
            result = cursor.fetchone()
            return [dict(result)] if result else []
    
    def get_project_by_id(self, project_id):
        """Get project by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def update_project(self, project_id, name, description=''):
        """Update project"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE projects SET name = ?, description = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (name, description, project_id)
            )
            return cursor.rowcount > 0
    
    def delete_project(self, project_id):
        """Delete project and all related data"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Delete scan results first
            cursor.execute("""
                DELETE FROM scan_results 
                WHERE version_id IN (
                    SELECT id FROM project_versions WHERE project_id = ?
                )
            """, (project_id,))
            
            # Delete project versions
            cursor.execute("DELETE FROM project_versions WHERE project_id = ?", (project_id,))
            
            # Delete project
            cursor.execute("DELETE FROM projects WHERE id = ?", (project_id,))
            
            return cursor.rowcount > 0
    
    def delete_version(self, version_id):
        """Delete project version and related scan results"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Delete scan results
            cursor.execute("DELETE FROM scan_results WHERE version_id = ?", (version_id,))
            
            # Delete version
            cursor.execute("DELETE FROM project_versions WHERE id = ?", (version_id,))
            
            return cursor.rowcount > 0
    
    def get_version_by_id(self, version_id):
        """Get version by ID with project info"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT pv.*, p.name as project_name, p.description as project_description
                FROM project_versions pv
                JOIN projects p ON pv.project_id = p.id
                WHERE pv.id = ?
            """, (version_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_scan_results_with_stats(self, version_id):
        """Get scan results with statistics and proper null handling"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get all results
            cursor.execute("""
                SELECT * FROM scan_results 
                WHERE version_id = ? 
                ORDER BY 
                    CASE severity 
                        WHEN 'Critical' THEN 1 
                        WHEN 'High' THEN 2 
                        WHEN 'Medium' THEN 3 
                        WHEN 'Low' THEN 4 
                        ELSE 5 
                    END,
                    file_path, line_number
            """, (version_id,))
            results = [dict(row) for row in cursor.fetchall()]
            
            # Get statistics with proper null handling
            cursor.execute("""
                SELECT 
                    severity,
                    COUNT(*) as count,
                    COUNT(DISTINCT file_path) as files_affected
                FROM scan_results 
                WHERE version_id = ? AND status = 'open'
                GROUP BY severity
            """, (version_id,))
            
            severity_stats = {}
            for row in cursor.fetchall():
                severity_stats[row['severity']] = {
                    'count': max(0, row['count'] or 0), 
                    'files': max(0, row['files_affected'] or 0)
                }
            
            # Ensure all severity levels are present
            for severity in ['Critical', 'High', 'Medium', 'Low']:
                if severity not in severity_stats:
                    severity_stats[severity] = {'count': 0, 'files': 0}
            
            # Get file statistics
            cursor.execute("""
                SELECT 
                    file_path,
                    COUNT(*) as issue_count,
                    COUNT(CASE WHEN severity = 'Critical' THEN 1 END) as critical_count,
                    COUNT(CASE WHEN severity = 'High' THEN 1 END) as high_count
                FROM scan_results 
                WHERE version_id = ? AND status = 'open'
                GROUP BY file_path
                ORDER BY critical_count DESC, high_count DESC, issue_count DESC
            """, (version_id,))
            
            file_stats = {}
            for row in cursor.fetchall():
                file_stats[row['file_path']] = {
                    'issue_count': max(0, row['issue_count'] or 0),
                    'critical_count': max(0, row['critical_count'] or 0),
                    'high_count': max(0, row['high_count'] or 0)
                }
            
            # Count total open issues
            total_issues = len([r for r in results if r.get('status', 'open') == 'open'])
            
            return {
                'results': results,
                'severity_stats': severity_stats,
                'file_stats': file_stats,
                'total_issues': max(0, total_issues)
            }
    def get_dashboard_stats(self):
        """Get dashboard statistics with proper null handling and chart data"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Total projects
            cursor.execute("SELECT COUNT(*) as count FROM projects")
            total_projects = cursor.fetchone()['count'] or 0
            
            # Total issues (only open ones)
            cursor.execute("SELECT COUNT(*) as count FROM scan_results WHERE status = 'open'")
            total_issues = cursor.fetchone()['count'] or 0
            
            # Issues by severity with proper handling
            cursor.execute("""
                SELECT severity, COUNT(*) as count 
                FROM scan_results 
                WHERE status = 'open' 
                GROUP BY severity
            """)
            severity_results = cursor.fetchall()
            severity_stats = {}
            for row in severity_results:
                severity_stats[row['severity']] = max(0, row['count'] or 0)
            
            # Ensure all severity levels are present
            for severity in ['Critical', 'High', 'Medium', 'Low']:
                if severity not in severity_stats:
                    severity_stats[severity] = 0
            
            # Recent scans with proper null handling
            cursor.execute("""
                SELECT p.name, pv.version, 
                       COALESCE(pv.risk_score, 0) as risk_score, 
                       pv.created_at
                FROM project_versions pv
                JOIN projects p ON pv.project_id = p.id
                WHERE pv.scan_status = 'completed'
                ORDER BY pv.created_at DESC
                LIMIT 5
            """)
            recent_scans = []
            for row in cursor.fetchall():
                scan_data = dict(row)
                # Ensure risk_score is never null
                scan_data['risk_score'] = max(0, scan_data['risk_score'] or 0)
                recent_scans.append(scan_data)
            
            # Chart data for severity distribution
            severity_chart_data = {
                'labels': ['Critical', 'High', 'Medium', 'Low'],
                'values': [
                    severity_stats.get('Critical', 0),
                    severity_stats.get('High', 0),
                    severity_stats.get('Medium', 0),
                    severity_stats.get('Low', 0)
                ]
            }
            
            # Fallback for empty data
            if sum(severity_chart_data['values']) == 0:
                severity_chart_data = {
                    'labels': ['No Data'],
                    'values': [1]
                }
            
            # Version trend data (last 10 versions)
            cursor.execute("""
                SELECT pv.version, pv.created_at,
                       COUNT(sr.id) as issue_count,
                       COALESCE(pv.risk_score, 0) as risk_score
                FROM project_versions pv
                LEFT JOIN scan_results sr ON pv.id = sr.version_id AND sr.status = 'open'
                WHERE pv.scan_status = 'completed'
                GROUP BY pv.id, pv.version, pv.created_at, pv.risk_score
                ORDER BY pv.created_at DESC
                LIMIT 10
            """)
            
            version_data = cursor.fetchall()
            version_chart_data = {
                'labels': [],
                'values': []
            }
            
            if version_data:
                # Reverse to show chronological order
                version_data = list(reversed(version_data))
                version_chart_data['labels'] = [f"v{row['version']}" for row in version_data]
                version_chart_data['values'] = [row['issue_count'] or 0 for row in version_data]
            else:
                # Fallback for no version data
                version_chart_data = {
                    'labels': ['No Versions'],
                    'values': [0]
                }
            
            return {
                'total_projects': max(0, total_projects),
                'total_issues': max(0, total_issues),
                'severity_stats': severity_stats,
                'recent_scans': recent_scans,
                'severity_chart_data': severity_chart_data,
                'version_chart_data': version_chart_data
            }
    
    def get_version_by_id(self, version_id):
        """Get version information by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT pv.*, p.name as project_name
                FROM project_versions pv
                JOIN projects p ON pv.project_id = p.id
                WHERE pv.id = ?
            """, (version_id,))
            result = cursor.fetchone()
            return dict(result) if result else None
    def get_project_by_id(self, project_id):
        """Get project by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.*, 
                       COUNT(pv.id) as version_count,
                       MAX(pv.created_at) as last_scan,
                       AVG(pv.risk_score) as avg_risk_score
                FROM projects p
                LEFT JOIN project_versions pv ON p.id = pv.project_id
                WHERE p.id = ?
                GROUP BY p.id
            """, (project_id,))
            result = cursor.fetchone()
            return dict(result) if result else None
    
    def update_project(self, project_id, name, description=''):
        """Update project"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE projects SET name = ?, description = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (name, description, project_id)
            )
            return cursor.rowcount > 0
    
    def delete_project(self, project_id):
        """Delete project and all associated data"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Delete scan results first (foreign key constraint)
            cursor.execute("""
                DELETE FROM scan_results 
                WHERE version_id IN (
                    SELECT id FROM project_versions WHERE project_id = ?
                )
            """, (project_id,))
            
            # Delete project versions
            cursor.execute("DELETE FROM project_versions WHERE project_id = ?", (project_id,))
            
            # Delete project
            cursor.execute("DELETE FROM projects WHERE id = ?", (project_id,))
            
            return cursor.rowcount > 0
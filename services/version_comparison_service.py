"""
Version Comparison Service for SecureCode Guardian
Handles version-to-version issue tracking and comparison logic
"""

import hashlib
import json
from typing import Dict, List, Tuple, Optional
from datetime import datetime


class VersionComparisonService:
    """Service for comparing security issues across project versions"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
    
    def generate_issue_hash(self, file_path: str, issue_type: str, description: str, line_number: int = None) -> str:
        """
        Generate GitHub-style issue hash using file + issue_type + line_number
        This ensures consistent tracking across versions
        """
        # Normalize file path (remove leading/trailing slashes, convert to lowercase)
        normalized_path = file_path.strip('/\\').lower().replace('\\', '/')
        
        # Create hash key using file + issue_type + line_number (GitHub-style)
        hash_components = [
            normalized_path,
            issue_type.lower().strip(),
            str(line_number or 0)  # Use 0 if no line number
        ]
        
        hash_key = '|'.join(hash_components)
        return hashlib.md5(hash_key.encode('utf-8')).hexdigest()
    
    def compare_versions(self, project_id: int, base_version_id: int, compare_version_id: int) -> Dict:
        """
        GitHub-style version comparison using file + issue_type + line_number matching
        
        Args:
            project_id: Project ID
            base_version_id: Previous version ID  
            compare_version_id: Current version ID
            
        Returns:
            Dict with categorized issues (new, existing, resolved)
        """
        try:
            # Get issues from both versions
            base_issues = self._get_version_issues(base_version_id)
            compare_issues = self._get_version_issues(compare_version_id)
            
            # Create GitHub-style issue maps using file + issue_type + line_number
            base_issue_map = {}
            compare_issue_map = {}
            
            # Process base version issues with GitHub-style hashing
            for issue in base_issues:
                issue_hash = self.generate_issue_hash(
                    issue['file_path'], 
                    issue['issue_type'], 
                    issue.get('description', ''),
                    issue.get('line_number')
                )
                base_issue_map[issue_hash] = issue
            
            # Process compare version issues with GitHub-style hashing
            for issue in compare_issues:
                issue_hash = self.generate_issue_hash(
                    issue['file_path'], 
                    issue['issue_type'], 
                    issue.get('description', ''),
                    issue.get('line_number')
                )
                compare_issue_map[issue_hash] = issue
            
            # Create sets for GitHub-style comparison
            base_hashes = set(base_issue_map.keys())
            compare_hashes = set(compare_issue_map.keys())
            
            # Categorize issues using set operations (GitHub-style)
            new_hashes = compare_hashes - base_hashes      # Issues not in previous version
            existing_hashes = compare_hashes & base_hashes  # Issues present in both
            resolved_hashes = base_hashes - compare_hashes  # Issues removed in new version
            
            # Build result arrays with detailed issue information
            new_issues = []
            existing_issues = []
            resolved_issues = []
            
            # New issues (✖ red)
            for issue_hash in new_hashes:
                issue = compare_issue_map[issue_hash].copy()
                issue['status'] = 'new'
                issue['issue_status'] = 'new'
                issue['hash'] = issue_hash
                issue['introduced_version_id'] = compare_version_id
                new_issues.append(issue)
            
            # Existing issues (⚠ yellow)  
            for issue_hash in existing_hashes:
                issue = compare_issue_map[issue_hash].copy()
                issue['status'] = 'existing'
                issue['issue_status'] = 'existing'
                issue['hash'] = issue_hash
                # Keep original introduction info if available
                base_issue = base_issue_map[issue_hash]
                issue['first_seen'] = base_issue.get('created_at')
                existing_issues.append(issue)
            
            # Resolved issues (✔ green)
            for issue_hash in resolved_hashes:
                issue = base_issue_map[issue_hash].copy()
                issue['status'] = 'resolved'
                issue['issue_status'] = 'resolved'
                issue['hash'] = issue_hash
                issue['resolved_version_id'] = compare_version_id
                resolved_issues.append(issue)
            
            # Update issue tracking
            self._update_issue_tracking(project_id, new_issues, existing_issues, resolved_issues, compare_version_id)
            
            # Create comparison summary
            comparison_data = {
                'new': new_issues,
                'existing': existing_issues,
                'resolved': resolved_issues,
                'summary': {
                    'new_count': len(new_issues),
                    'existing_count': len(existing_issues),
                    'resolved_count': len(resolved_issues),
                    'total_current': len(compare_issues),
                    'total_previous': len(base_issues)
                }
            }
            
            # Save comparison results
            self._save_comparison(project_id, base_version_id, compare_version_id, comparison_data)
            
            return comparison_data
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {
                'new': [],
                'existing': [],
                'resolved': [],
                'error': str(e),
                'summary': {
                    'new_count': 0,
                    'existing_count': 0,
                    'resolved_count': 0,
                    'total_current': 0,
                    'total_previous': 0
                }
            }
    
    def _normalize_issue_key(self, file_path: str, issue_type: str) -> str:
        """
        Normalize issue key for comparison
        
        Args:
            file_path: File path
            issue_type: Issue type
            
        Returns:
            Normalized key string
        """
        # Normalize file path (remove leading/trailing spaces, convert to lowercase)
        normalized_file = file_path.strip().lower()
        # Normalize separators (convert backslashes to forward slashes)
        normalized_file = normalized_file.replace('\\', '/')
        # Remove leading ./ if present
        if normalized_file.startswith('./'):
            normalized_file = normalized_file[2:]
        
        # Normalize issue type
        normalized_type = issue_type.strip().lower()
        
        return f"{normalized_file}:{normalized_type}"
    
    def _get_version_issues(self, version_id: int) -> List[Dict]:
        """Get all issues for a specific version"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM scan_results 
                WHERE version_id = ? AND status = 'open'
                ORDER BY file_path, line_number
            """, (version_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def _get_issue_hash(self, issue: Dict) -> str:
        """Generate hash for an issue"""
        return self.generate_issue_hash(
            issue['file_path'],
            issue['issue_type'],
            issue['description'],
            issue.get('line_number')
        )
    
    def _update_issue_tracking(self, project_id: int, new_issues: List, existing_issues: List, 
                             resolved_issues: List, current_version_id: int):
        """Update the issue tracking table"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            
            # Update new issues
            for issue in new_issues:
                issue_hash = self._get_issue_hash(issue)
                cursor.execute("""
                    INSERT OR REPLACE INTO issue_tracking 
                    (project_id, issue_hash, issue_type, severity, file_path, line_number, 
                     description, first_seen_version_id, last_seen_version_id, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'active')
                """, (
                    project_id, issue_hash, issue['issue_type'], issue['severity'],
                    issue['file_path'], issue.get('line_number'), issue['description'],
                    current_version_id, current_version_id
                ))
            
            # Update existing issues
            for issue in existing_issues:
                issue_hash = self._get_issue_hash(issue)
                cursor.execute("""
                    UPDATE issue_tracking 
                    SET last_seen_version_id = ?, occurrence_count = occurrence_count + 1,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE project_id = ? AND issue_hash = ?
                """, (current_version_id, project_id, issue_hash))
            
            # Update resolved issues
            for issue in resolved_issues:
                issue_hash = self._get_issue_hash(issue)
                cursor.execute("""
                    UPDATE issue_tracking 
                    SET status = 'resolved', resolved_version_id = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE project_id = ? AND issue_hash = ?
                """, (current_version_id, project_id, issue_hash))
    
    def _save_comparison(self, project_id: int, base_version_id: int, 
                        compare_version_id: int, comparison_data: Dict):
        """Save comparison results to database"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO version_comparisons
                (project_id, base_version_id, compare_version_id, 
                 new_issues_count, existing_issues_count, resolved_issues_count, comparison_data)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                project_id, base_version_id, compare_version_id,
                comparison_data['summary']['new_count'],
                comparison_data['summary']['existing_count'],
                comparison_data['summary']['resolved_count'],
                json.dumps(comparison_data)
            ))
    
    def get_version_comparison(self, base_version_id: int, compare_version_id: int) -> Optional[Dict]:
        """Retrieve saved version comparison"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT comparison_data FROM version_comparisons
                WHERE base_version_id = ? AND compare_version_id = ?
            """, (base_version_id, compare_version_id))
            
            result = cursor.fetchone()
            if result:
                return json.loads(result['comparison_data'])
            return None
    
    def get_issue_trends(self, project_id: int, limit: int = 10) -> Dict:
        """Get issue trends for dashboard charts"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get version-wise issue counts
            cursor.execute("""
                SELECT pv.version, pv.created_at,
                       COUNT(sr.id) as total_issues,
                       COUNT(CASE WHEN sr.severity = 'Critical' THEN 1 END) as critical,
                       COUNT(CASE WHEN sr.severity = 'High' THEN 1 END) as high,
                       COUNT(CASE WHEN sr.severity = 'Medium' THEN 1 END) as medium,
                       COUNT(CASE WHEN sr.severity = 'Low' THEN 1 END) as low
                FROM project_versions pv
                LEFT JOIN scan_results sr ON pv.id = sr.version_id AND sr.status = 'open'
                WHERE pv.project_id = ?
                GROUP BY pv.id, pv.version, pv.created_at
                ORDER BY pv.created_at DESC
                LIMIT ?
            """, (project_id, limit))
            
            trends = [dict(row) for row in cursor.fetchall()]
            
            # Get comparison data for recent versions
            cursor.execute("""
                SELECT vc.*, 
                       bv.version as base_version,
                       cv.version as compare_version
                FROM version_comparisons vc
                JOIN project_versions bv ON vc.base_version_id = bv.id
                JOIN project_versions cv ON vc.compare_version_id = cv.id
                WHERE vc.project_id = ?
                ORDER BY vc.created_at DESC
                LIMIT ?
            """, (project_id, limit))
            
            comparisons = [dict(row) for row in cursor.fetchall()]
            
            return {
                'trends': trends,
                'comparisons': comparisons
            }
    
    def get_project_issue_summary(self, project_id: int) -> Dict:
        """Get comprehensive issue summary for a project"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            
            # Active issues by severity
            cursor.execute("""
                SELECT severity, COUNT(*) as count
                FROM issue_tracking
                WHERE project_id = ? AND status = 'active'
                GROUP BY severity
            """, (project_id,))
            
            active_by_severity = {row['severity']: row['count'] for row in cursor.fetchall()}
            
            # Total resolved issues
            cursor.execute("""
                SELECT COUNT(*) as count FROM issue_tracking
                WHERE project_id = ? AND status = 'resolved'
            """, (project_id,))
            
            resolved_count = cursor.fetchone()['count']
            
            # Issue lifecycle stats
            cursor.execute("""
                SELECT 
                    AVG(occurrence_count) as avg_lifetime,
                    MAX(occurrence_count) as max_lifetime,
                    COUNT(*) as total_tracked
                FROM issue_tracking
                WHERE project_id = ?
            """, (project_id,))
            
            lifecycle = dict(cursor.fetchone())
            
            return {
                'active_by_severity': active_by_severity,
                'resolved_count': resolved_count,
                'lifecycle_stats': lifecycle,
                'total_active': sum(active_by_severity.values())
            }
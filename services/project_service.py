"""
Project service - centralized project management
"""
from database.db_manager import DatabaseManager
from utils.security import SecurityUtils

class ProjectService:
    """Service for project management operations"""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.security_utils = SecurityUtils()
    
    def get_all_projects(self):
        """Get all projects with statistics"""
        try:
            return self.db_manager.get_projects()
        except Exception as e:
            raise Exception(f"Failed to get projects: {str(e)}")
    
    def get_project(self, project_id):
        """Get project by ID with detailed information"""
        try:
            project = self.db_manager.get_project_by_id(project_id)
            if not project:
                return None
            
            # Get additional project statistics
            versions = self.db_manager.get_project_versions(project_id)
            
            # Calculate project health metrics
            total_issues = sum(v.get('issue_count', 0) for v in versions)
            critical_issues = sum(v.get('critical_count', 0) for v in versions)
            
            project['statistics'] = {
                'total_versions': len(versions),
                'total_issues': total_issues,
                'critical_issues': critical_issues,
                'latest_version': versions[0] if versions else None
            }
            
            return project
        except Exception as e:
            raise Exception(f"Failed to get project: {str(e)}")
    
    def create_project(self, data):
        """Create new project with validation"""
        try:
            # Validate required fields
            if not data or 'name' not in data:
                raise ValueError('Project name is required')
            
            name = data['name'].strip()
            description = data.get('description', '').strip()
            
            # Validate project name
            if not self.security_utils.validate_project_name(name):
                raise ValueError('Invalid project name. Use only letters, numbers, spaces, hyphens, and underscores.')
            
            # Check for duplicate names
            existing_projects = self.db_manager.get_projects()
            if any(p['name'].lower() == name.lower() for p in existing_projects):
                raise ValueError('Project name already exists')
            
            # Create project
            project_id = self.db_manager.create_project(name, description)
            
            # Return created project
            return self.get_project(project_id)
            
        except ValueError as e:
            raise e
        except Exception as e:
            raise Exception(f"Failed to create project: {str(e)}")
    
    def update_project(self, project_id, data):
        """Update project with validation"""
        try:
            # Check if project exists
            existing_project = self.db_manager.get_project_by_id(project_id)
            if not existing_project:
                raise ValueError('Project not found')
            
            # Validate required fields
            if not data or 'name' not in data:
                raise ValueError('Project name is required')
            
            name = data['name'].strip()
            description = data.get('description', '').strip()
            
            # Validate project name
            if not self.security_utils.validate_project_name(name):
                raise ValueError('Invalid project name. Use only letters, numbers, spaces, hyphens, and underscores.')
            
            # Check for duplicate names (excluding current project)
            existing_projects = self.db_manager.get_projects()
            if any(p['name'].lower() == name.lower() and p['id'] != project_id for p in existing_projects):
                raise ValueError('Project name already exists')
            
            # Update project
            success = self.db_manager.update_project(project_id, name, description)
            if not success:
                raise Exception('Update failed')
            
            # Return updated project
            return self.get_project(project_id)
            
        except ValueError as e:
            raise e
        except Exception as e:
            raise Exception(f"Failed to update project: {str(e)}")
    
    def delete_project(self, project_id):
        """Delete project and all associated data"""
        try:
            # Check if project exists
            existing_project = self.db_manager.get_project_by_id(project_id)
            if not existing_project:
                raise ValueError('Project not found')
            
            # Delete project (cascades to versions and scan results)
            success = self.db_manager.delete_project(project_id)
            if not success:
                raise Exception('Delete failed')
            
            return True
            
        except ValueError as e:
            raise e
        except Exception as e:
            raise Exception(f"Failed to delete project: {str(e)}")
    
    def get_project_versions(self, project_id):
        """Get all versions for a project"""
        try:
            # Verify project exists
            project = self.db_manager.get_project_by_id(project_id)
            if not project:
                raise ValueError('Project not found')
            
            return self.db_manager.get_project_versions(project_id)
            
        except ValueError as e:
            raise e
        except Exception as e:
            raise Exception(f"Failed to get project versions: {str(e)}")
    
    def get_project_statistics(self, project_id):
        """Get comprehensive project statistics"""
        try:
            project = self.db_manager.get_project_by_id(project_id)
            if not project:
                raise ValueError('Project not found')
            
            versions = self.db_manager.get_project_versions(project_id)
            
            # Calculate statistics
            stats = {
                'total_versions': len(versions),
                'total_scans': len([v for v in versions if v.get('scan_status') == 'completed']),
                'failed_scans': len([v for v in versions if v.get('scan_status') == 'failed']),
                'total_issues': sum(v.get('issue_count', 0) for v in versions),
                'critical_issues': sum(v.get('critical_count', 0) for v in versions),
                'average_risk_score': 0,
                'latest_scan': None,
                'version_trend': []
            }
            
            # Calculate average risk score
            completed_versions = [v for v in versions if v.get('scan_status') == 'completed' and v.get('risk_score') is not None]
            if completed_versions:
                stats['average_risk_score'] = sum(v['risk_score'] for v in completed_versions) / len(completed_versions)
                stats['latest_scan'] = completed_versions[0]  # Most recent
            
            # Version trend (last 10 versions)
            stats['version_trend'] = [{
                'version': v['version'],
                'risk_score': v.get('risk_score', 0),
                'issue_count': v.get('issue_count', 0),
                'created_at': v['created_at']
            } for v in versions[:10]]
            
            return stats
            
        except ValueError as e:
            raise e
        except Exception as e:
            raise Exception(f"Failed to get project statistics: {str(e)}")
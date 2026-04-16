"""
Project management routes
"""
from flask import Blueprint, request, jsonify
from services.project_service import ProjectService
from services.version_comparison_service import VersionComparisonService
from database.db_manager import DatabaseManager

project_bp = Blueprint('projects', __name__)
project_service = ProjectService()
db_manager = DatabaseManager()
version_comparison_service = VersionComparisonService(db_manager)

@project_bp.route('/', methods=['GET'])
def get_projects():
    """Get all projects"""
    try:
        print("Projects route hit")
        projects = project_service.get_all_projects()
        print(f"Response sent - {len(projects)} projects")
        return jsonify({
            'success': True,
            'data': projects
        })
    except Exception as e:
        print(f"Projects route error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@project_bp.route('/', methods=['POST'])
def create_project():
    """Create new project"""
    try:
        data = request.get_json()
        project = project_service.create_project(data)
        return jsonify({
            'success': True,
            'data': project
        }), 201
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@project_bp.route('/<int:project_id>', methods=['GET'])
def get_project(project_id):
    """Get project by ID"""
    try:
        project = project_service.get_project(project_id)
        if not project:
            return jsonify({
                'success': False,
                'error': 'Project not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': project
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@project_bp.route('/<int:project_id>', methods=['PUT'])
def update_project(project_id):
    """Update project"""
    try:
        data = request.get_json()
        project = project_service.update_project(project_id, data)
        return jsonify({
            'success': True,
            'data': project
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@project_bp.route('/<int:project_id>', methods=['DELETE'])
def delete_project(project_id):
    """Delete project"""
    try:
        project_service.delete_project(project_id)
        return jsonify({
            'success': True,
            'message': 'Project deleted successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@project_bp.route('/<int:project_id>/versions', methods=['GET'])
def get_project_versions(project_id):
    """Get project versions"""
    try:
        versions = project_service.get_project_versions(project_id)
        return jsonify({
            'success': True,
            'data': versions
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
@project_bp.route('/<int:project_id>/versions/<int:version_id>/compare')
def compare_versions(project_id, version_id):
    """Compare current version with previous version"""
    try:
        # Get previous version
        previous_version_id = db_manager.get_previous_version(project_id, version_id)
        
        if not previous_version_id:
            return jsonify({
                'success': False,
                'error': 'No previous version found for comparison',
                'data': {
                    'new': [],
                    'existing': [],
                    'resolved': [],
                    'summary': {
                        'new_count': 0,
                        'existing_count': 0,
                        'resolved_count': 0,
                        'total_current': 0,
                        'total_previous': 0
                    }
                }
            })
        
        # Check if comparison already exists
        existing_comparison = version_comparison_service.get_version_comparison(
            previous_version_id, version_id
        )
        
        if existing_comparison:
            return jsonify({
                'success': True,
                'data': existing_comparison,
                'cached': True
            })
        
        # Perform comparison
        comparison_result = version_comparison_service.compare_versions(
            project_id, previous_version_id, version_id
        )
        
        return jsonify({
            'success': True,
            'data': comparison_result,
            'cached': False
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'data': {
                'new': [],
                'existing': [],
                'resolved': [],
                'summary': {
                    'new_count': 0,
                    'existing_count': 0,
                    'resolved_count': 0,
                    'total_current': 0,
                    'total_previous': 0
                }
            }
        }), 500

@project_bp.route('/<int:project_id>/versions/<int:base_version_id>/compare/<int:compare_version_id>')
def compare_specific_versions(project_id, base_version_id, compare_version_id):
    """Compare two specific versions"""
    try:
        if base_version_id == compare_version_id:
            return jsonify({
                'success': False,
                'error': 'Cannot compare a version with itself'
            }), 400
        
        # Check if comparison already exists
        existing_comparison = version_comparison_service.get_version_comparison(
            base_version_id, compare_version_id
        )
        
        if existing_comparison:
            return jsonify({
                'success': True,
                'data': existing_comparison,
                'cached': True
            })
        
        # Perform comparison
        comparison_result = version_comparison_service.compare_versions(
            project_id, base_version_id, compare_version_id
        )
        
        return jsonify({
            'success': True,
            'data': comparison_result,
            'cached': False
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@project_bp.route('/<int:project_id>/issue-trends')
def get_issue_trends(project_id):
    """Get issue trends for dashboard charts"""
    try:
        print(f"Issue trends route hit for project {project_id}")
        limit = request.args.get('limit', 10, type=int)
        trends = version_comparison_service.get_issue_trends(project_id, limit)
        
        print(f"Issue trends response: {trends}")
        
        return jsonify({
            'success': True,
            'data': trends
        })
        
    except Exception as e:
        print(f"Issue trends error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@project_bp.route('/<int:project_id>/issue-summary')
def get_project_issue_summary(project_id):
    """Get comprehensive issue summary for a project"""
    try:
        summary = version_comparison_service.get_project_issue_summary(project_id)
        
        return jsonify({
            'success': True,
            'data': summary
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
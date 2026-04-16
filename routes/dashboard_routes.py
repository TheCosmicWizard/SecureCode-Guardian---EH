"""
Dashboard and main UI routes
"""
from flask import Blueprint, render_template, jsonify, request
from services.dashboard_service import DashboardService
from services.scan_service import ScanService

dashboard_bp = Blueprint('dashboard', __name__)
dashboard_service = DashboardService()
scan_service = ScanService()

@dashboard_bp.route('/')
def dashboard():
    """Main dashboard page"""
    return render_template('dashboard.html')

@dashboard_bp.route('/projects')
def projects_page():
    """Projects management page"""
    return render_template('projects.html')

@dashboard_bp.route('/project/<int:project_id>')
def project_detail(project_id):
    """Project detail page with versions and upload functionality"""
    try:
        from services.project_service import ProjectService
        from database.db_manager import DatabaseManager
        
        project_service = ProjectService()
        db_manager = DatabaseManager()
        
        # Get project details
        project = db_manager.get_project_by_id(project_id)
        if not project:
            return render_template('error.html', 
                                 error_message=f'Project with ID {project_id} not found'), 404
        
        # Get project versions
        versions = db_manager.get_project_versions(project_id)
        
        print(f"Project: {project}")
        print(f"Versions: {len(versions)} found")
        
        return render_template('project_detail.html', 
                             project=project, 
                             versions=versions)
    except Exception as e:
        print(f"Error loading project {project_id}: {str(e)}")
        return render_template('error.html', 
                             error_message=f'Error loading project: {str(e)}'), 500

@dashboard_bp.route('/upload-version', methods=['POST'])
def upload_version():
    """Upload new version for a project"""
    try:
        from services.scan_service import ScanService
        
        # Get form data
        project_id = request.form.get('project_id')
        version = request.form.get('version')
        file = request.files.get('file')
        parallel_scan = request.form.get('parallel_scan') == 'on'
        deep_scan = request.form.get('deep_scan') == 'on'
        
        print(f"Upload version route hit - Project: {project_id}, Version: {version}, File: {file.filename if file else 'None'}")
        
        # Validate required fields
        if not project_id or not version or not file:
            missing_fields = []
            if not project_id: missing_fields.append('project_id')
            if not version: missing_fields.append('version')
            if not file: missing_fields.append('file')
            
            return jsonify({
                'success': False,
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Validate file
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400
        
        # Initialize scan service
        scan_service = ScanService()
        
        # Start project scan
        scan_id = scan_service.start_project_scan(
            project_id=int(project_id),
            file=file,
            version=version,
            parallel_scan=parallel_scan,
            deep_scan=deep_scan
        )
        
        print(f"Scan started successfully with ID: {scan_id}")
        
        return jsonify({
            'success': True,
            'data': {
                'scan_id': scan_id,
                'message': 'Version uploaded and scan started successfully',
                'project_id': project_id,
                'version': version
            }
        })
        
    except ValueError as e:
        print(f"Upload version validation error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
        
    except Exception as e:
        print(f"Upload version unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@dashboard_bp.route('/results')
def results_page():
    """Scan results page"""
    version_id = request.args.get('version_id')
    return render_template('results.html', version_id=version_id)

@dashboard_bp.route('/reports')
def reports_page():
    """Reports management page"""
    return render_template('reports.html')

@dashboard_bp.route('/quick-scan')
def quick_scan_page():
    """Quick scan page"""
    return render_template('quick_scan.html')

@dashboard_bp.route('/document-scan')
def document_scan_page():
    """Document scan page"""
    return render_template('document_scan.html')

@dashboard_bp.route('/version-comparison')
def version_comparison_page():
    """Version comparison page"""
    return render_template('version_comparison.html')

@dashboard_bp.route('/documentation')
def documentation():
    """Documentation page"""
    return render_template('documentation.html')

@dashboard_bp.route('/api/dashboard/stats')
def get_dashboard_stats():
    """Get dashboard statistics"""
    try:
        print("Dashboard stats route hit")
        stats = dashboard_service.get_stats()
        print(f"Dashboard stats response: {stats}")
        
        return jsonify({
            'success': True,
            'data': stats
        })
    except Exception as e:
        print(f"Dashboard stats error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@dashboard_bp.route('/api/quick-scan', methods=['POST'])
def quick_scan_api():
    """Quick scan API endpoint for frontend compatibility"""
    try:
        print("Quick scan API route hit")
        data = request.get_json()
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
        
        # Support both 'content' and 'code' fields for compatibility
        content = data.get('content') or data.get('code')
        if not content:
            return jsonify({
                'success': False,
                'error': 'Content is required'
            }), 400
        
        # Validate content type
        if not isinstance(content, str):
            return jsonify({
                'success': False,
                'error': 'Content must be a string'
            }), 400
        
        print(f"Quick scan API route hit - content length: {len(content)}")
        
        result = scan_service.quick_scan(
            content=content,
            filename=data.get('filename', 'temp_file.txt'),
            filters=data.get('filters', {})
        )
        
        print("Quick scan API completed successfully")
        
        return jsonify({
            'success': True,
            'data': result
        })
    except ValueError as e:
        print(f"Quick scan API validation error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
    except Exception as e:
        print(f"Quick scan API unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': 'Internal server error during scan'
        }), 500
from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import sys
import uuid
import threading
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import DatabaseManager
from scanner.scanner_engine import ScannerEngine
from backend.services.report_service import ReportService
from backend.services.version_comparison_service import VersionComparisonService
from backend.services.document_scan_service import DocumentScanService
from backend.utils.security import SecurityUtils

app = Flask(__name__, 
           template_folder=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'frontend', 'templates'),
           static_folder=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'frontend', 'static'))
CORS(app)

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'

# Initialize services
db_manager = DatabaseManager()
scanner_engine = ScannerEngine()
report_service = ReportService()
version_comparison_service = VersionComparisonService(db_manager)
document_scan_service = DocumentScanService()
security_utils = SecurityUtils()

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('reports', exist_ok=True)

# Template context processor to add CPU count
@app.context_processor
def inject_system_info():
    return {
        'cpu_count': os.cpu_count() or 1
    }

@app.route('/')
def dashboard():
    """Main dashboard"""
    return render_template('dashboard.html')

@app.route('/projects')
def projects_page():
    """Projects page"""
    try:
        return render_template('projects.html')
    except Exception as e:
        print(f"Error rendering projects template: {e}")
        return jsonify({'error': str(e), 'success': False}), 500

@app.route('/results')
def results_page():
    """Results page"""
    try:
        return render_template('results.html')
    except Exception as e:
        print(f"Error rendering results template: {e}")
        return jsonify({'error': str(e), 'success': False}), 500

@app.route('/quick-scan')
def quick_scan_page():
    """Quick scan page"""
    try:
        return render_template('quick_scan.html')
    except Exception as e:
        print(f"Error rendering quick_scan template: {e}")
        return jsonify({'error': str(e), 'success': False}), 500

@app.route('/document-scan')
def document_scan_page():
    """Document scan page"""
    try:
        return render_template('document_scan.html')
    except Exception as e:
        print(f"Error rendering document_scan template: {e}")
        return jsonify({'error': str(e), 'success': False}), 500

@app.route('/version-comparison')
def version_comparison_page():
    """Version comparison page"""
    try:
        return render_template('version_comparison.html')
    except Exception as e:
        print(f"Error rendering version_comparison template: {e}")
        return jsonify({'error': str(e), 'success': False}), 500

@app.route('/api/dashboard/stats')
def get_dashboard_stats():
    """Get dashboard statistics with comprehensive error handling"""
    try:
        stats = db_manager.get_dashboard_stats()
        
        # Ensure all required fields are present
        if not isinstance(stats, dict):
            raise ValueError("Invalid stats data format")
        
        # Validate required fields
        required_fields = ['total_projects', 'total_issues', 'severity_stats', 'recent_scans']
        for field in required_fields:
            if field not in stats:
                stats[field] = {} if field == 'severity_stats' else ([] if field == 'recent_scans' else 0)
        
        return jsonify({
            'success': True,
            'data': stats
        })
    except Exception as e:
        print(f"Dashboard stats error: {e}")
        # Return fallback data on error
        fallback_stats = {
            'total_projects': 0,
            'total_issues': 0,
            'severity_stats': {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0},
            'recent_scans': [],
            'severity_chart_data': {'labels': ['No Data'], 'values': [1]},
            'version_chart_data': {'labels': ['No Data'], 'values': [0]}
        }
        return jsonify({
            'success': True,
            'data': fallback_stats
        })

@app.route('/api/projects', methods=['GET'])
def get_projects():
    """Get all projects"""
    try:
        projects = db_manager.get_projects()
        return jsonify({
            'success': True,
            'data': projects
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/projects', methods=['POST'])
def create_project():
    """Create new project"""
    try:
        data = request.get_json()
        
        if not data or 'name' not in data:
            return jsonify({
                'success': False,
                'error': 'Project name is required'
            }), 400
        
        # Validate project name
        if not security_utils.validate_project_name(data['name']):
            return jsonify({
                'success': False,
                'error': 'Invalid project name. Use only letters, numbers, spaces, hyphens, and underscores.'
            }), 400
        
        project_id = db_manager.create_project(
            data['name'], 
            data.get('description', '')
        )
        
        return jsonify({
            'success': True,
            'data': {'project_id': project_id}
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/projects/<int:project_id>', methods=['GET'])
def get_project(project_id):
    """Get project by ID"""
    try:
        project = db_manager.get_project_by_id(project_id)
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

@app.route('/api/projects/<int:project_id>', methods=['PUT'])
def update_project(project_id):
    """Update project"""
    try:
        data = request.get_json()
        
        if not data or 'name' not in data:
            return jsonify({
                'success': False,
                'error': 'Project name is required'
            }), 400
        
        # Validate project name
        if not security_utils.validate_project_name(data['name']):
            return jsonify({
                'success': False,
                'error': 'Invalid project name. Use only letters, numbers, spaces, hyphens, and underscores.'
            }), 400
        
        success = db_manager.update_project(
            project_id,
            data['name'], 
            data.get('description', '')
        )
        
        if not success:
            return jsonify({
                'success': False,
                'error': 'Project not found or update failed'
            }), 404
        
        return jsonify({
            'success': True,
            'message': 'Project updated successfully'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/projects/<int:project_id>', methods=['DELETE'])
def delete_project(project_id):
    """Delete project"""
    try:
        success = db_manager.delete_project(project_id)
        
        if not success:
            return jsonify({
                'success': False,
                'error': 'Project not found'
            }), 404
        
        return jsonify({
            'success': True,
            'message': 'Project deleted successfully'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/projects/<int:project_id>/versions')
def get_project_versions(project_id):
    """Get versions for a project"""
    try:
        versions = db_manager.get_project_versions(project_id)
        return jsonify({
            'success': True,
            'data': versions
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/projects/<int:project_id>/scan', methods=['POST'])
def scan_project(project_id):
    """Upload and scan project"""
    try:
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No file uploaded'
            }), 400
        
        file = request.files['file']
        version = request.form.get('version', '1.0.0')
        parallel_scan = request.form.get('parallel_scan', 'true').lower() == 'true'
        deep_scan = request.form.get('deep_scan', 'false').lower() == 'true'
        
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400
        
        # Validate file
        if not security_utils.is_allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': 'File type not allowed'
            }), 400
        
        # Generate scan ID
        scan_id = str(uuid.uuid4())
        
        # Read file content into memory to avoid I/O issues in background thread
        filename = secure_filename(file.filename)
        file_content = file.read()
        
        # Start scan in background thread with file content
        thread = threading.Thread(
            target=process_scan_async,
            args=(project_id, file_content, filename, version, scan_id, parallel_scan, deep_scan)
        )
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'success': True,
            'data': {
                'scan_id': scan_id,
                'message': 'Scan started',
                'parallel_enabled': parallel_scan,
                'deep_scan_enabled': deep_scan
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/scan/<scan_id>/progress')
def get_scan_progress(scan_id):
    """Get scan progress"""
    try:
        progress = scanner_engine.get_progress(scan_id)
        return jsonify({
            'success': True,
            'data': progress
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/versions/<int:version_id>/results')
def get_scan_results(version_id):
    """Get scan results for version with detailed statistics"""
    try:
        # Get filters from query parameters
        filters = {}
        if request.args.get('severity'):
            filters['severity'] = request.args.getlist('severity')
        if request.args.get('type'):
            filters['type'] = request.args.getlist('type')
        if request.args.get('file'):
            filters['file'] = request.args.get('file')
        if request.args.get('description'):
            filters['description'] = request.args.get('description')
        
        # Get version info
        version_info = db_manager.get_version_by_id(version_id)
        if not version_info:
            return jsonify({
                'success': False,
                'error': 'Version not found'
            }), 404
        
        # Get results with statistics
        results_data = db_manager.get_scan_results_with_stats(version_id)
        
        # Apply filters if provided
        if filters:
            results_data['results'] = scanner_engine.filter_findings(results_data['results'], filters)
        
        return jsonify({
            'success': True,
            'data': {
                'version_info': version_info,
                'results': results_data['results'],
                'statistics': {
                    'severity_stats': results_data['severity_stats'],
                    'file_stats': results_data['file_stats'],
                    'total_issues': results_data['total_issues']
                },
                'filters_applied': filters
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/versions/<int:version_id>/report')
def generate_report(version_id):
    """Generate PDF report"""
    try:
        results = db_manager.get_scan_results(version_id)
        
        # Get version info
        versions = db_manager.get_project_versions_by_version_id(version_id)
        if not versions:
            return jsonify({
                'success': False,
                'error': 'Version not found'
            }), 404
        
        version_info = versions[0]
        
        # Generate report
        report_path = report_service.generate_pdf_report(results, version_info)
        
        return send_file(
            report_path,
            as_attachment=True,
            download_name=f'security_report_{version_info["version"]}.pdf'
        )
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/quick-scan', methods=['POST'])
def quick_scan():
    """Quick scan for pasted content with filtering"""
    try:
        data = request.get_json()
        
        if not data or 'content' not in data:
            return jsonify({
                'success': False,
                'error': 'Content is required'
            }), 400
        
        content = data['content']
        filename = data.get('filename', 'temp_file.txt')
        
        # Get filters
        filters = data.get('filters', {})
        
        # Validate content length
        if len(content) > 1024 * 1024:  # 1MB limit
            return jsonify({
                'success': False,
                'error': 'Content too large'
            }), 400
        
        # Perform quick scan with filters
        results = scanner_engine.quick_scan(content, filename, filters)
        
        return jsonify({
            'success': True,
            'data': results
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/document-scan', methods=['POST'])
def document_scan():
    """Document file upload and scan"""
    try:
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No file uploaded'
            }), 400
        
        file = request.files['file']
        filename = request.form.get('filename')
        
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400
        
        # Scan the document
        result = document_scan_service.scan_file(file, filename)
        
        if result['status'] == 'error':
            return jsonify({
                'success': False,
                'error': result['message']
            }), 400
        
        return jsonify({
            'success': True,
            'data': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/projects/<int:project_id>/versions/<int:version_id>/compare')
def compare_versions(project_id, version_id):
    """Compare current version with previous version with enhanced error handling"""
    try:
        # Validate inputs
        if not project_id or not version_id:
            return jsonify({
                'success': False,
                'error': 'Invalid project or version ID'
            }), 400
        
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
        
        # Ensure result has proper structure
        if 'error' in comparison_result:
            return jsonify({
                'success': False,
                'error': comparison_result['error'],
                'data': comparison_result
            }), 500
        
        return jsonify({
            'success': True,
            'data': comparison_result,
            'cached': False
        })
        
    except Exception as e:
        print(f"Version comparison error: {e}")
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

@app.route('/api/projects/<int:project_id>/versions/<int:base_version_id>/compare/<int:compare_version_id>')
def compare_specific_versions(project_id, base_version_id, compare_version_id):
    """Compare two specific versions with enhanced error handling"""
    try:
        # Validate inputs
        if not all([project_id, base_version_id, compare_version_id]):
            return jsonify({
                'success': False,
                'error': 'Invalid project or version IDs'
            }), 400
        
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
        
        # Ensure result has proper structure
        if 'error' in comparison_result:
            return jsonify({
                'success': False,
                'error': comparison_result['error'],
                'data': comparison_result
            }), 500
        
        return jsonify({
            'success': True,
            'data': comparison_result,
            'cached': False
        })
        
    except Exception as e:
        print(f"Specific version comparison error: {e}")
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

@app.route('/api/projects/<int:project_id>/issue-trends')
def get_issue_trends(project_id):
    """Get issue trends for dashboard charts"""
    try:
        limit = request.args.get('limit', 10, type=int)
        trends = version_comparison_service.get_issue_trends(project_id, limit)
        
        return jsonify({
            'success': True,
            'data': trends
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/projects/<int:project_id>/issue-summary')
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

@app.route('/api/document-scan/patterns')
def get_scan_patterns():
    """Get information about security patterns used in document scanning"""
    try:
        patterns = document_scan_service.get_pattern_info()
        extensions = document_scan_service.get_supported_extensions()
        
        return jsonify({
            'success': True,
            'data': {
                'patterns': patterns,
                'supported_extensions': extensions,
                'max_file_size_mb': document_scan_service.MAX_FILE_SIZE // (1024 * 1024)
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/system/info')
def get_system_info():
    """Get system information and performance metrics"""
    try:
        import psutil
        
        # Get CPU information
        cpu_count = os.cpu_count() or 1
        cpu_percent = psutil.cpu_percent(interval=1)
        
        # Get memory information
        memory = psutil.virtual_memory()
        
        # Get scanner engine info
        scanner_info = {
            'max_workers': scanner_engine.max_workers,
            'active_scans': len(scanner_engine.scan_progress),
            'cpu_cores_used': min(16, (os.cpu_count() or 1) * 4)
        }
        
        return jsonify({
            'success': True,
            'data': {
                'cpu_cores': cpu_count,
                'cpu_usage': cpu_percent,
                'memory_total': memory.total,
                'memory_available': memory.available,
                'memory_percent': memory.percent,
                'scanner': scanner_info,
                'platform': os.name,
                'python_version': sys.version.split()[0]
            }
        })
    except ImportError:
        # Fallback if psutil is not available
        return jsonify({
            'success': True,
            'data': {
                'cpu_cores': os.cpu_count() or 1,
                'max_workers': scanner_engine.max_workers,
                'active_scans': len(scanner_engine.scan_progress),
                'platform': os.name,
                'python_version': sys.version.split()[0]
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def process_scan_async(project_id, file_content, filename, version, scan_id, parallel_scan=True, deep_scan=False):
    """Process scan asynchronously with optimization options"""
    version_id = None
    temp_dir = None
    
    try:
        # Initialize progress tracking FIRST
        scanner_engine.update_progress(scan_id, 0, 'initializing', {'message': 'Initializing scan...'})
        print(f"🚀 Starting scan {scan_id} for project {project_id}")
        
        # Create file path and save content
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{scan_id}_{filename}")
        
        # Save the file content to disk
        scanner_engine.update_progress(scan_id, 5, 'uploading', {'message': 'Saving uploaded file...'})
        
        with open(file_path, 'wb') as f:
            f.write(file_content)
        print(f"📁 Saved file to {file_path}")
        
        version_id, final_version = db_manager.create_version(project_id, version, file_path)
        scanner_engine.update_progress(scan_id, 10, 'processing', {'message': f'Created version {final_version}...'})
        print(f"📊 Created version {version_id} with version {final_version}")
        
        # Process upload with progress updates
        scanner_engine.update_progress(scan_id, 15, 'extracting', {'message': 'Extracting project files...'})
        
        # Process the saved file directly
        scan_info = scanner_engine.file_scanner.process_upload(file_path, f"project_{project_id}")
        
        temp_dir = scan_info['temp_dir']
        scanner_engine.update_progress(scan_id, 20, 'scanning', {'message': f'Found {len(scan_info["files"])} files to scan...'})
        print(f"📁 Extracted to {temp_dir}, found {len(scan_info['files'])} files")
        
        # Adjust scanner settings based on options
        original_workers = scanner_engine.max_workers
        if parallel_scan:
            # Use maximum cores for parallel scanning
            scanner_engine.max_workers = min(16, (os.cpu_count() or 1) * 4)
        else:
            scanner_engine.max_workers = 2
        
        scanner_engine.update_progress(scan_id, 25, 'scanning', {'message': f'Using {scanner_engine.max_workers} workers for scanning...'})
        print(f"⚡ Using {scanner_engine.max_workers} workers for scanning")
        
        # Run scan with progress tracking
        scan_results = scanner_engine.scan_project(scan_info, scan_id)
        print(f"🔍 Scan completed, found {len(scan_results['findings'])} issues")
        
        # Restore original settings
        scanner_engine.max_workers = original_workers
        
        # Save results to database
        scanner_engine.update_progress(scan_id, 90, 'saving', {'message': 'Saving scan results...'})
        db_manager.save_scan_results(version_id, scan_results['findings'])
        
        # Perform version comparison if previous version exists
        scanner_engine.update_progress(scan_id, 95, 'comparing', {'message': 'Comparing with previous version...'})
        
        previous_version_id = db_manager.get_previous_version(project_id, version_id)
        comparison_result = None
        
        if previous_version_id:
            try:
                comparison_result = version_comparison_service.compare_versions(
                    project_id, previous_version_id, version_id
                )
                print(f"🔄 Version comparison completed: {comparison_result['summary']}")
            except Exception as comp_error:
                print(f"⚠️  Version comparison failed: {comp_error}")
        
        # Update version status
        risk_score = scan_results['summary']['risk_score']['score']
        db_manager.update_version_status(version_id, 'completed', int(risk_score))
        
        scanner_engine.update_progress(scan_id, 100, 'completed', {
            'message': f'Scan completed! Found {len(scan_results["findings"])} issues.',
            'findings_count': len(scan_results['findings']),
            'risk_score': risk_score,
            'comparison_available': comparison_result is not None,
            'comparison_summary': comparison_result['summary'] if comparison_result else None
        })
        
        print(f"✅ Scan {scan_id} completed successfully!")
        
    except Exception as e:
        error_msg = f"Scan failed: {str(e)}"
        print(f"❌ Scan error for {scan_id}: {e}")
        import traceback
        traceback.print_exc()
        
        if version_id:
            try:
                db_manager.update_version_status(version_id, 'failed', 0)
            except Exception as db_error:
                print(f"❌ Failed to update version status: {db_error}")
        
        scanner_engine.update_progress(scan_id, 100, 'failed', {
            'message': error_msg,
            'error': str(e)
        })
    
    finally:
        # Cleanup
        if temp_dir:
            try:
                scanner_engine.file_scanner.cleanup_temp_dir(temp_dir)
                print(f"🧹 Cleaned up temp directory: {temp_dir}")
            except Exception as cleanup_error:
                print(f"⚠️  Cleanup error: {cleanup_error}")
        
        # Clean up uploaded file after processing
        try:
            if 'file_path' in locals() and os.path.exists(file_path):
                os.remove(file_path)
                print(f"🧹 Cleaned up uploaded file: {file_path}")
        except Exception as cleanup_error:
            print(f"⚠️  File cleanup error: {cleanup_error}")
        
        print(f"📊 Scan {scan_id} processing completed")

@app.errorhandler(413)
def too_large(e):
    return jsonify({
        'success': False,
        'error': 'File too large'
    }), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({
        'success': False,
        'error': 'Resource not found'
    }), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500

if __name__ == '__main__':
    print("🛡️  SecureCode Guardian starting...")
    print(f"🖥️  CPU Cores: {os.cpu_count() or 1}")
    print(f"⚡ Max Workers: {scanner_engine.max_workers}")
    print("📊 Dashboard: http://localhost:5000")
    print("🔍 Ready to scan your projects!")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=os.environ.get('FLASK_ENV') == 'development'
    )
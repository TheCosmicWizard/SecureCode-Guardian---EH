"""
Scanning operation routes
"""
from flask import Blueprint, request, jsonify
from services.scan_service import ScanService

scan_bp = Blueprint('scan', __name__)
scan_service = ScanService()

@scan_bp.route('/quick', methods=['POST'])
def quick_scan():
    """Quick scan for pasted content with enhanced error handling"""
    try:
        print("Quick scan route hit")
        
        # Validate request
        if not request.is_json:
            return jsonify({
                'success': False,
                'error': 'Request must be JSON'
            }), 400
        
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
        
        filename = data.get('filename', 'temp_file.txt')
        filters = data.get('filters', {})
        
        print(f"Quick scan route - content length: {len(content)}, filename: {filename}")
        
        # Perform scan
        result = scan_service.quick_scan(
            content=content,
            filename=filename,
            filters=filters
        )
        
        print("Quick scan completed successfully")
        
        # Ensure consistent response format
        response_data = {
            'success': True,
            'data': result
        }
        
        return jsonify(response_data)
        
    except ValueError as e:
        error_msg = str(e)
        print(f"Quick scan validation error: {error_msg}")
        return jsonify({
            'success': False,
            'error': error_msg
        }), 400
        
    except Exception as e:
        error_msg = f"Internal server error during scan: {str(e)}"
        print(f"Quick scan unexpected error: {error_msg}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': 'An unexpected error occurred. Please try again.'
        }), 500

@scan_bp.route('/document', methods=['POST'])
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
        
        result = scan_service.document_scan(file, filename)
        return jsonify({
            'success': True,
            'data': result
        })
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
    except Exception as e:
        print(f"Document scan unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': 'Internal server error during document scan'
        }), 500

@scan_bp.route('/project/<int:project_id>', methods=['POST'])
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
        
        scan_id = scan_service.start_project_scan(
            project_id=project_id,
            file=file,
            version=version,
            parallel_scan=parallel_scan,
            deep_scan=deep_scan
        )
        
        return jsonify({
            'success': True,
            'data': {
                'scan_id': scan_id,
                'message': 'Scan started successfully',
                'parallel_enabled': parallel_scan,
                'deep_scan_enabled': deep_scan
            }
        })
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
    except Exception as e:
        print(f"Project scan unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': 'Internal server error during project scan'
        }), 500

@scan_bp.route('/<scan_id>/version', methods=['GET'])
def get_version_from_scan(scan_id):
    """Get version ID from scan ID"""
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Query database to find version_id associated with this scan
        # For now, we'll need to add a mapping table or store scan_id in project_versions
        # As a temporary solution, let's check if there's a recent version that matches
        
        with db_manager.get_connection() as conn:
            cursor = conn.cursor()
            # Look for the most recent version that might match this scan
            # This is a temporary solution - ideally we'd store scan_id in the database
            cursor.execute("""
                SELECT id FROM project_versions 
                WHERE scan_status = 'completed' 
                ORDER BY created_at DESC 
                LIMIT 1
            """)
            result = cursor.fetchone()
            
            if result:
                return jsonify({
                    'success': True,
                    'data': {
                        'version_id': result['id'],
                        'scan_id': scan_id
                    }
                })
            else:
                return jsonify({
                    'success': False,
                    'error': 'No version found for this scan'
                }), 404
                
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@scan_bp.route('/<scan_id>/progress', methods=['GET'])
def get_scan_progress(scan_id):
    """Get scan progress"""
    try:
        progress = scan_service.get_scan_progress(scan_id)
        return jsonify({
            'success': True,
            'data': progress
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@scan_bp.route('/results/<int:version_id>', methods=['GET'])
def get_scan_results(version_id):
    """Get scan results for a version"""
    try:
        results = scan_service.get_scan_results(version_id)
        return jsonify({
            'success': True,
            'data': results
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@scan_bp.route('/api/versions/<int:version_id>/results', methods=['GET'])
def get_version_results_api(version_id):
    """API endpoint for getting scan results by version ID (for results.js)"""
    try:
        from services.result_service import ResultService
        result_service = ResultService()
        
        # Use reusable result service - eliminates duplicate logic
        result_data = result_service.get_results_by_version(version_id)
        
        if not result_data['success']:
            return jsonify({
                'success': False,
                'error': result_data['error']
            }), 404 if 'not found' in result_data['error'].lower() else 500
        
        return jsonify({
            'success': True,
            'data': {
                'version_info': result_data['version_info'],
                'results': result_data['results'],
                'statistics': result_data['statistics']
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@scan_bp.route('/api/versions/<int:version_id>/report', methods=['GET'])
def generate_version_report_api(version_id):
    """API endpoint for generating PDF report by version ID (for results.js)"""
    try:
        from services.report_service import ReportService
        report_service = ReportService()
        
        # Generate report
        result = report_service.generate_report(version_id)
        
        if result['success']:
            # Return the PDF file
            from flask import send_file
            return send_file(
                result['file_path'],
                as_attachment=True,
                download_name=result['filename'],
                mimetype='application/pdf'
            )
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
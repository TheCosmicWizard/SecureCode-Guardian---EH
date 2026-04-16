"""
Report generation routes
"""
from flask import Blueprint, send_file, jsonify
from services.report_service import ReportService

report_bp = Blueprint('reports', __name__)
report_service = ReportService()

@report_bp.route('/version/<int:version_id>', methods=['GET'])
def generate_report(version_id):
    """Generate PDF report for a version"""
    try:
        report_path = report_service.generate_pdf_report(version_id)
        
        # Get version info for filename
        version_info = report_service.get_version_info(version_id)
        filename = f'security_report_{version_info.get("version", "unknown")}.pdf'
        
        return send_file(
            report_path,
            as_attachment=True,
            download_name=filename
        )
    except FileNotFoundError:
        return jsonify({
            'success': False,
            'error': 'Version not found'
        }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
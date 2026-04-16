"""
Result service - Reusable service for fetching and formatting scan results
Eliminates duplicate logic between Results page and Report generation
"""
from database.db_manager import DatabaseManager

class ResultService:
    """Reusable service for scan result operations"""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
    
    def get_results_by_version(self, version_id):
        """
        Get formatted scan results by version ID
        Single source of truth for both Results page and Report generation
        
        Returns:
            dict: {
                'version_info': dict,
                'results': list,
                'statistics': dict,
                'success': bool,
                'error': str (if error)
            }
        """
        try:
            # Validate version_id
            if not version_id:
                return {
                    'success': False,
                    'error': 'Version ID is required',
                    'results': [],
                    'statistics': {},
                    'version_info': None
                }
            
            # Get version info
            version_info = self.db_manager.get_version_by_id(version_id)
            if not version_info:
                return {
                    'success': False,
                    'error': 'Version not found',
                    'results': [],
                    'statistics': {},
                    'version_info': None
                }
            
            # Get scan results with statistics
            results_data = self.db_manager.get_scan_results_with_stats(version_id)
            
            # Format results consistently for both Results page and Reports
            formatted_results = []
            for result in results_data['results']:
                formatted_result = {
                    'id': result['id'],
                    'type': result['issue_type'],
                    'severity': result['severity'],
                    'file': result['file_path'],  # Ensure file path is included
                    'line': result['line_number'] if result['line_number'] and result['line_number'] > 0 else None,
                    'description': result['description'],
                    'details': result.get('details', ''),
                    'status': result.get('status', 'open')
                }
                formatted_results.append(formatted_result)
            
            # Calculate comprehensive statistics
            statistics = {
                'total_issues': results_data['total_issues'],
                'severity_stats': results_data['severity_stats'],
                'file_stats': results_data['file_stats']
            }
            
            return {
                'success': True,
                'version_info': version_info,
                'results': formatted_results,
                'statistics': statistics,
                'error': None
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'results': [],
                'statistics': {},
                'version_info': None
            }
    
    def get_results_for_report(self, version_id):
        """
        Get results specifically formatted for PDF report generation
        Includes file names and line numbers with proper formatting
        
        Returns:
            dict: Same as get_results_by_version but optimized for reports
        """
        result = self.get_results_by_version(version_id)
        
        if not result['success']:
            return result
        
        # Additional formatting for reports
        for finding in result['results']:
            # Ensure file name is clean for report display
            if finding['file']:
                # Extract just the filename for cleaner report display
                import os
                finding['file_name'] = os.path.basename(finding['file'])
                finding['file_path'] = finding['file']  # Keep full path too
            else:
                finding['file_name'] = 'Unknown'
                finding['file_path'] = 'Unknown'
            
            # Format line number for report display
            if finding['line'] and finding['line'] > 0:
                finding['line_display'] = str(finding['line'])
            else:
                finding['line_display'] = 'N/A'
        
        return result
    
    def validate_version_exists(self, version_id):
        """
        Validate that a version exists
        
        Returns:
            tuple: (bool, str) - (exists, error_message)
        """
        try:
            if not version_id:
                return False, "Version ID is required"
            
            version_info = self.db_manager.get_version_by_id(version_id)
            if not version_info:
                return False, "Version not found"
            
            return True, None
            
        except Exception as e:
            return False, f"Database error: {str(e)}"
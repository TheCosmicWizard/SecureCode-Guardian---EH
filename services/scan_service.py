"""
Scanning service - unified scanning operations
"""
import os
import uuid
import threading
from werkzeug.utils import secure_filename
from scanner.scanner_engine import ScannerEngine
from database.db_manager import DatabaseManager
from utils.security import SecurityUtils
from services.document_scan_service import DocumentScanService

class ScanService:
    """Unified service for all scanning operations"""
    
    def __init__(self):
        self.scanner_engine = ScannerEngine()
        self.db_manager = DatabaseManager()
        self.security_utils = SecurityUtils()
        self.document_scan_service = DocumentScanService()
    
    def quick_scan(self, content, filename='temp_file.txt', filters=None):
        """Quick scan for pasted content with enhanced error handling and validation"""
        try:
            # Input validation
            if not content or not isinstance(content, str):
                raise ValueError('Content is required and must be a string')
            
            content = content.strip()
            if not content:
                raise ValueError('Content cannot be empty')
            
            # Use configuration for max size
            from flask import current_app
            max_size = current_app.config.get('QUICK_SCAN_MAX_SIZE', 1024 * 1024)
            if len(content) > max_size:
                raise ValueError(f'Content too large (max {max_size // (1024*1024)}MB)')
            
            # Validate filename
            if not filename or not isinstance(filename, str):
                filename = 'temp_file.txt'
            
            print(f"Starting quick scan for {filename}, content length: {len(content)}")
            
            # Use threading timeout instead of signal (Windows compatible)
            import time
            import threading
            
            start_time = time.time()
            timeout = current_app.config.get('SCAN_TIMEOUT', 30)
            
            # Create a result container for the thread
            result_container = {'result': None, 'error': None, 'completed': False}
            
            def scan_worker():
                try:
                    # Use unified scanning method for consistency
                    result = self.scanner_engine.unified_content_scan(content, filename)
                    result_container['result'] = result
                    result_container['completed'] = True
                except Exception as e:
                    result_container['error'] = e
                    result_container['completed'] = True
            
            # Start scan in a separate thread
            scan_thread = threading.Thread(target=scan_worker)
            scan_thread.daemon = True
            scan_thread.start()
            
            # Wait for completion with timeout
            scan_thread.join(timeout)
            
            if scan_thread.is_alive():
                # Timeout occurred
                raise ValueError("Scan took too long to complete. Please try with smaller content.")
            
            if result_container['error']:
                raise result_container['error']
            
            if not result_container['completed'] or not result_container['result']:
                raise ValueError("Scan failed to complete properly")
            
            result = result_container['result']
            
            # Ensure result has required structure
            if not isinstance(result, dict):
                raise ValueError("Scanner returned invalid result format")
            
            # Validate and normalize result structure
            findings = result.get('findings', [])
            if not isinstance(findings, list):
                findings = []
            
            # Ensure each finding has required fields
            normalized_findings = []
            for finding in findings:
                if isinstance(finding, dict):
                    normalized_finding = {
                        'type': finding.get('type', 'unknown'),
                        'severity': finding.get('severity', 'Low'),
                        'description': finding.get('description', 'Security issue detected'),
                        'file': finding.get('file', filename),
                        'line': finding.get('line', 0),
                        'line_content': finding.get('line_content', ''),
                        'details': finding.get('details', '')
                    }
                    normalized_findings.append(normalized_finding)
            
            scan_time = time.time() - start_time
            
            final_result = {
                'findings': normalized_findings,
                'total_findings': len(normalized_findings),
                'risk_score': result.get('risk_score', {'score': 0, 'level': 'Low'}),
                'scan_time': f'{scan_time:.2f} seconds',
                'duplicates_removed': result.get('duplicates_removed', 0),
                'metadata': {
                    'filename': filename,
                    'content_size': len(content),
                    'scan_timestamp': time.time()
                }
            }
            
            print(f"Quick scan completed successfully in {scan_time:.2f}s, found {len(normalized_findings)} issues")
            return final_result
                
        except ValueError as e:
            print(f"Quick scan validation error: {str(e)}")
            raise
        except Exception as e:
            print(f"Quick scan unexpected error: {str(e)}")
            import traceback
            traceback.print_exc()
            raise ValueError(f"Scan failed: {str(e)}")
    
    def document_scan(self, file, filename=None):
        """Document file upload and scan"""
        try:
            if not file:
                raise ValueError('No file provided')
            
            result = self.document_scan_service.scan_file(file, filename)
            
            if result['status'] == 'error':
                raise ValueError(result['message'])
            
            return result['data']
        except ValueError as e:
            print(f"Document scan validation error: {str(e)}")
            raise
        except Exception as e:
            print(f"Document scan unexpected error: {str(e)}")
            import traceback
            traceback.print_exc()
            raise ValueError(f"Document scan failed: {str(e)}")
    
    def start_project_scan(self, project_id, file, version, parallel_scan=True, deep_scan=False):
        """Start project scan in background"""
        try:
            # Validate inputs
            if not project_id or project_id <= 0:
                raise ValueError('Invalid project ID')
            
            if not file:
                raise ValueError('No file provided')
            
            if not version or not version.strip():
                raise ValueError('Version is required')
            
            # Generate scan ID
            scan_id = str(uuid.uuid4())
            
            # Validate file
            if not self.security_utils.is_allowed_file(file.filename):
                raise ValueError('File type not allowed')
            
            # Read file content into memory
            filename = secure_filename(file.filename)
            file_content = file.read()
            
            if len(file_content) == 0:
                raise ValueError('File is empty')
            
            # Use configuration for max size
            from flask import current_app
            max_size = current_app.config.get('PROJECT_SCAN_MAX_SIZE', 100 * 1024 * 1024)
            if len(file_content) > max_size:
                raise ValueError(f'File too large (max {max_size // (1024*1024)}MB)')
            
            # Start scan in background thread
            thread = threading.Thread(
                target=self._process_scan_async,
                args=(project_id, file_content, filename, version, scan_id, parallel_scan, deep_scan)
            )
            thread.daemon = True
            thread.start()
            
            return scan_id
        except ValueError as e:
            print(f"Project scan validation error: {str(e)}")
            raise
        except Exception as e:
            print(f"Project scan unexpected error: {str(e)}")
            import traceback
            traceback.print_exc()
            raise ValueError(f"Failed to start project scan: {str(e)}")
    
    def get_scan_progress(self, scan_id):
        """Get scan progress"""
        try:
            if not scan_id or not scan_id.strip():
                raise ValueError('Scan ID is required')
            
            return self.scanner_engine.get_progress(scan_id)
        except ValueError as e:
            print(f"Get scan progress validation error: {str(e)}")
            raise
        except Exception as e:
            print(f"Get scan progress unexpected error: {str(e)}")
            raise ValueError(f"Failed to get scan progress: {str(e)}")
    
    def get_scan_results(self, version_id):
        """Get scan results for a version"""
        try:
            if not version_id or version_id <= 0:
                raise ValueError('Invalid version ID')
            
            return self.db_manager.get_scan_results(version_id)
        except ValueError as e:
            print(f"Get scan results validation error: {str(e)}")
            raise
        except Exception as e:
            print(f"Get scan results unexpected error: {str(e)}")
            raise ValueError(f"Failed to get scan results: {str(e)}")
    
    def _process_scan_async(self, project_id, file_content, filename, version, scan_id, parallel_scan=True, deep_scan=False):
        """Process scan asynchronously"""
        version_id = None
        temp_dir = None
        
        try:
            print(f"Starting async scan for project {project_id}, scan_id: {scan_id}")
            
            # Initialize progress tracking
            self.scanner_engine.update_progress(scan_id, 0, 'initializing', {'message': 'Starting scan...'})
            
            # Create file path and save content
            file_path = os.path.join('uploads', f"{scan_id}_{filename}")
            
            self.scanner_engine.update_progress(scan_id, 5, 'uploading', {'message': 'Saving uploaded file...'})
            
            with open(file_path, 'wb') as f:
                f.write(file_content)
            
            print(f"File saved to: {file_path}")
            
            # Create version
            version_id, final_version = self.db_manager.create_version(project_id, version, file_path)
            self.scanner_engine.update_progress(scan_id, 10, 'processing', {'message': f'Created version {final_version}...'})
            
            print(f"Version created: {version_id} - {final_version}")
            
            # Process upload
            self.scanner_engine.update_progress(scan_id, 15, 'extracting', {'message': 'Extracting project files...'})
            
            print(f"Processing upload for file: {file_path}")
            scan_info = self.scanner_engine.file_scanner.process_upload(file_path, f"project_{project_id}")
            temp_dir = scan_info['temp_dir']
            
            print(f"Upload processed, temp_dir: {temp_dir}, files found: {len(scan_info['files'])}")
            
            self.scanner_engine.update_progress(scan_id, 20, 'scanning', {'message': f'Found {len(scan_info["files"])} files to scan...'})
            
            # Adjust scanner settings
            original_workers = self.scanner_engine.max_workers
            if parallel_scan:
                self.scanner_engine.max_workers = min(16, (os.cpu_count() or 1) * 4)
            else:
                self.scanner_engine.max_workers = 2
            
            print(f"Starting scan with {self.scanner_engine.max_workers} workers")
            
            # Run scan
            scan_results = self.scanner_engine.scan_project(scan_info, scan_id)
            
            print(f"Scan completed, found {len(scan_results['findings'])} findings")
            
            # Restore original settings
            self.scanner_engine.max_workers = original_workers
            
            # Save results to database
            self.scanner_engine.update_progress(scan_id, 90, 'saving', {'message': 'Saving scan results...'})
            self.db_manager.save_scan_results(version_id, scan_results['findings'])
            
            # Update version status
            risk_score = scan_results['summary']['risk_score']['score']
            self.db_manager.update_version_status(version_id, 'completed', int(risk_score))
            
            self.scanner_engine.update_progress(scan_id, 100, 'completed', {
                'message': f'Scan completed! Found {len(scan_results["findings"])} issues.',
                'findings_count': len(scan_results['findings']),
                'risk_score': risk_score
            })
            
            print(f"Scan {scan_id} completed successfully")
            
        except Exception as e:
            error_msg = f"Scan failed: {str(e)}"
            print(f"ERROR in _process_scan_async: {error_msg}")
            import traceback
            traceback.print_exc()
            
            if version_id:
                try:
                    self.db_manager.update_version_status(version_id, 'failed', 0)
                except Exception as db_error:
                    print(f"Failed to update version status: {db_error}")
            
            self.scanner_engine.update_progress(scan_id, 100, 'failed', {
                'message': error_msg,
                'error': str(e)
            })
        
        finally:
            # Cleanup
            if temp_dir:
                try:
                    self.scanner_engine.file_scanner.cleanup_temp_dir(temp_dir)
                    print(f"Cleaned up temp directory: {temp_dir}")
                except Exception as cleanup_error:
                    print(f"Failed to cleanup temp directory: {cleanup_error}")
            
            # Clean up uploaded file
            try:
                if 'file_path' in locals() and os.path.exists(file_path):
                    os.remove(file_path)
                    print(f"Cleaned up uploaded file: {file_path}")
            except Exception as cleanup_error:
                print(f"Failed to cleanup uploaded file: {cleanup_error}")
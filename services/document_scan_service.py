from flask import current_app
from werkzeug.datastructures import FileStorage
from typing import Dict, List, Tuple
import os
import tempfile
import re
import sys
sys.path.append('.')
from scanner.scanner_engine import ScannerEngine

class DocumentScanService:
    """
    Document scanning service that uses the unified scanner engine
    to ensure consistent results with Quick Scan
    """
    
    # Supported file extensions
    SUPPORTED_EXTENSIONS = {
        '.py', '.js', '.ts', '.java', '.cpp', '.c', '.cs', '.php', '.rb', '.go',
        '.rs', '.swift', '.kt', '.scala', '.sh', '.bash', '.zsh', '.ps1', '.bat',
        '.yml', '.yaml', '.json', '.xml', '.html', '.css', '.sql', '.md', '.txt',
        '.env', '.config', '.ini', '.properties', '.toml', '.dockerfile'
    }
    
    # Maximum file size (5MB)
    MAX_FILE_SIZE = 5 * 1024 * 1024
    
    def __init__(self):
        """Initialize with unified scanner engine"""
        self.scanner_engine = ScannerEngine()
        
    def validate_file(self, file: FileStorage) -> Tuple[bool, str]:
        """Validate uploaded file"""
        try:
            if not file or not file.filename:
                return False, "No file provided"
            
            # Check file size
            file.seek(0, 2)  # Seek to end
            size = file.tell()
            file.seek(0)  # Reset to beginning
            
            if size > self.MAX_FILE_SIZE:
                return False, f"File too large. Maximum size is {self.MAX_FILE_SIZE // (1024*1024)}MB"
            
            if size == 0:
                return False, "File is empty"
            
            # Check file extension
            _, ext = os.path.splitext(file.filename.lower())
            if ext not in self.SUPPORTED_EXTENSIONS:
                return False, f"Unsupported file type: {ext}. Supported types: {', '.join(sorted(self.SUPPORTED_EXTENSIONS))}"
            
            return True, "File is valid"
            
        except Exception as e:
            return False, f"File validation error: {str(e)}"
    
    def scan_file(self, file: FileStorage, filename: str = None) -> Dict:
        """
        Scan uploaded file using unified scanner engine
        """
        try:
            # Validate file first
            is_valid, message = self.validate_file(file)
            if not is_valid:
                return {
                    'status': 'error',
                    'message': message,
                    'data': None
                }
            
            # Read file content
            content = file.read()
            if isinstance(content, bytes):
                try:
                    content = content.decode('utf-8')
                except UnicodeDecodeError:
                    try:
                        content = content.decode('latin-1')
                    except UnicodeDecodeError:
                        return {
                            'status': 'error',
                            'message': 'Unable to decode file content. Please ensure the file is text-based.',
                            'data': None
                        }
            
            # Use provided filename or original filename
            scan_filename = filename or file.filename
            
            # Use unified scanner engine for consistent results
            scan_result = self.scanner_engine.unified_content_scan(content, scan_filename)
            
            # Generate summary with safe calculations
            summary = self._generate_summary(scan_result['findings'])
            
            return {
                'status': 'success',
                'message': f'Document scan completed successfully. Found {scan_result["total_findings"]} issues.',
                'data': {
                    'filename': scan_filename,
                    'issues': scan_result['findings'],
                    'summary': summary,
                    'risk_score': scan_result['risk_score'],
                    'total_findings': scan_result['total_findings'],
                    'duplicates_removed': scan_result['duplicates_removed']
                }
            }
            
        except Exception as e:
            current_app.logger.error(f"Document scan error: {str(e)}")
            return {
                'status': 'error',
                'message': f'Document scan failed: {str(e)}',
                'data': None
            }
    
    def scan_content(self, content: str, filename: str = 'document.txt') -> Dict:
        """
        Scan text content directly using unified scanner engine
        """
        try:
            if not content or not content.strip():
                return {
                    'status': 'error',
                    'message': 'No content provided for scanning',
                    'data': None
                }
            
            # Use unified scanner engine for consistent results
            scan_result = self.scanner_engine.unified_content_scan(content, filename)
            
            # Generate summary with safe calculations
            summary = self._generate_summary(scan_result['findings'])
            
            return {
                'status': 'success',
                'message': f'Content scan completed successfully. Found {scan_result["total_findings"]} issues.',
                'data': {
                    'filename': filename,
                    'issues': scan_result['findings'],
                    'summary': summary,
                    'risk_score': scan_result['risk_score'],
                    'total_findings': scan_result['total_findings'],
                    'duplicates_removed': scan_result['duplicates_removed']
                }
            }
            
        except Exception as e:
            current_app.logger.error(f"Content scan error: {str(e)}")
            return {
                'status': 'error',
                'message': f'Content scan failed: {str(e)}',
                'data': None
            }
    
    def _generate_summary(self, issues: List[Dict]) -> Dict:
        """Generate summary with safe numeric calculations"""
        try:
            # Initialize severity stats with zeros
            severity_stats = {
                'Critical': 0,
                'High': 0,
                'Medium': 0,
                'Low': 0
            }
            
            # Count issues by severity
            for issue in issues:
                severity = issue.get('severity', 'Low')
                if severity in severity_stats:
                    severity_stats[severity] += 1
            
            # Calculate risk score safely
            risk_calculation = self._calculate_risk_score(severity_stats)
            
            return {
                'total_issues': len(issues),
                'severity_breakdown': severity_stats,
                'risk_calculation': risk_calculation,
                'file_scanned': True
            }
            
        except Exception as e:
            # Return safe defaults on error
            return {
                'total_issues': 0,
                'severity_breakdown': {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0},
                'risk_calculation': {'score': 0, 'level': 'Low', 'description': 'Error calculating risk'},
                'file_scanned': False,
                'error': str(e)
            }
    
    def _calculate_risk_score(self, severity_stats: Dict) -> Dict:
        """Calculate risk score with safe numeric handling"""
        try:
            # Ensure all values are integers and not None/NaN
            critical = max(0, int(severity_stats.get('Critical', 0) or 0))
            high = max(0, int(severity_stats.get('High', 0) or 0))
            medium = max(0, int(severity_stats.get('Medium', 0) or 0))
            low = max(0, int(severity_stats.get('Low', 0) or 0))
            
            # Calculate weighted score
            total_issues = critical + high + medium + low
            
            if total_issues == 0:
                return {
                    'score': 0,
                    'level': 'Low',
                    'description': 'No security issues found'
                }
            
            # Weighted calculation
            weighted_score = (critical * 10) + (high * 7) + (medium * 4) + (low * 1)
            max_possible = total_issues * 10
            
            # Avoid division by zero
            if max_possible == 0:
                risk_percentage = 0
            else:
                risk_percentage = min(100, (weighted_score / max_possible) * 100)
            
            # Determine risk level
            if risk_percentage >= 80:
                level = 'Critical'
            elif risk_percentage >= 60:
                level = 'High'
            elif risk_percentage >= 30:
                level = 'Medium'
            else:
                level = 'Low'
            
            return {
                'score': round(risk_percentage, 1),
                'level': level,
                'description': f'Risk score based on {total_issues} issues',
                'breakdown': {
                    'critical': critical,
                    'high': high,
                    'medium': medium,
                    'low': low,
                    'total': total_issues
                }
            }
            
        except Exception as e:
            # Return safe default on calculation error
            return {
                'score': 0,
                'level': 'Low',
                'description': f'Error calculating risk: {str(e)}',
                'breakdown': {'critical': 0, 'high': 0, 'medium': 0, 'low': 0, 'total': 0}
            }
    
    def get_supported_extensions(self) -> List[str]:
        """Get list of supported file extensions"""
        return sorted(list(self.SUPPORTED_EXTENSIONS))
    
    def get_pattern_info(self) -> Dict:
        """Get information about detection patterns"""
        return {
            'patterns': list(self.scanner_engine.unified_patterns.keys()),
            'supported_extensions': self.get_supported_extensions(),
            'max_file_size_mb': self.MAX_FILE_SIZE // (1024 * 1024)
        }
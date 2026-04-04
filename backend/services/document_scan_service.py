"""
Document Quick Scan Service for SecureCode Guardian
Handles instant document scanning with security pattern detection
"""

import os
import re
import tempfile
import hashlib
from typing import Dict, List, Tuple, Optional
from werkzeug.utils import secure_filename
from werkzeug.datastructures import FileStorage


class DocumentScanService:
    """Service for quick document security scanning"""
    
    # Security patterns for detection
    SECURITY_PATTERNS = {
        'api_key': {
            'patterns': [
                r'(?i)(api[_-]?key|apikey)\s*[:=]\s*["\']?([a-zA-Z0-9_\-]{16,})["\']?',
                r'(?i)(access[_-]?key|accesskey)\s*[:=]\s*["\']?([a-zA-Z0-9_\-]{16,})["\']?',
                r'(?i)(secret[_-]?key|secretkey)\s*[:=]\s*["\']?([a-zA-Z0-9_\-]{16,})["\']?',
            ],
            'severity': 'Critical',
            'description': 'Hardcoded API key detected'
        },
        'password': {
            'patterns': [
                r'(?i)(password|passwd|pwd)\s*[:=]\s*["\']([^"\']{4,})["\']',
                r'(?i)(pass)\s*[:=]\s*["\']([^"\']{4,})["\']',
            ],
            'severity': 'High',
            'description': 'Hardcoded password detected'
        },
        'token': {
            'patterns': [
                r'(?i)(token|auth[_-]?token)\s*[:=]\s*["\']?([a-zA-Z0-9_\-\.]{20,})["\']?',
                r'(?i)(bearer[_-]?token)\s*[:=]\s*["\']?([a-zA-Z0-9_\-\.]{20,})["\']?',
                r'(?i)(jwt[_-]?token)\s*[:=]\s*["\']?([a-zA-Z0-9_\-\.]{20,})["\']?',
            ],
            'severity': 'High',
            'description': 'Authentication token detected'
        },
        'database_url': {
            'patterns': [
                r'(?i)(database[_-]?url|db[_-]?url)\s*[:=]\s*["\']?((?:mysql|postgresql|mongodb|redis)://[^"\']+)["\']?',
                r'(?i)(connection[_-]?string)\s*[:=]\s*["\']?([^"\']*(?:server|host|database)[^"\']*)["\']?',
            ],
            'severity': 'High',
            'description': 'Database connection string detected'
        },
        'private_key': {
            'patterns': [
                r'-----BEGIN\s+(?:RSA\s+)?PRIVATE\s+KEY-----',
                r'-----BEGIN\s+OPENSSH\s+PRIVATE\s+KEY-----',
                r'(?i)(private[_-]?key)\s*[:=]\s*["\']?([a-zA-Z0-9+/=]{40,})["\']?',
            ],
            'severity': 'Critical',
            'description': 'Private key detected'
        },
        'aws_credentials': {
            'patterns': [
                r'(?i)(aws[_-]?access[_-]?key[_-]?id)\s*[:=]\s*["\']?(AKIA[0-9A-Z]{16})["\']?',
                r'(?i)(aws[_-]?secret[_-]?access[_-]?key)\s*[:=]\s*["\']?([a-zA-Z0-9+/]{40})["\']?',
            ],
            'severity': 'Critical',
            'description': 'AWS credentials detected'
        },
        'debug_flag': {
            'patterns': [
                r'(?i)(debug)\s*[:=]\s*(true|1|yes|on)',
                r'(?i)(development|dev[_-]?mode)\s*[:=]\s*(true|1|yes|on)',
            ],
            'severity': 'Medium',
            'description': 'Debug flag enabled in production'
        },
        'sql_injection': {
            'patterns': [
                r'(?i)(select|insert|update|delete)\s+.*\s+(from|into|set|where)\s+.*\+.*["\']',
                r'(?i)query\s*[:=]\s*["\'][^"\']*\+[^"\']*["\']',
            ],
            'severity': 'High',
            'description': 'Potential SQL injection vulnerability'
        },
        'hardcoded_ip': {
            'patterns': [
                r'(?i)(server|host|ip)\s*[:=]\s*["\']?(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})["\']?',
            ],
            'severity': 'Medium',
            'description': 'Hardcoded IP address detected'
        },
        'insecure_protocol': {
            'patterns': [
                r'(?i)(http://[^"\']+)',
                r'(?i)(ftp://[^"\']+)',
            ],
            'severity': 'Medium',
            'description': 'Insecure protocol usage detected'
        }
    }
    
    ALLOWED_EXTENSIONS = {
        '.txt', '.py', '.js', '.ts', '.java', '.cpp', '.c', '.h', '.php', 
        '.rb', '.go', '.rs', '.swift', '.kt', '.scala', '.sh', '.bat', 
        '.ps1', '.sql', '.json', '.xml', '.yaml', '.yml', '.html', 
        '.css', '.scss', '.less', '.md', '.env', '.config', '.ini'
    }
    
    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
    
    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
    
    def validate_file(self, file: FileStorage) -> Tuple[bool, str]:
        """Validate uploaded file"""
        if not file or not file.filename:
            return False, "No file provided"
        
        # Check file extension
        filename = secure_filename(file.filename)
        file_ext = os.path.splitext(filename)[1].lower()
        
        if file_ext not in self.ALLOWED_EXTENSIONS:
            return False, f"File type {file_ext} not supported"
        
        # Check file size (approximate)
        file.seek(0, os.SEEK_END)
        size = file.tell()
        file.seek(0)
        
        if size > self.MAX_FILE_SIZE:
            return False, f"File too large. Maximum size: {self.MAX_FILE_SIZE // (1024*1024)}MB"
        
        return True, "Valid file"
    
    def scan_file(self, file: FileStorage, filename: str = None) -> Dict:
        """
        Scan uploaded file for security issues
        
        Args:
            file: Uploaded file object
            filename: Optional custom filename
            
        Returns:
            Dict with scan results
        """
        try:
            # Validate file
            is_valid, message = self.validate_file(file)
            if not is_valid:
                return {
                    'status': 'error',
                    'message': message,
                    'issues': []
                }
            
            # Read file content
            content = file.read().decode('utf-8', errors='ignore')
            file.seek(0)  # Reset file pointer
            
            # Use provided filename or original
            scan_filename = filename or secure_filename(file.filename)
            
            # Perform scan
            issues = self._scan_content(content, scan_filename)
            
            # Generate summary
            summary = self._generate_summary(issues)
            
            return {
                'status': 'success',
                'filename': scan_filename,
                'file_size': len(content),
                'issues': issues,
                'summary': summary
            }
            
        except UnicodeDecodeError:
            return {
                'status': 'error',
                'message': 'File encoding not supported. Please use UTF-8 encoded files.',
                'issues': []
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Scan failed: {str(e)}',
                'issues': []
            }
    
    def scan_content(self, content: str, filename: str = 'document.txt') -> Dict:
        """
        Scan text content for security issues
        
        Args:
            content: Text content to scan
            filename: Filename for context
            
        Returns:
            Dict with scan results
        """
        try:
            issues = self._scan_content(content, filename)
            summary = self._generate_summary(issues)
            
            return {
                'status': 'success',
                'filename': filename,
                'content_length': len(content),
                'issues': issues,
                'summary': summary
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Content scan failed: {str(e)}',
                'issues': []
            }
    
    def _scan_content(self, content: str, filename: str) -> List[Dict]:
        """Scan content using security patterns"""
        issues = []
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            for issue_type, pattern_info in self.SECURITY_PATTERNS.items():
                for pattern in pattern_info['patterns']:
                    matches = re.finditer(pattern, line)
                    for match in matches:
                        # Extract sensitive value if captured
                        sensitive_value = match.group(2) if match.groups() and len(match.groups()) > 1 else match.group(0)
                        
                        # Mask sensitive value for display
                        masked_value = self._mask_sensitive_value(sensitive_value)
                        
                        issue = {
                            'type': issue_type,
                            'severity': pattern_info['severity'],
                            'description': f"{pattern_info['description']}: {masked_value}",
                            'file': filename,
                            'line': line_num,
                            'column': match.start() + 1,
                            'matched_text': match.group(0)[:100],  # Limit length
                            'pattern_matched': pattern
                        }
                        
                        issues.append(issue)
        
        return issues
    
    def _mask_sensitive_value(self, value: str) -> str:
        """Mask sensitive values for safe display"""
        if len(value) <= 4:
            return '*' * len(value)
        elif len(value) <= 8:
            return value[:2] + '*' * (len(value) - 4) + value[-2:]
        else:
            return value[:4] + '*' * (len(value) - 8) + value[-4:]
    
    def _generate_summary(self, issues: List[Dict]) -> Dict:
        """Generate scan summary statistics"""
        if not issues:
            return {
                'total_issues': 0,
                'severity_stats': {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0},
                'risk_score': {'score': 100, 'level': 'Low'},
                'issue_types': {}
            }
        
        # Count by severity
        severity_stats = {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0}
        issue_types = {}
        
        for issue in issues:
            severity = issue['severity']
            issue_type = issue['type']
            
            severity_stats[severity] = severity_stats.get(severity, 0) + 1
            issue_types[issue_type] = issue_types.get(issue_type, 0) + 1
        
        # Calculate risk score
        risk_score = self._calculate_risk_score(severity_stats)
        
        return {
            'total_issues': len(issues),
            'severity_stats': severity_stats,
            'risk_score': risk_score,
            'issue_types': issue_types
        }
    
    def _calculate_risk_score(self, severity_stats: Dict) -> Dict:
        """Calculate risk score based on severity distribution"""
        # Weighted scoring: Critical=25, High=15, Medium=8, Low=3
        weights = {'Critical': 25, 'High': 15, 'Medium': 8, 'Low': 3}
        
        total_weight = sum(severity_stats.get(sev, 0) * weight 
                          for sev, weight in weights.items())
        
        # Convert to 0-100 scale (lower is better)
        risk_score = min(100, total_weight)
        
        # Determine risk level
        if risk_score >= 80:
            level = 'Critical'
        elif risk_score >= 60:
            level = 'High'
        elif risk_score >= 30:
            level = 'Medium'
        else:
            level = 'Low'
        
        return {
            'score': risk_score,
            'level': level
        }
    
    def get_supported_extensions(self) -> List[str]:
        """Get list of supported file extensions"""
        return sorted(list(self.ALLOWED_EXTENSIONS))
    
    def get_pattern_info(self) -> Dict:
        """Get information about security patterns"""
        return {
            pattern_type: {
                'description': info['description'],
                'severity': info['severity'],
                'pattern_count': len(info['patterns'])
            }
            for pattern_type, info in self.SECURITY_PATTERNS.items()
        }
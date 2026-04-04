import re
from pathlib import Path

class PatternDetector:
    def __init__(self):
        self.patterns = {
            'sql_injection': {
                'patterns': [
                    r'["\']?\s*\+\s*["\']?\s*SELECT\s+',
                    r'["\']?\s*\+\s*["\']?\s*INSERT\s+',
                    r'["\']?\s*\+\s*["\']?\s*UPDATE\s+',
                    r'["\']?\s*\+\s*["\']?\s*DELETE\s+',
                    r'["\']?\s*\+\s*["\']?\s*DROP\s+',
                    r'execute\s*\(\s*["\'][^"\']*["\']?\s*\+',
                    r'query\s*\(\s*["\'][^"\']*["\']?\s*\+',
                    r'\.format\s*\([^)]*\)\s*["\'].*SELECT',
                    r'%s.*SELECT|INSERT|UPDATE|DELETE',
                ],
                'description': 'Potential SQL Injection vulnerability',
                'severity': 'Critical'
            },
            'debug_mode': {
                'patterns': [
                    r'DEBUG\s*=\s*True',
                    r'debug\s*:\s*true',
                    r'app\.debug\s*=\s*True',
                    r'--debug',
                    r'console\.log\s*\(',
                    r'print\s*\(',
                    r'var_dump\s*\(',
                    r'echo\s+.*\$',
                ],
                'description': 'Debug mode enabled or debug statements found',
                'severity': 'Medium'
            },
            'hardcoded_secrets': {
                'patterns': [
                    r'SECRET_KEY\s*=\s*["\'][^"\']{10,}["\']',
                    r'API_SECRET\s*=\s*["\'][^"\']{10,}["\']',
                    r'ENCRYPTION_KEY\s*=\s*["\'][^"\']{10,}["\']',
                    r'PRIVATE_KEY\s*=\s*["\'][^"\']{10,}["\']',
                ],
                'description': 'Hardcoded secrets in source code',
                'severity': 'High'
            },
            'weak_crypto': {
                'patterns': [
                    r'md5\s*\(',
                    r'sha1\s*\(',
                    r'DES\s*\(',
                    r'RC4\s*\(',
                    r'hashlib\.md5',
                    r'hashlib\.sha1',
                    r'Cipher\.DES',
                    r'crypto\.MD5',
                ],
                'description': 'Weak cryptographic algorithm usage',
                'severity': 'High'
            },
            'insecure_random': {
                'patterns': [
                    r'Math\.random\s*\(',
                    r'random\.random\s*\(',
                    r'rand\s*\(',
                    r'srand\s*\(',
                    r'Random\s*\(\s*\)',
                ],
                'description': 'Insecure random number generation',
                'severity': 'Medium'
            },
            'path_traversal': {
                'patterns': [
                    r'\.\./',
                    r'\.\.[\\\\]',
                    r'os\.path\.join\s*\([^)]*\.\.',
                    r'open\s*\([^)]*\.\.',
                    r'file_get_contents\s*\([^)]*\.\.',
                ],
                'description': 'Potential path traversal vulnerability',
                'severity': 'High'
            },
            'command_injection': {
                'patterns': [
                    r'os\.system\s*\([^)]*\+',
                    r'subprocess\.call\s*\([^)]*\+',
                    r'exec\s*\([^)]*\+',
                    r'eval\s*\([^)]*\+',
                    r'shell_exec\s*\([^)]*\+',
                    r'system\s*\([^)]*\+',
                ],
                'description': 'Potential command injection vulnerability',
                'severity': 'Critical'
            },
            'xss_vulnerability': {
                'patterns': [
                    r'innerHTML\s*=\s*[^;]*\+',
                    r'document\.write\s*\([^)]*\+',
                    r'\.html\s*\([^)]*\+',
                    r'echo\s+[^;]*\$_',
                    r'print\s+[^;]*\$_',
                ],
                'description': 'Potential Cross-Site Scripting (XSS) vulnerability',
                'severity': 'High'
            },
            'insecure_http': {
                'patterns': [
                    r'http://[^/\s]+',
                    r'["\']http://[^"\']+["\']',
                    r'url\s*=\s*["\']http://',
                    r'endpoint\s*=\s*["\']http://',
                ],
                'description': 'Insecure HTTP connection (should use HTTPS)',
                'severity': 'Medium'
            },
            'csrf_missing': {
                'patterns': [
                    r'@app\.route.*methods.*POST',
                    r'app\.post\s*\(',
                    r'router\.post\s*\(',
                    r'@PostMapping',
                ],
                'description': 'POST endpoint without CSRF protection',
                'severity': 'Medium',
                'check_context': True
            }
        }
        
        # File-specific patterns
        self.file_patterns = {
            '.env': {
                'exposed_env': {
                    'patterns': [r'.+'],
                    'description': 'Environment file should not be in version control',
                    'severity': 'High'
                }
            },
            'config.py': {
                'debug_config': {
                    'patterns': [r'DEBUG\s*=\s*True'],
                    'description': 'Debug mode enabled in configuration',
                    'severity': 'High'
                }
            }
        }
    
    def check_csrf_context(self, line, lines, line_num):
        """Check if CSRF protection is present in context"""
        # Look for CSRF tokens in surrounding lines
        context_range = 10
        start = max(0, line_num - context_range)
        end = min(len(lines), line_num + context_range)
        
        csrf_indicators = [
            'csrf_token', 'CSRFProtect', '@csrf.exempt', 
            'csrf_exempt', 'csrf_protect', 'CsrfViewMiddleware'
        ]
        
        for i in range(start, end):
            for indicator in csrf_indicators:
                if indicator in lines[i]:
                    return True
        
        return False
    
    def scan_content(self, content, file_path):
        """Scan content for security patterns"""
        findings = []
        lines = content.split('\n')
        file_ext = Path(file_path).suffix.lower()
        filename = Path(file_path).name
        
        # Check file-specific patterns
        if filename in self.file_patterns:
            for pattern_name, pattern_info in self.file_patterns[filename].items():
                findings.extend(self._scan_patterns(
                    lines, pattern_info, file_path, pattern_name
                ))
        
        # Check general patterns
        for pattern_name, pattern_info in self.patterns.items():
            if pattern_name == 'csrf_missing':
                findings.extend(self._scan_csrf_patterns(lines, pattern_info, file_path))
            else:
                findings.extend(self._scan_patterns(
                    lines, pattern_info, file_path, pattern_name
                ))
        
        return findings
    
    def _scan_patterns(self, lines, pattern_info, file_path, pattern_name):
        """Scan for specific patterns"""
        findings = []
        
        for line_num, line in enumerate(lines, 1):
            for pattern in pattern_info['patterns']:
                matches = re.finditer(pattern, line, re.IGNORECASE)
                
                for match in matches:
                    finding = {
                        'type': 'pattern',
                        'subtype': pattern_name,
                        'severity': pattern_info['severity'],
                        'description': pattern_info['description'],
                        'file': file_path,
                        'line': line_num,
                        'column': match.start() + 1,
                        'matched_text': match.group(),
                        'line_content': line.strip(),
                        'details': f"Pattern '{pattern_name}' found in {file_path}:{line_num}"
                    }
                    
                    findings.append(finding)
        
        return findings
    
    def _scan_csrf_patterns(self, lines, pattern_info, file_path):
        """Scan for CSRF vulnerabilities with context checking"""
        findings = []
        
        for line_num, line in enumerate(lines, 1):
            for pattern in pattern_info['patterns']:
                matches = re.finditer(pattern, line, re.IGNORECASE)
                
                for match in matches:
                    # Check if CSRF protection is present
                    if not self.check_csrf_context(line, lines, line_num - 1):
                        finding = {
                            'type': 'pattern',
                            'subtype': 'csrf_missing',
                            'severity': pattern_info['severity'],
                            'description': pattern_info['description'],
                            'file': file_path,
                            'line': line_num,
                            'column': match.start() + 1,
                            'matched_text': match.group(),
                            'line_content': line.strip(),
                            'details': f"POST endpoint without CSRF protection in {file_path}:{line_num}"
                        }
                        
                        findings.append(finding)
        
        return findings
    
    def scan_file(self, file_path, content):
        """Scan a single file for security patterns"""
        try:
            findings = self.scan_content(content, file_path)
            return findings
        except Exception as e:
            return [{
                'type': 'error',
                'severity': 'Low',
                'description': f'Error scanning file for patterns: {str(e)}',
                'file': file_path,
                'line': 0,
                'details': str(e)
            }]
    
    def get_severity_score(self, severity):
        """Get numeric score for severity"""
        scores = {
            'Critical': 10,
            'High': 7,
            'Medium': 4,
            'Low': 1
        }
        return scores.get(severity, 1)
    
    def generate_report(self, findings):
        """Generate summary report of pattern findings"""
        if not findings:
            return {'total': 0, 'by_severity': {}, 'by_type': {}}
        
        by_severity = {}
        by_type = {}
        
        for finding in findings:
            severity = finding['severity']
            subtype = finding.get('subtype', 'unknown')
            
            by_severity[severity] = by_severity.get(severity, 0) + 1
            by_type[subtype] = by_type.get(subtype, 0) + 1
        
        return {
            'total': len(findings),
            'by_severity': by_severity,
            'by_type': by_type,
            'risk_score': sum(self.get_severity_score(f['severity']) for f in findings)
        }
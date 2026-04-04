import re
import json

class SecretDetector:
    def __init__(self):
        self.patterns = {
            'aws_access_key': {
                'pattern': r'AKIA[0-9A-Z]{16}',
                'description': 'AWS Access Key ID',
                'severity': 'Critical'
            },
            'aws_secret_key': {
                'pattern': r'[A-Za-z0-9/+=]{40}',
                'description': 'AWS Secret Access Key',
                'severity': 'Critical',
                'context_required': ['aws', 'secret', 'key']
            },
            'github_token': {
                'pattern': r'ghp_[A-Za-z0-9]{36}',
                'description': 'GitHub Personal Access Token',
                'severity': 'Critical'
            },
            'github_oauth': {
                'pattern': r'gho_[A-Za-z0-9]{36}',
                'description': 'GitHub OAuth Token',
                'severity': 'Critical'
            },
            'slack_token': {
                'pattern': r'xox[baprs]-[A-Za-z0-9-]+',
                'description': 'Slack Token',
                'severity': 'High'
            },
            'discord_token': {
                'pattern': r'[MN][A-Za-z\d]{23}\.[\w-]{6}\.[\w-]{27}',
                'description': 'Discord Bot Token',
                'severity': 'High'
            },
            'jwt_token': {
                'pattern': r'eyJ[A-Za-z0-9-_=]+\.[A-Za-z0-9-_=]+\.?[A-Za-z0-9-_.+/=]*',
                'description': 'JWT Token',
                'severity': 'Medium'
            },
            'api_key_generic': {
                'pattern': r'["\']?[Aa]pi[_-]?[Kk]ey["\']?\s*[:=]\s*["\']?[A-Za-z0-9]{20,}["\']?',
                'description': 'Generic API Key',
                'severity': 'High'
            },
            'password_field': {
                'pattern': r'["\']?[Pp]assword["\']?\s*[:=]\s*["\'][^"\']{8,}["\']',
                'description': 'Hardcoded Password',
                'severity': 'High'
            },
            'database_url': {
                'pattern': r'[a-zA-Z][a-zA-Z0-9+.-]*://[^\s]+:[^\s]+@[^\s]+',
                'description': 'Database Connection String',
                'severity': 'Critical'
            },
            'private_key': {
                'pattern': r'-----BEGIN [A-Z ]+PRIVATE KEY-----',
                'description': 'Private Key',
                'severity': 'Critical'
            },
            'google_api_key': {
                'pattern': r'AIza[0-9A-Za-z-_]{35}',
                'description': 'Google API Key',
                'severity': 'High'
            },
            'stripe_key': {
                'pattern': r'sk_live_[0-9a-zA-Z]{24}',
                'description': 'Stripe Live Secret Key',
                'severity': 'Critical'
            },
            'mailgun_key': {
                'pattern': r'key-[0-9a-zA-Z]{32}',
                'description': 'Mailgun API Key',
                'severity': 'Medium'
            },
            'twilio_key': {
                'pattern': r'SK[0-9a-fA-F]{32}',
                'description': 'Twilio API Key',
                'severity': 'High'
            }
        }
        
        # Common false positive patterns
        self.false_positives = [
            r'example\.com',
            r'localhost',
            r'127\.0\.0\.1',
            r'test[_-]?key',
            r'dummy[_-]?key',
            r'fake[_-]?key',
            r'placeholder',
            r'your[_-]?key[_-]?here',
            r'<[^>]+>',  # HTML/XML tags
            r'\$\{[^}]+\}',  # Template variables
        ]
    
    def is_false_positive(self, match, line):
        """Check if match is likely a false positive"""
        match_lower = match.lower()
        line_lower = line.lower()
        
        for fp_pattern in self.false_positives:
            if re.search(fp_pattern, match_lower) or re.search(fp_pattern, line_lower):
                return True
        
        # Check for common test/example indicators
        test_indicators = ['test', 'example', 'demo', 'sample', 'mock', 'fake']
        for indicator in test_indicators:
            if indicator in line_lower:
                return True
        
        return False
    
    def check_context(self, pattern_info, line):
        """Check if required context is present"""
        if 'context_required' not in pattern_info:
            return True
        
        line_lower = line.lower()
        for context in pattern_info['context_required']:
            if context.lower() in line_lower:
                return True
        
        return False
    
    def scan_content(self, content, file_path):
        """Scan content for secrets"""
        findings = []
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            for secret_type, pattern_info in self.patterns.items():
                pattern = pattern_info['pattern']
                matches = re.finditer(pattern, line, re.IGNORECASE)
                
                for match in matches:
                    matched_text = match.group()
                    
                    # Skip false positives
                    if self.is_false_positive(matched_text, line):
                        continue
                    
                    # Check required context
                    if not self.check_context(pattern_info, line):
                        continue
                    
                    # Create finding
                    finding = {
                        'type': 'secret',
                        'subtype': secret_type,
                        'severity': pattern_info['severity'],
                        'description': pattern_info['description'],
                        'file': file_path,
                        'line': line_num,
                        'column': match.start() + 1,
                        'matched_text': matched_text[:50] + '...' if len(matched_text) > 50 else matched_text,
                        'line_content': line.strip(),
                        'details': f"Found {pattern_info['description']} in {file_path}:{line_num}"
                    }
                    
                    findings.append(finding)
        
        return findings
    
    def scan_file(self, file_path, content):
        """Scan a single file for secrets"""
        try:
            findings = self.scan_content(content, file_path)
            return findings
        except Exception as e:
            return [{
                'type': 'error',
                'severity': 'Low',
                'description': f'Error scanning file for secrets: {str(e)}',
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
        """Generate summary report of secret findings"""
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
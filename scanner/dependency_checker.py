import json
import re
import requests
from pathlib import Path

class DependencyChecker:
    def __init__(self):
        self.vulnerability_db = {
            # Python packages with known vulnerabilities
            'python': {
                'django': {
                    'vulnerable_versions': ['<3.2.13', '<4.0.4'],
                    'description': 'SQL injection vulnerability',
                    'severity': 'Critical'
                },
                'flask': {
                    'vulnerable_versions': ['<2.0.3'],
                    'description': 'Open redirect vulnerability',
                    'severity': 'Medium'
                },
                'requests': {
                    'vulnerable_versions': ['<2.20.0'],
                    'description': 'Certificate verification bypass',
                    'severity': 'High'
                },
                'pyyaml': {
                    'vulnerable_versions': ['<5.4'],
                    'description': 'Arbitrary code execution',
                    'severity': 'Critical'
                },
                'pillow': {
                    'vulnerable_versions': ['<8.3.2'],
                    'description': 'Buffer overflow vulnerability',
                    'severity': 'High'
                },
                'urllib3': {
                    'vulnerable_versions': ['<1.26.5'],
                    'description': 'HTTPS proxy tunnel vulnerability',
                    'severity': 'Medium'
                }
            },
            # JavaScript packages with known vulnerabilities
            'javascript': {
                'lodash': {
                    'vulnerable_versions': ['<4.17.21'],
                    'description': 'Prototype pollution vulnerability',
                    'severity': 'High'
                },
                'axios': {
                    'vulnerable_versions': ['<0.21.1'],
                    'description': 'Server-side request forgery',
                    'severity': 'Medium'
                },
                'express': {
                    'vulnerable_versions': ['<4.17.3'],
                    'description': 'Open redirect vulnerability',
                    'severity': 'Medium'
                },
                'moment': {
                    'vulnerable_versions': ['<2.29.2'],
                    'description': 'Regular expression denial of service',
                    'severity': 'High'
                },
                'node-fetch': {
                    'vulnerable_versions': ['<2.6.7'],
                    'description': 'Information exposure vulnerability',
                    'severity': 'Medium'
                },
                'ws': {
                    'vulnerable_versions': ['<7.4.6'],
                    'description': 'Regular expression denial of service',
                    'severity': 'High'
                }
            }
        }
        
        # Deprecated or insecure packages
        self.deprecated_packages = {
            'python': {
                'md5', 'sha', 'crypt', 'random', 'pickle'
            },
            'javascript': {
                'request', 'node-uuid', 'crypto-js'
            }
        }
    
    def parse_requirements_txt(self, content):
        """Parse Python requirements.txt file"""
        dependencies = []
        lines = content.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # Handle different requirement formats
            if '==' in line:
                name, version = line.split('==', 1)
                dependencies.append({
                    'name': name.strip(),
                    'version': version.strip(),
                    'operator': '=='
                })
            elif '>=' in line:
                name, version = line.split('>=', 1)
                dependencies.append({
                    'name': name.strip(),
                    'version': version.strip(),
                    'operator': '>='
                })
            elif '>' in line:
                name, version = line.split('>', 1)
                dependencies.append({
                    'name': name.strip(),
                    'version': version.strip(),
                    'operator': '>'
                })
            else:
                dependencies.append({
                    'name': line.strip(),
                    'version': 'latest',
                    'operator': ''
                })
        
        return dependencies
    
    def parse_package_json(self, content):
        """Parse JavaScript package.json file"""
        try:
            data = json.loads(content)
            dependencies = []
            
            # Parse dependencies
            for dep_type in ['dependencies', 'devDependencies']:
                if dep_type in data:
                    for name, version in data[dep_type].items():
                        # Clean version string
                        clean_version = re.sub(r'[^0-9.]', '', version)
                        dependencies.append({
                            'name': name,
                            'version': clean_version or version,
                            'operator': '==',
                            'type': dep_type
                        })
            
            return dependencies
        except json.JSONDecodeError:
            return []
    
    def parse_pipfile(self, content):
        """Parse Python Pipfile"""
        dependencies = []
        lines = content.split('\n')
        in_packages = False
        
        for line in lines:
            line = line.strip()
            if line == '[packages]':
                in_packages = True
                continue
            elif line.startswith('[') and line != '[packages]':
                in_packages = False
                continue
            
            if in_packages and '=' in line:
                parts = line.split('=', 1)
                if len(parts) == 2:
                    name = parts[0].strip()
                    version = parts[1].strip().strip('"\'')
                    dependencies.append({
                        'name': name,
                        'version': version,
                        'operator': '=='
                    })
        
        return dependencies
    
    def check_version_vulnerability(self, package_name, version, language):
        """Check if package version is vulnerable"""
        if language not in self.vulnerability_db:
            return None
        
        package_vulns = self.vulnerability_db[language].get(package_name.lower())
        if not package_vulns:
            return None
        
        # Simple version comparison (in production, use proper semver)
        for vuln_version in package_vulns['vulnerable_versions']:
            if self.is_vulnerable_version(version, vuln_version):
                return {
                    'package': package_name,
                    'version': version,
                    'vulnerability': package_vulns['description'],
                    'severity': package_vulns['severity'],
                    'vulnerable_range': vuln_version
                }
        
        return None
    
    def is_vulnerable_version(self, current_version, vulnerable_range):
        """Simple version comparison (basic implementation)"""
        if vulnerable_range.startswith('<'):
            target_version = vulnerable_range[1:]
            return self.compare_versions(current_version, target_version) < 0
        elif vulnerable_range.startswith('<='):
            target_version = vulnerable_range[2:]
            return self.compare_versions(current_version, target_version) <= 0
        elif vulnerable_range.startswith('>'):
            target_version = vulnerable_range[1:]
            return self.compare_versions(current_version, target_version) > 0
        elif vulnerable_range.startswith('>='):
            target_version = vulnerable_range[2:]
            return self.compare_versions(current_version, target_version) >= 0
        else:
            return current_version == vulnerable_range
    
    def compare_versions(self, v1, v2):
        """Basic version comparison"""
        try:
            v1_parts = [int(x) for x in v1.split('.')]
            v2_parts = [int(x) for x in v2.split('.')]
            
            # Pad shorter version with zeros
            max_len = max(len(v1_parts), len(v2_parts))
            v1_parts.extend([0] * (max_len - len(v1_parts)))
            v2_parts.extend([0] * (max_len - len(v2_parts)))
            
            for i in range(max_len):
                if v1_parts[i] < v2_parts[i]:
                    return -1
                elif v1_parts[i] > v2_parts[i]:
                    return 1
            
            return 0
        except (ValueError, AttributeError):
            return 0
    
    def check_deprecated_package(self, package_name, language):
        """Check if package is deprecated"""
        if language in self.deprecated_packages:
            if package_name.lower() in self.deprecated_packages[language]:
                return {
                    'package': package_name,
                    'reason': 'Package is deprecated or insecure',
                    'severity': 'Medium'
                }
        return None
    
    def scan_dependencies(self, file_path, content):
        """Scan dependency file for vulnerabilities"""
        findings = []
        filename = Path(file_path).name.lower()
        
        dependencies = []
        language = None
        
        # Parse different dependency files
        if filename == 'requirements.txt':
            dependencies = self.parse_requirements_txt(content)
            language = 'python'
        elif filename == 'package.json':
            dependencies = self.parse_package_json(content)
            language = 'javascript'
        elif filename == 'pipfile':
            dependencies = self.parse_pipfile(content)
            language = 'python'
        else:
            return findings
        
        # Check each dependency
        for dep in dependencies:
            # Check for vulnerabilities
            vuln = self.check_version_vulnerability(dep['name'], dep['version'], language)
            if vuln:
                findings.append({
                    'type': 'dependency',
                    'subtype': 'vulnerability',
                    'severity': vuln['severity'],
                    'description': f"Vulnerable dependency: {vuln['package']} {vuln['version']}",
                    'file': file_path,
                    'line': 0,
                    'details': f"{vuln['vulnerability']} (vulnerable range: {vuln['vulnerable_range']})",
                    'package': vuln['package'],
                    'version': vuln['version']
                })
            
            # Check for deprecated packages
            deprecated = self.check_deprecated_package(dep['name'], language)
            if deprecated:
                findings.append({
                    'type': 'dependency',
                    'subtype': 'deprecated',
                    'severity': deprecated['severity'],
                    'description': f"Deprecated package: {deprecated['package']}",
                    'file': file_path,
                    'line': 0,
                    'details': deprecated['reason'],
                    'package': deprecated['package']
                })
        
        return findings
    
    def scan_file(self, file_path, content):
        """Scan a single dependency file"""
        try:
            findings = self.scan_dependencies(file_path, content)
            return findings
        except Exception as e:
            return [{
                'type': 'error',
                'severity': 'Low',
                'description': f'Error scanning dependencies: {str(e)}',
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
        """Generate summary report of dependency findings"""
        if not findings:
            return {'total': 0, 'by_severity': {}, 'by_type': {}}
        
        by_severity = {}
        by_type = {}
        vulnerable_packages = set()
        
        for finding in findings:
            severity = finding['severity']
            subtype = finding.get('subtype', 'unknown')
            
            by_severity[severity] = by_severity.get(severity, 0) + 1
            by_type[subtype] = by_type.get(subtype, 0) + 1
            
            if 'package' in finding:
                vulnerable_packages.add(finding['package'])
        
        return {
            'total': len(findings),
            'by_severity': by_severity,
            'by_type': by_type,
            'vulnerable_packages': list(vulnerable_packages),
            'risk_score': sum(self.get_severity_score(f['severity']) for f in findings)
        }
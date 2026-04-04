import os
import threading
import hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from .file_scanner import FileScanner
from .secret_detector import SecretDetector
from .pattern_detector import PatternDetector
from .dependency_checker import DependencyChecker
from .risk_engine import RiskEngine

class ScannerEngine:
    def __init__(self):
        self.file_scanner = FileScanner()
        self.secret_detector = SecretDetector()
        self.pattern_detector = PatternDetector()
        self.dependency_checker = DependencyChecker()
        self.risk_engine = RiskEngine()
        
        # Optimize for maximum multi-core usage
        cpu_count = os.cpu_count() or 1
        self.max_workers = min(32, cpu_count * 8)  # Use up to 8x CPU cores, max 32 workers
        self.scan_progress = {}
        self.scan_lock = threading.Lock()
        
        print(f"🚀 Scanner Engine initialized with {self.max_workers} workers (CPU cores: {cpu_count})")
    
    def generate_finding_hash(self, finding):
        """Generate unique hash for finding to detect duplicates"""
        # Create hash based on key attributes
        hash_data = f"{finding.get('type', '')}-{finding.get('subtype', '')}-{finding.get('description', '')}-{finding.get('file', '')}-{finding.get('line', 0)}"
        return hashlib.md5(hash_data.encode()).hexdigest()
    
    def remove_duplicates(self, findings):
        """Remove duplicate findings based on hash"""
        seen_hashes = set()
        unique_findings = []
        duplicate_count = 0
        
        for finding in findings:
            finding_hash = self.generate_finding_hash(finding)
            if finding_hash not in seen_hashes:
                seen_hashes.add(finding_hash)
                finding['hash'] = finding_hash
                unique_findings.append(finding)
            else:
                duplicate_count += 1
        
        return unique_findings, duplicate_count
    
    def filter_findings(self, findings, filters):
        """Filter findings based on criteria"""
        if not filters:
            return findings
        
        filtered = findings
        
        # Filter by severity
        if filters.get('severity'):
            severities = filters['severity'] if isinstance(filters['severity'], list) else [filters['severity']]
            filtered = [f for f in filtered if f.get('severity') in severities]
        
        # Filter by type
        if filters.get('type'):
            types = filters['type'] if isinstance(filters['type'], list) else [filters['type']]
            filtered = [f for f in filtered if f.get('type') in types]
        
        # Filter by file
        if filters.get('file'):
            file_pattern = filters['file'].lower()
            filtered = [f for f in filtered if file_pattern in f.get('file', '').lower()]
        
        # Filter by description
        if filters.get('description'):
            desc_pattern = filters['description'].lower()
            filtered = [f for f in filtered if desc_pattern in f.get('description', '').lower()]
        
        return filtered
    
    def update_progress(self, scan_id, progress, status='scanning', details=None):
        """Update scan progress with more details"""
        with self.scan_lock:
            import time
            self.scan_progress[scan_id] = {
                'progress': min(100, max(0, progress)),  # Ensure progress is between 0-100
                'status': status,
                'details': details or {},
                'thread_id': threading.current_thread().ident,
                'updated_at': time.time()
            }
            print(f"📊 Progress update for {scan_id}: {progress}% - {status}")
    
    def get_progress(self, scan_id):
        """Get scan progress"""
        with self.scan_lock:
            progress_data = self.scan_progress.get(scan_id, {'progress': 0, 'status': 'unknown'})
            print(f"📊 Progress request for {scan_id}: {progress_data}")
            return progress_data
    
    def scan_single_file(self, file_info):
        """Scan a single file with all detectors - highly optimized"""
        file_path = file_info['path']
        relative_path = file_info['relative_path']
        
        # Read file content with timeout
        content, error = self.file_scanner.read_file_content(file_path, max_size=2*1024*1024)  # 2MB limit
        if error:
            return [{
                'type': 'error',
                'severity': 'Low',
                'description': f'Could not read file: {error}',
                'file': relative_path,
                'line': 0,
                'details': error
            }]
        
        all_findings = []
        
        # Run detectors in parallel for maximum speed
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = []
            
            # Submit all detection tasks
            futures.append(executor.submit(self._safe_scan, self.secret_detector.scan_file, relative_path, content, 'secret'))
            futures.append(executor.submit(self._safe_scan, self.pattern_detector.scan_file, relative_path, content, 'pattern'))
            
            # Submit dependency checking for specific files
            filename = os.path.basename(file_path).lower()
            if filename in ['requirements.txt', 'package.json', 'pipfile', 'composer.json', 'pom.xml', 'build.gradle']:
                futures.append(executor.submit(self._safe_scan, self.dependency_checker.scan_file, relative_path, content, 'dependency'))
            
            # Collect results as they complete
            for future in as_completed(futures):
                try:
                    findings = future.result(timeout=30)  # 30 second timeout per detector
                    all_findings.extend(findings)
                except Exception as e:
                    all_findings.append({
                        'type': 'error',
                        'severity': 'Low',
                        'description': f'Scanner timeout or error: {str(e)}',
                        'file': relative_path,
                        'line': 0,
                        'details': str(e)
                    })
        
        return all_findings
    
    def _safe_scan(self, scan_func, file_path, content, scan_type):
        """Safely execute scan function with error handling and timeout"""
        try:
            return scan_func(file_path, content)
        except Exception as e:
            return [{
                'type': 'error',
                'severity': 'Low',
                'description': f'{scan_type.title()} scan error: {str(e)}',
                'file': file_path,
                'line': 0,
                'details': str(e)
            }]
    
    def scan_project(self, scan_info, scan_id=None, filters=None):
        """Scan entire project with maximum parallel processing"""
        if scan_id:
            self.update_progress(scan_id, 30, 'initializing', {'message': 'Starting parallel scan...'})
        
        files_to_scan = scan_info['files']
        total_files = len(files_to_scan)
        
        if total_files == 0:
            if scan_id:
                self.update_progress(scan_id, 100, 'completed', {'message': 'No files to scan'})
            return {
                'findings': [],
                'summary': {
                    'total_files': 0,
                    'total_findings': 0,
                    'duplicates_removed': 0,
                    'risk_score': {'score': 0, 'level': 'Low'}
                }
            }
        
        all_findings = []
        completed_files = 0
        
        # Use maximum parallel processing with optimized batch size
        batch_size = min(50, max(10, total_files // 4))  # Dynamic batch size
        
        if scan_id:
            self.update_progress(scan_id, 35, 'scanning', {
                'message': f'Scanning {total_files} files with {self.max_workers} workers...',
                'batch_size': batch_size
            })
        
        # Process files in batches for better memory management
        for i in range(0, total_files, batch_size):
            batch_files = files_to_scan[i:i + batch_size]
            
            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                # Submit batch of file scan tasks
                future_to_file = {
                    executor.submit(self.scan_single_file, file_info): file_info 
                    for file_info in batch_files
                }
                
                # Process completed tasks with timeout
                for future in as_completed(future_to_file, timeout=300):  # 5 minute timeout
                    file_info = future_to_file[future]
                    completed_files += 1
                    
                    try:
                        findings = future.result(timeout=60)  # 1 minute per file
                        all_findings.extend(findings)
                    except Exception as e:
                        # Handle individual file scan errors
                        all_findings.append({
                            'type': 'error',
                            'severity': 'Low',
                            'description': f'Scan timeout for {file_info["relative_path"]}: {str(e)}',
                            'file': file_info['relative_path'],
                            'line': 0,
                            'details': str(e)
                        })
                    
                    # Update progress more frequently
                    if scan_id and completed_files % max(1, batch_size // 4) == 0:
                        progress = 35 + int((completed_files / total_files) * 50)  # 35-85%
                        self.update_progress(scan_id, progress, 'scanning', {
                            'message': f'Scanned {completed_files}/{total_files} files',
                            'current_file': file_info['relative_path'],
                            'batch_progress': f'Batch {i//batch_size + 1}/{(total_files + batch_size - 1)//batch_size}'
                        })
        
        # Remove duplicates
        if scan_id:
            self.update_progress(scan_id, 90, 'processing', {'message': 'Removing duplicates and processing results...'})
        
        unique_findings, duplicate_count = self.remove_duplicates(all_findings)
        
        # Apply filters if provided
        if filters:
            unique_findings = self.filter_findings(unique_findings, filters)
        
        # Final processing
        if scan_id:
            self.update_progress(scan_id, 95, 'analyzing', {'message': 'Calculating risk score...'})
        
        # Calculate risk score
        risk_score = self.risk_engine.calculate_risk_score(unique_findings, total_files)
        
        # Generate summary
        summary = self.generate_scan_summary(unique_findings, total_files, risk_score, duplicate_count)
        
        if scan_id:
            self.update_progress(scan_id, 100, 'completed', {
                'message': f'Scan completed! Found {len(unique_findings)} unique issues ({duplicate_count} duplicates removed)',
                'findings_count': len(unique_findings),
                'duplicates_removed': duplicate_count
            })
        
        return {
            'findings': unique_findings,
            'summary': summary,
            'risk_breakdown': self.risk_engine.generate_risk_breakdown(unique_findings),
            'recommendations': self.risk_engine.generate_recommendations(unique_findings, risk_score),
            'duplicates_removed': duplicate_count
        }
    
    def generate_scan_summary(self, findings, file_count, risk_score, duplicate_count=0):
        """Generate enhanced scan summary"""
        summary = {
            'total_files': file_count,
            'total_findings': len(findings),
            'duplicates_removed': duplicate_count,
            'risk_score': risk_score,
            'by_severity': {},
            'by_type': {},
            'critical_files': []
        }
        
        # Count by severity
        for finding in findings:
            severity = finding.get('severity', 'Low')
            summary['by_severity'][severity] = summary['by_severity'].get(severity, 0) + 1
        
        # Count by type
        for finding in findings:
            finding_type = finding.get('type', 'unknown')
            summary['by_type'][finding_type] = summary['by_type'].get(finding_type, 0) + 1
        
        # Identify critical files (files with multiple high/critical issues)
        file_issues = {}
        for finding in findings:
            file_path = finding.get('file', 'unknown')
            if file_path not in file_issues:
                file_issues[file_path] = {'total': 0, 'critical': 0, 'high': 0}
            
            file_issues[file_path]['total'] += 1
            if finding.get('severity') == 'Critical':
                file_issues[file_path]['critical'] += 1
            elif finding.get('severity') == 'High':
                file_issues[file_path]['high'] += 1
        
        # Sort files by risk (critical + high issues)
        critical_files = []
        for file_path, issues in file_issues.items():
            risk_count = issues['critical'] + issues['high']
            if risk_count > 0:
                critical_files.append({
                    'file': file_path,
                    'total_issues': issues['total'],
                    'critical_issues': issues['critical'],
                    'high_issues': issues['high'],
                    'risk_score': issues['critical'] * 10 + issues['high'] * 7
                })
        
        critical_files.sort(key=lambda x: x['risk_score'], reverse=True)
        summary['critical_files'] = critical_files[:10]  # Top 10 risky files
        
        return summary
    
    def quick_scan(self, file_content, file_path='temp_file', filters=None):
        """Quick scan for single file content with maximum speed optimization"""
        findings = []
        
        # Use maximum parallel processing for quick scan
        with ThreadPoolExecutor(max_workers=6) as executor:
            futures = []
            
            # Submit all detection tasks simultaneously
            futures.append(executor.submit(self._safe_scan, self.secret_detector.scan_file, file_path, file_content, 'secret'))
            futures.append(executor.submit(self._safe_scan, self.pattern_detector.scan_file, file_path, file_content, 'pattern'))
            
            # Check if it's a dependency file
            filename = os.path.basename(file_path).lower()
            if filename in ['requirements.txt', 'package.json', 'pipfile', 'composer.json', 'pom.xml', 'build.gradle', 'yarn.lock', 'package-lock.json']:
                futures.append(executor.submit(self._safe_scan, self.dependency_checker.scan_file, file_path, file_content, 'dependency'))
            
            # Collect results with timeout for speed
            for future in as_completed(futures, timeout=30):
                try:
                    findings.extend(future.result(timeout=10))  # 10 second timeout per detector
                except Exception as e:
                    findings.append({
                        'type': 'error',
                        'severity': 'Low',
                        'description': f'Quick scan error: {str(e)}',
                        'file': file_path,
                        'line': 0,
                        'details': str(e)
                    })
        
        # Remove duplicates
        unique_findings, duplicate_count = self.remove_duplicates(findings)
        
        # Apply filters if provided
        if filters:
            unique_findings = self.filter_findings(unique_findings, filters)
        
        # Calculate risk with optimized processing
        risk_score = self.risk_engine.calculate_risk_score(unique_findings, 1)
        
        return {
            'findings': unique_findings,
            'risk_score': risk_score,
            'total_findings': len(unique_findings),
            'duplicates_removed': duplicate_count,
            'scan_time': 'Quick scan completed'
        }
    
    def cleanup_scan(self, scan_id):
        """Clean up scan progress tracking"""
        with self.scan_lock:
            if scan_id in self.scan_progress:
                del self.scan_progress[scan_id]
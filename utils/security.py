import os
import re
from werkzeug.utils import secure_filename

class SecurityUtils:
    def __init__(self):
        self.allowed_extensions = {
            'zip', 'tar', 'gz', 'tgz', 'tar.gz',
            'py', 'js', 'ts', 'java', 'cpp', 'c', 'cs', 'php', 'rb', 'go', 'rs',
            'json', 'xml', 'yaml', 'yml', 'txt', 'md', 'properties', 'env',
            'html', 'css', 'jsx', 'tsx', 'vue', 'sql', 'sh', 'bat'
        }
        
        self.dangerous_patterns = [
            r'\.\./',           # Path traversal
            r'\.\.[\\\\]',      # Windows path traversal
            r'<script',         # Script injection
            r'javascript:',     # JavaScript protocol
            r'data:',          # Data URLs
            r'vbscript:',      # VBScript
            r'onload=',        # Event handlers
            r'onerror=',
            r'onclick=',
        ]
        
        # Compile patterns for performance
        self.compiled_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.dangerous_patterns]
    
    def is_allowed_file(self, filename):
        """Check if file extension is allowed"""
        if not filename:
            return False
        
        # Get file extension
        if '.' in filename:
            ext = filename.rsplit('.', 1)[1].lower()
            # Handle compound extensions like .tar.gz
            if filename.lower().endswith('.tar.gz'):
                return 'tar.gz' in self.allowed_extensions
            return ext in self.allowed_extensions
        
        return False
    
    def is_safe_filename(self, filename):
        """Check if filename is safe"""
        if not filename:
            return False
        
        # Use werkzeug's secure_filename
        safe_name = secure_filename(filename)
        if not safe_name or safe_name != filename:
            return False
        
        # Check for dangerous patterns
        for pattern in self.compiled_patterns:
            if pattern.search(filename):
                return False
        
        # Check length
        if len(filename) > 255:
            return False
        
        # Check for reserved names (Windows)
        reserved_names = {
            'CON', 'PRN', 'AUX', 'NUL',
            'COM1', 'COM2', 'COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8', 'COM9',
            'LPT1', 'LPT2', 'LPT3', 'LPT4', 'LPT5', 'LPT6', 'LPT7', 'LPT8', 'LPT9'
        }
        
        name_without_ext = filename.rsplit('.', 1)[0].upper()
        if name_without_ext in reserved_names:
            return False
        
        return True
    
    def sanitize_path(self, path):
        """Sanitize file path"""
        if not path:
            return None
        
        # Normalize path
        path = os.path.normpath(path)
        
        # Check for path traversal
        if '..' in path or path.startswith('/'):
            return None
        
        # Remove dangerous characters
        path = re.sub(r'[<>:"|?*]', '', path)
        
        return path
    
    def validate_content_type(self, content_type):
        """Validate content type"""
        allowed_types = {
            'application/zip',
            'application/x-zip-compressed',
            'application/gzip',
            'application/x-gzip',
            'application/x-tar',
            'application/x-compressed-tar',
            'text/plain',
            'text/x-python',
            'application/javascript',
            'application/json',
            'application/xml',
            'text/xml',
            'application/octet-stream'  # For generic binary files
        }
        
        return content_type in allowed_types
    
    def check_file_size(self, file_size, max_size=50*1024*1024):  # 50MB default
        """Check if file size is within limits"""
        return 0 < file_size <= max_size
    
    def sanitize_input(self, input_string, max_length=1000):
        """Sanitize user input"""
        if not input_string:
            return ''
        
        # Truncate if too long
        if len(input_string) > max_length:
            input_string = input_string[:max_length]
        
        # Remove dangerous patterns
        for pattern in self.compiled_patterns:
            input_string = pattern.sub('', input_string)
        
        # Remove control characters except newlines and tabs
        input_string = ''.join(char for char in input_string 
                              if ord(char) >= 32 or char in '\n\t')
        
        return input_string.strip()
    
    def validate_project_name(self, name):
        """Validate project name - FIXED REGEX"""
        if not name or len(name) < 1 or len(name) > 100:
            return False
        
        # Allow alphanumeric, spaces, hyphens, underscores
        if not re.match(r'^[a-zA-Z0-9\s\-_]+$', name):
            return False
        
        return True
    
    def validate_version_string(self, version):
        """Validate version string - FIXED REGEX"""
        if not version or len(version) > 50:
            return False
        
        # Allow semantic versioning pattern
        if re.match(r'^\d+\.\d+\.\d+(-[a-zA-Z0-9\-]+)?$', version):
            return True
        
        # Allow simple version patterns
        if re.match(r'^[a-zA-Z0-9\.\-_]+$', version):
            return True
        
        return False
    
    def generate_safe_filename(self, original_name, prefix='file'):
        """Generate safe filename from original"""
        if not original_name:
            return f"{prefix}.txt"
        
        # Get extension
        ext = ''
        if '.' in original_name:
            ext = '.' + original_name.rsplit('.', 1)[1].lower()
        
        # Create safe base name
        base_name = secure_filename(original_name.rsplit('.', 1)[0])
        if not base_name:
            base_name = prefix
        
        # Ensure extension is allowed
        if ext and not self.is_allowed_file(f"test{ext}"):
            ext = '.txt'
        
        return f"{base_name}{ext}"
    
    def check_archive_safety(self, archive_path):
        """Check if archive is safe to extract"""
        import zipfile
        import tarfile
        
        try:
            if archive_path.endswith('.zip'):
                with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                    for member in zip_ref.namelist():
                        # Check for path traversal
                        if '..' in member or member.startswith('/'):
                            return False, f"Unsafe path in archive: {member}"
                        
                        # Check filename safety
                        if not self.is_safe_filename(os.path.basename(member)):
                            return False, f"Unsafe filename in archive: {member}"
            
            elif archive_path.endswith(('.tar', '.tar.gz', '.tgz')):
                mode = 'r:gz' if archive_path.endswith(('.tar.gz', '.tgz')) else 'r'
                with tarfile.open(archive_path, mode) as tar_ref:
                    for member in tar_ref.getnames():
                        # Check for path traversal
                        if '..' in member or member.startswith('/'):
                            return False, f"Unsafe path in archive: {member}"
                        
                        # Check filename safety
                        if not self.is_safe_filename(os.path.basename(member)):
                            return False, f"Unsafe filename in archive: {member}"
            
            return True, "Archive is safe"
            
        except Exception as e:
            return False, f"Error checking archive: {str(e)}"
    
    def rate_limit_key(self, request):
        """Generate rate limiting key from request"""
        # Use IP address as key (in production, consider user ID)
        return request.remote_addr or 'unknown'
    
    def is_suspicious_content(self, content):
        """Check if content contains suspicious patterns"""
        if not content:
            return False
        
        # Check for extremely long lines (potential DoS)
        lines = content.split('\n')
        for line in lines:
            if len(line) > 10000:  # 10KB per line limit
                return True
        
        # Check for suspicious patterns
        suspicious_patterns = [
            r'eval\s*\(',
            r'exec\s*\(',
            r'__import__\s*\(',
            r'subprocess\.',
            r'os\.system',
            r'shell=True',
            r'<script[^>]*>.*?</script>',
        ]
        
        for pattern in suspicious_patterns:
            if re.search(pattern, content, re.IGNORECASE | re.DOTALL):
                return True
        
        return False
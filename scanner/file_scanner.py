import os
import zipfile
import tarfile
import tempfile
import shutil
from pathlib import Path

class FileScanner:
    def __init__(self):
        self.supported_extensions = {
            '.py', '.js', '.ts', '.java', '.cpp', '.c', '.cs', '.php', 
            '.rb', '.go', '.rs', '.swift', '.kt', '.scala', '.sh', '.bat',
            '.json', '.xml', '.yaml', '.yml', '.properties', '.env',
            '.sql', '.html', '.css', '.jsx', '.tsx', '.vue'
        }
        
        self.ignore_patterns = {
            '__pycache__', '.git', '.svn', 'node_modules', '.venv', 'venv',
            'build', 'dist', '.idea', '.vscode', '*.pyc', '*.class',
            '.DS_Store', 'Thumbs.db'
        }
    
    def extract_archive(self, file_path, extract_to):
        """Extract uploaded archive to temporary directory"""
        try:
            if file_path.endswith('.zip'):
                with zipfile.ZipFile(file_path, 'r') as zip_ref:
                    zip_ref.extractall(extract_to)
            elif file_path.endswith(('.tar.gz', '.tgz')):
                with tarfile.open(file_path, 'r:gz') as tar_ref:
                    tar_ref.extractall(extract_to)
            elif file_path.endswith('.tar'):
                with tarfile.open(file_path, 'r') as tar_ref:
                    tar_ref.extractall(extract_to)
            else:
                # Not an archive format - return False to indicate single file
                return False
            
            return True
        except Exception as e:
            print(f"Error extracting archive: {e}")
            return False
    
    def should_ignore(self, path):
        """Check if path should be ignored"""
        path_parts = Path(path).parts
        
        for part in path_parts:
            if part in self.ignore_patterns:
                return True
            
            # Check for pattern matches
            for pattern in self.ignore_patterns:
                if '*' in pattern:
                    if pattern.replace('*', '') in part:
                        return True
        
        return False
    
    def scan_directory(self, directory_path):
        """Scan directory and return list of files to analyze"""
        files_to_scan = []
        
        for root, dirs, files in os.walk(directory_path):
            # Filter out ignored directories
            dirs[:] = [d for d in dirs if not self.should_ignore(os.path.join(root, d))]
            
            for file in files:
                file_path = os.path.join(root, file)
                
                if self.should_ignore(file_path):
                    continue
                
                file_ext = Path(file).suffix.lower()
                if file_ext in self.supported_extensions or file in ['Dockerfile', 'Makefile']:
                    relative_path = os.path.relpath(file_path, directory_path)
                    files_to_scan.append({
                        'path': file_path,
                        'relative_path': relative_path,
                        'extension': file_ext,
                        'size': os.path.getsize(file_path)
                    })
        
        return files_to_scan
    
    def read_file_content(self, file_path, max_size=1024*1024):  # 1MB limit
        """Safely read file content"""
        try:
            file_size = os.path.getsize(file_path)
            if file_size > max_size:
                return None, f"File too large: {file_size} bytes"
            
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                return content, None
        except Exception as e:
            return None, f"Error reading file: {str(e)}"
    
    def get_file_info(self, file_path):
        """Get detailed file information"""
        try:
            stat = os.stat(file_path)
            return {
                'size': stat.st_size,
                'modified': stat.st_mtime,
                'permissions': oct(stat.st_mode)[-3:],
                'extension': Path(file_path).suffix.lower()
            }
        except Exception as e:
            return {'error': str(e)}
    
    def process_upload(self, uploaded_file, project_name):
        """Process uploaded project file with better error handling"""
        # Create temporary directory for extraction
        temp_dir = tempfile.mkdtemp(prefix=f"scan_{project_name}_")
        
        try:
            # Handle different file input types
            if isinstance(uploaded_file, str):
                # This is a file path string
                upload_path = uploaded_file
                filename = os.path.basename(upload_path)
            elif hasattr(uploaded_file, 'save'):
                # This is a werkzeug FileStorage object
                filename = uploaded_file.filename
                upload_path = os.path.join(temp_dir, filename)
                uploaded_file.save(upload_path)
            elif hasattr(uploaded_file, 'file_path'):
                # This is our mock file object
                upload_path = uploaded_file.file_path
                filename = uploaded_file.filename
            else:
                raise ValueError(f"Unsupported file type: {type(uploaded_file)}")
            
            print(f"Processing upload: {filename} at {upload_path}")
            
            # Check if it's an archive format first
            is_archive = filename.endswith(('.zip', '.tar.gz', '.tgz', '.tar'))
            
            if is_archive:
                # Extract archive
                extract_dir = os.path.join(temp_dir, 'extracted')
                os.makedirs(extract_dir, exist_ok=True)
                
                if self.extract_archive(upload_path, extract_dir):
                    scan_dir = extract_dir
                    print(f"Successfully extracted archive to {extract_dir}")
                else:
                    raise Exception(f"Failed to extract archive: {filename}")
            else:
                # Single file - copy to scan directory
                scan_dir = temp_dir
                if upload_path != temp_dir and not upload_path.startswith(temp_dir):
                    import shutil
                    target_path = os.path.join(scan_dir, filename)
                    shutil.copy2(upload_path, target_path)
                    print(f"Copied single file {filename} to scan directory")
            
            # Scan the directory
            files_to_scan = self.scan_directory(scan_dir)
            print(f"Found {len(files_to_scan)} files to scan")
            
            return {
                'temp_dir': temp_dir,
                'scan_dir': scan_dir,
                'files': files_to_scan,
                'total_files': len(files_to_scan)
            }
            
        except Exception as e:
            # Clean up on error
            print(f"Error in process_upload: {str(e)}")
            shutil.rmtree(temp_dir, ignore_errors=True)
            raise Exception(f"Failed to process upload: {str(e)}")
    
    def cleanup_temp_dir(self, temp_dir):
        """Clean up temporary directory"""
        try:
            shutil.rmtree(temp_dir, ignore_errors=True)
        except Exception as e:
            print(f"Warning: Could not clean up temp directory {temp_dir}: {e}")
"""
Helper utilities for common operations
"""
import os
import json
import hashlib
from datetime import datetime
from typing import Dict, List, Any, Optional

class FileUtils:
    """File operation utilities"""
    
    @staticmethod
    def ensure_directory(path: str) -> None:
        """Ensure directory exists"""
        os.makedirs(path, exist_ok=True)
    
    @staticmethod
    def safe_file_read(file_path: str, encoding: str = 'utf-8') -> tuple[str, Optional[str]]:
        """Safely read file content with error handling"""
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read(), None
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    return f.read(), None
            except Exception as e:
                return '', f"Encoding error: {str(e)}"
        except Exception as e:
            return '', f"Read error: {str(e)}"
    
    @staticmethod
    def get_file_hash(file_path: str) -> str:
        """Get SHA256 hash of file"""
        hash_sha256 = hashlib.sha256()
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_sha256.update(chunk)
            return hash_sha256.hexdigest()
        except Exception:
            return ""
    
    @staticmethod
    def get_file_size_mb(file_path: str) -> float:
        """Get file size in MB"""
        try:
            size_bytes = os.path.getsize(file_path)
            return size_bytes / (1024 * 1024)
        except Exception:
            return 0.0

class DataUtils:
    """Data processing utilities"""
    
    @staticmethod
    def safe_json_loads(json_str: str, default: Any = None) -> Any:
        """Safely parse JSON with fallback"""
        try:
            return json.loads(json_str)
        except (json.JSONDecodeError, TypeError):
            return default
    
    @staticmethod
    def safe_json_dumps(data: Any, default: str = '{}') -> str:
        """Safely serialize to JSON with fallback"""
        try:
            return json.dumps(data, indent=2, default=str)
        except (TypeError, ValueError):
            return default
    
    @staticmethod
    def sanitize_numeric(value: Any, default: float = 0.0) -> float:
        """Sanitize numeric value, handle NaN/null"""
        try:
            if value is None:
                return default
            
            num_val = float(value)
            
            # Check for NaN or infinity
            if not (num_val == num_val) or num_val == float('inf') or num_val == float('-inf'):
                return default
            
            return num_val
        except (ValueError, TypeError):
            return default
    
    @staticmethod
    def merge_dicts(dict1: Dict, dict2: Dict) -> Dict:
        """Safely merge two dictionaries"""
        result = dict1.copy()
        result.update(dict2)
        return result
    
    @staticmethod
    def filter_dict_keys(data: Dict, allowed_keys: List[str]) -> Dict:
        """Filter dictionary to only include allowed keys"""
        return {k: v for k, v in data.items() if k in allowed_keys}

class DateUtils:
    """Date and time utilities"""
    
    @staticmethod
    def format_datetime(dt: datetime, format_str: str = '%Y-%m-%d %H:%M:%S') -> str:
        """Format datetime to string"""
        try:
            return dt.strftime(format_str)
        except Exception:
            return 'Unknown'
    
    @staticmethod
    def parse_datetime(date_str: str, format_str: str = '%Y-%m-%d %H:%M:%S') -> Optional[datetime]:
        """Parse datetime from string"""
        try:
            return datetime.strptime(date_str, format_str)
        except Exception:
            return None
    
    @staticmethod
    def get_timestamp() -> str:
        """Get current timestamp string"""
        return datetime.now().strftime('%Y%m%d_%H%M%S')
    
    @staticmethod
    def time_ago(dt: datetime) -> str:
        """Get human-readable time ago string"""
        try:
            now = datetime.now()
            diff = now - dt
            
            if diff.days > 0:
                return f"{diff.days} day{'s' if diff.days != 1 else ''} ago"
            elif diff.seconds > 3600:
                hours = diff.seconds // 3600
                return f"{hours} hour{'s' if hours != 1 else ''} ago"
            elif diff.seconds > 60:
                minutes = diff.seconds // 60
                return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
            else:
                return "Just now"
        except Exception:
            return "Unknown"

class ValidationUtils:
    """Validation utilities"""
    
    @staticmethod
    def is_valid_email(email: str) -> bool:
        """Basic email validation"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def is_valid_url(url: str) -> bool:
        """Basic URL validation"""
        import re
        pattern = r'^https?://[^\s/$.?#].[^\s]*$'
        return bool(re.match(pattern, url))
    
    @staticmethod
    def is_valid_filename(filename: str) -> bool:
        """Validate filename for security"""
        import re
        # Allow alphanumeric, spaces, hyphens, underscores, dots
        pattern = r'^[a-zA-Z0-9\s\-_.]+$'
        return bool(re.match(pattern, filename)) and '..' not in filename
    
    @staticmethod
    def is_valid_project_name(name: str) -> bool:
        """Validate project name"""
        import re
        # Allow alphanumeric, spaces, hyphens, underscores
        pattern = r'^[a-zA-Z0-9\s\-_]+$'
        return bool(re.match(pattern, name)) and 3 <= len(name) <= 100
    
    @staticmethod
    def validate_range(value: Any, min_val: float, max_val: float) -> bool:
        """Validate numeric value is within range"""
        try:
            num_val = float(value)
            return min_val <= num_val <= max_val
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def validate_length(text: str, min_len: int = 0, max_len: int = 1000) -> bool:
        """Validate text length"""
        if not isinstance(text, str):
            return False
        return min_len <= len(text) <= max_len
    
    @staticmethod
    def validate_version(version: str) -> bool:
        """Validate version string (semantic versioning)"""
        import re
        # Basic semantic versioning pattern
        pattern = r'^(\d+)\.(\d+)\.(\d+)(-[a-zA-Z0-9\-]+)?(\+[a-zA-Z0-9\-]+)?$'
        return bool(re.match(pattern, version))

class FormatUtils:
    """Formatting utilities"""
    
    @staticmethod
    def format_file_size(size_bytes: int) -> str:
        """Format file size in human-readable format"""
        try:
            for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
                if size_bytes < 1024.0:
                    return f"{size_bytes:.1f} {unit}"
                size_bytes /= 1024.0
            return f"{size_bytes:.1f} PB"
        except Exception:
            return "Unknown"
    
    @staticmethod
    def format_number(number: float, decimals: int = 2) -> str:
        """Format number with proper decimal places"""
        try:
            return f"{number:.{decimals}f}"
        except Exception:
            return "0.00"
    
    @staticmethod
    def format_percentage(value: float, total: float) -> str:
        """Format percentage with proper handling of zero division"""
        try:
            if total == 0:
                return "0%"
            percentage = (value / total) * 100
            return f"{percentage:.1f}%"
        except Exception:
            return "0%"
    
    @staticmethod
    def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
        """Truncate text with ellipsis"""
        if not isinstance(text, str):
            return ""
        
        if len(text) <= max_length:
            return text
        
        return text[:max_length - len(suffix)] + suffix

class CacheUtils:
    """Simple caching utilities"""
    
    def __init__(self):
        self._cache = {}
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get value from cache"""
        return self._cache.get(key, default)
    
    def set(self, key: str, value: Any, ttl: int = 300) -> None:
        """Set value in cache with TTL (seconds)"""
        import time
        self._cache[key] = {
            'value': value,
            'expires': time.time() + ttl
        }
    
    def is_expired(self, key: str) -> bool:
        """Check if cache entry is expired"""
        import time
        if key not in self._cache:
            return True
        
        return time.time() > self._cache[key]['expires']
    
    def clear_expired(self) -> None:
        """Clear expired cache entries"""
        import time
        current_time = time.time()
        expired_keys = [
            key for key, data in self._cache.items()
            if current_time > data['expires']
        ]
        
        for key in expired_keys:
            del self._cache[key]
    
    def clear(self) -> None:
        """Clear all cache entries"""
        self._cache.clear()

# Global cache instance
cache = CacheUtils()
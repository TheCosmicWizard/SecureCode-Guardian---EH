#!/usr/bin/env python3
"""
SecureCode Guardian - Installation Verification
"""
import sys
import os

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python 3.8+ required. Current version: {version.major}.{version.minor}")
        return False
    print(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")
    return True

def check_dependencies():
    """Check required dependencies"""
    required_packages = [
        'flask',
        'flask_cors',
        'werkzeug',
        'requests',
        'reportlab'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} installed")
        except ImportError:
            missing.append(package)
            print(f"❌ {package} missing")
    
    return len(missing) == 0, missing

def check_directories():
    """Check required directories"""
    required_dirs = ['uploads', 'reports', 'database']
    
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"✅ {directory}/ directory exists")
        else:
            os.makedirs(directory, exist_ok=True)
            print(f"✅ {directory}/ directory created")
    
    return True

def check_imports():
    """Check application imports"""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        
        from database.db_manager import DatabaseManager
        from scanner.scanner_engine import ScannerEngine
        from backend.services.report_service import ReportService
        from backend.utils.security import SecurityUtils
        
        print("✅ All application modules can be imported")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def main():
    print("🛡️  SecureCode Guardian - Installation Verification")
    print("=" * 60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", lambda: check_dependencies()[0]),
        ("Directories", check_directories),
        ("Application Imports", check_imports)
    ]
    
    passed = 0
    total = len(checks)
    
    for check_name, check_func in checks:
        print(f"\n📋 Checking {check_name}...")
        if check_func():
            passed += 1
            print(f"✅ {check_name} - PASSED")
        else:
            print(f"❌ {check_name} - FAILED")
    
    print("\n" + "=" * 60)
    print(f"📊 Verification Results: {passed}/{total} checks passed")
    
    if passed == total:
        print("🎉 Installation verified! SecureCode Guardian is ready to run.")
        print("🚀 Start the application with: python start.py")
        return 0
    else:
        print("⚠️  Installation issues detected.")
        
        # Check dependencies specifically
        deps_ok, missing = check_dependencies()
        if not deps_ok:
            print(f"\n💡 Install missing dependencies:")
            print(f"   pip install {' '.join(missing)}")
            print("   Or run: pip install -r requirements.txt")
        
        return 1

if __name__ == "__main__":
    sys.exit(main())
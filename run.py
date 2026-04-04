#!/usr/bin/env python3
"""
SecureCode Guardian - Production Runner
"""
import os
import sys

def main():
    """Main application entry point"""
    print("🛡️  SecureCode Guardian")
    print("=" * 50)
    print("🚀 Starting DevSecOps Security Scanner...")
    print("📊 Dashboard: http://localhost:5000")
    print("🔍 Ready to secure your code!")
    print("=" * 50)
    
    # Set environment
    os.environ.setdefault('FLASK_ENV', 'production')
    
    try:
        from backend.app import app
        
        app.run(
            host='0.0.0.0',
            port=int(os.environ.get('PORT', 5000)),
            debug=os.environ.get('FLASK_ENV') == 'development',
            threaded=True
        )
    except KeyboardInterrupt:
        print("\n👋 SecureCode Guardian stopped. Stay secure!")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
#!/usr/bin/env python3
"""
SecureCode Guardian - Main Application Entry Point
Production-ready Flask application with clean architecture
"""
import os
import sys
from flask import Flask
from flask_cors import CORS

def create_app():
    """Application factory pattern for Flask app creation"""
    app = Flask(__name__, 
                template_folder='frontend/templates',
                static_folder='frontend/static')
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['MAX_CONTENT_LENGTH'] = int(os.environ.get('MAX_FILE_SIZE', 50 * 1024 * 1024))  # Default 50MB
    app.config['UPLOAD_FOLDER'] = os.environ.get('UPLOAD_FOLDER', 'uploads')
    app.config['REPORTS_FOLDER'] = os.environ.get('REPORTS_FOLDER', 'reports')
    app.config['DATABASE_PATH'] = os.environ.get('DATABASE_PATH', 'database/securecode.db')
    
    # Scan configuration
    app.config['QUICK_SCAN_MAX_SIZE'] = int(os.environ.get('QUICK_SCAN_MAX_SIZE', 1024 * 1024))  # 1MB
    app.config['PROJECT_SCAN_MAX_SIZE'] = int(os.environ.get('PROJECT_SCAN_MAX_SIZE', 100 * 1024 * 1024))  # 100MB
    app.config['SCAN_TIMEOUT'] = int(os.environ.get('SCAN_TIMEOUT', 30))  # 30 seconds
    
    # Enable CORS
    CORS(app)
    
    # Ensure required directories exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['REPORTS_FOLDER'], exist_ok=True)
    
    # Register blueprints
    try:
        from routes.dashboard_routes import dashboard_bp
        from routes.project_routes import project_bp
        from routes.scan_routes import scan_bp
        from routes.report_routes import report_bp
        
        app.register_blueprint(dashboard_bp)
        app.register_blueprint(project_bp, url_prefix='/api/projects')
        app.register_blueprint(scan_bp, url_prefix='/api/scan')
        app.register_blueprint(report_bp, url_prefix='/api/reports')
        
        # Add alias route for frontend compatibility
        @app.route('/api/quick-scan', methods=['POST'])
        def quick_scan_alias():
            """Alias route for frontend compatibility"""
            from routes.dashboard_routes import quick_scan_api
            return quick_scan_api()
        
        print("✅ All blueprints registered successfully")
    except ImportError as e:
        print(f"❌ Blueprint import error: {e}")
        sys.exit(1)
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return {'error': 'Resource not found'}, 404
    
    @app.errorhandler(500)
    def server_error(error):
        return {'error': 'Internal server error'}, 500
    
    return app

def main():
    """Main application entry point"""
    print("🛡️  SecureCode Guardian")
    print("=" * 50)
    print("🚀 Starting DevSecOps Security Scanner...")
    print("📊 Dashboard: http://localhost:5000")
    print("🔍 Ready to secure your code!")
    print("=" * 50)
    
    app = create_app()
    
    try:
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
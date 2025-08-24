#!/usr/bin/env python3
"""
Simple startup script for the GitLab MCP Code Reviewer Web App
"""

import os
import sys
import subprocess
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def check_requirements():
    """Check if required packages are installed"""
    try:
        import flask
        import markdown
        import dotenv
    except ImportError as e:
        print(f"❌ Missing required package: {e}")
        print("Please install requirements first:")
        print("pip install -r requirements.txt")
        return False
    return True

def check_configuration():
    """Check if basic configuration is available"""
    warnings = []
    
    if not os.getenv('GITLAB_TOKEN'):
        warnings.append("GITLAB_TOKEN environment variable not set")
    
    if not os.getenv('LLM_API_KEY'):
        warnings.append("LLM_API_KEY environment variable not set")
    
    if warnings:
        print("⚠️  Configuration warnings:")
        for warning in warnings:
            print(f"   • {warning}")
        print("\nYou can configure these in multiple ways:")
        print("1. Create a .env file (recommended):")
        print("   cp env.example .env")
        print("   # Edit .env with your values")
        print("2. Set environment variables:")
        print("   export GITLAB_TOKEN='your-token'")
        print("   export LLM_API_KEY='your-key'")
        print("3. Use the web interface Settings page")
        print()
    
    return True

def main():
    """Main function to start the web app"""
    print("🚀 GitLab MCP Code Reviewer Web App")
    print("=" * 40)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Check configuration
    check_configuration()
    
    # Set default environment variables
    os.environ.setdefault('FLASK_APP', 'web_app.py')
    os.environ.setdefault('FLASK_ENV', 'production')
    os.environ.setdefault('FLASK_PORT', '3000')  # Changed from 5000 to avoid macOS AirPlay conflict
    
    # Get configuration
    port = os.getenv('FLASK_PORT', '3000')
    debug = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'
    
    print(f"Starting web app on port {port}")
    print(f"Debug mode: {'enabled' if debug else 'disabled'}")
    print(f"Open your browser to: http://localhost:{port}")
    print()
    
    try:
        # Import and run the Flask app
        from web_app import app
        app.run(host='0.0.0.0', port=int(port), debug=debug)
    except KeyboardInterrupt:
        print("\n👋 Web app stopped by user")
    except Exception as e:
        print(f"❌ Failed to start web app: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main() 
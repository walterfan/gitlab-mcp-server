#!/usr/bin/env python3
"""
Setup script for GitLab MCP Python Client
"""

import os
import sys
import subprocess
from pathlib import Path

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking requirements...")
    
    # Check Python version
    if sys.version_info < (3.7, 0):
        print("❌ Python 3.7 or higher is required")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}")
    
    # Check required environment variables
    required_vars = ["GITLAB_TOKEN", "LLM_API_KEY"]
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("\n📝 Please set the following environment variables:")
        print("   export GITLAB_TOKEN='your-gitlab-personal-access-token'")
        print("   export LLM_API_KEY='your-llm-api-key'")
        print("   export GITLAB_MCP_SERVER_URL='http://localhost:8080'  # Optional")
        print("   export GITLAB_BASE_URL='https://gitlab.example.com'   # Optional")
        return False
    
    print("✅ Environment variables configured")
    return True

def install_dependencies():
    """Install Python dependencies"""
    print("\n📦 Installing dependencies...")
    
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def check_server_connection():
    """Check if GitLab MCP server is reachable"""
    print("\n🔗 Checking GitLab MCP server connection...")
    
    try:
        import httpx
        server_url = os.getenv("GITLAB_MCP_SERVER_URL", "http://localhost:8080")
        with httpx.Client() as client:
            response = client.get(f"{server_url}/health", timeout=5)
            
            if response.status_code == 200:
                print("✅ GitLab MCP server is running")
                return True
            else:
                print(f"❌ GitLab MCP server returned status {response.status_code}")
                return False
    except Exception as e:
        print(f"❌ Cannot connect to GitLab MCP server: {e}")
        print("\n💡 Make sure the GitLab MCP server is running:")
        print("   cd .. && ./gitlab-mcp-server")
        return False

def run_test():
    """Run a simple test"""
    print("\n🧪 Running connection test...")
    
    try:
        from mcp_client import GitLabMCPClient
        
        server_url = os.getenv("GITLAB_MCP_SERVER_URL", "http://localhost:8080")
        gitlab_token = os.getenv("GITLAB_TOKEN")
        
        client = GitLabMCPClient(server_url, gitlab_token)
        
        # Test health check
        if not client.health_check():
            print("❌ Health check failed")
            return False
        
        # Test initialization
        client.initialize()
        
        # Test list tools
        tools = client.list_tools()
        print(f"✅ Connected successfully! Found {len(tools)} tools")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def show_usage():
    """Show usage examples"""
    print("\n🚀 Setup complete! Here are some usage examples:")
    print("\n1. Review a single file:")
    print("   python code_reviewer.py --project-id 'your-group/your-project' --file 'src/main.py'")
    
    print("\n2. Review a merge request:")
    print("   python code_reviewer.py --project-id 'your-group/your-project' --merge-request 123")
    
    print("\n3. Security review:")
    print("   python code_reviewer.py --project-id 'your-group/your-project' --file 'src/auth.py' --review-type security")
    
    print("\n4. Run examples:")
    print("   python examples/review_merge_request.py")
    print("   python examples/review_files.py --example single")
    
    print("\n📚 For more information, see README.md")

def main():
    """Main setup function"""
    print("🔧 GitLab MCP Python Client Setup")
    print("=" * 40)
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Setup failed - please fix the issues above")
        return False
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Setup failed - could not install dependencies")
        return False
    
    # Check server connection
    if not check_server_connection():
        print("\n⚠️  Warning: GitLab MCP server is not accessible")
        print("   You can continue with setup, but make sure to start the server before using the client")
    
    # Run test
    if os.getenv("GITLAB_TOKEN") and os.getenv("LLM_API_KEY"):
        if check_server_connection():
            if not run_test():
                print("\n⚠️  Warning: Connection test failed")
    
    show_usage()
    
    print("\n✅ Setup complete!")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 
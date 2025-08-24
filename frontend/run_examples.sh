#!/bin/bash

# GitLab MCP Python Client - Example Runner
# This script helps you run the Python client examples with proper setup

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_header() {
    echo -e "\n${BLUE}🚀 $1${NC}"
    echo "=========================================="
}

# Function to check if environment variables are set
check_env_vars() {
    print_header "Checking Environment Variables"
    
    local missing_vars=()
    
    if [[ -z "$GITLAB_TOKEN" ]]; then
        missing_vars+=("GITLAB_TOKEN")
    fi
    
    if [[ -z "$LLM_API_KEY" ]]; then
        missing_vars+=("LLM_API_KEY")
    fi
    
    if [[ ${#missing_vars[@]} -gt 0 ]]; then
        print_error "Missing required environment variables: ${missing_vars[*]}"
        echo
        echo "Please set the following environment variables:"
        echo "  export GITLAB_TOKEN='your-gitlab-personal-access-token'"
        echo "  export LLM_API_KEY='your-llm-api-key'"
        echo "  export GITLAB_MCP_SERVER_URL='http://localhost:8080'  # Optional"
        echo "  export GITLAB_BASE_URL='https://gitlab.example.com'   # Optional"
        echo
        echo "You can also create a .env file:"
        echo "  GITLAB_TOKEN=your-gitlab-personal-access-token"
        echo "  LLM_API_KEY=your-llm-api-key"
        echo "  GITLAB_MCP_SERVER_URL=http://localhost:8080"
        echo "  GITLAB_BASE_URL=https://gitlab.example.com"
        exit 1
    fi
    
    print_status "Environment variables configured"
}

# Function to load .env file if it exists
load_env_file() {
    if [[ -f ".env" ]]; then
        print_info "Loading .env file"
        export $(cat .env | xargs)
    fi
}

# Function to check if GitLab MCP server is running
check_server() {
    print_header "Checking GitLab MCP Server"
    
    local server_url="${GITLAB_MCP_SERVER_URL:-http://localhost:8080}"
    
    if curl -s -f "$server_url/health" > /dev/null 2>&1; then
        print_status "GitLab MCP server is running at $server_url"
    else
        print_error "GitLab MCP server is not accessible at $server_url"
        print_info "Make sure the GitLab MCP server is running:"
        echo "  cd .. && ./gitlab-mcp-server"
        exit 1
    fi
}

# Function to install dependencies
install_deps() {
    print_header "Installing Dependencies"
    
    if [[ -f "requirements.txt" ]]; then
        python3 -m pip install -r requirements.txt
        print_status "Dependencies installed"
    else
        print_error "requirements.txt not found"
        exit 1
    fi
}

# Function to run setup
run_setup() {
    print_header "Running Setup"
    
    if [[ -f "setup.py" ]]; then
        python3 setup.py
    else
        print_warning "setup.py not found, skipping setup"
    fi
}

# Function to show available examples
show_examples() {
    print_header "Available Examples"
    
    echo "1. review_merge_request.py - Review GitLab merge requests"
    echo "2. review_files.py - Review individual files"
    echo "3. code_reviewer.py - Command-line code reviewer"
    echo
}

# Function to run merge request example
run_merge_request_example() {
    print_header "Running Merge Request Review Example"
    
    if [[ -f "examples/review_merge_request.py" ]]; then
        python3 examples/review_merge_request.py
    else
        print_error "examples/review_merge_request.py not found"
        exit 1
    fi
}

# Function to run file review example
run_file_review_example() {
    print_header "Running File Review Example"
    
    local example_type="${1:-single}"
    
    if [[ -f "examples/review_files.py" ]]; then
        python3 examples/review_files.py --example "$example_type"
    else
        print_error "examples/review_files.py not found"
        exit 1
    fi
}

# Function to run code reviewer CLI
run_code_reviewer() {
    print_header "Running Code Reviewer CLI"
    
    if [[ -f "code_reviewer.py" ]]; then
        python3 code_reviewer.py "$@"
    else
        print_error "code_reviewer.py not found"
        exit 1
    fi
}

# Function to show usage
show_usage() {
    echo "GitLab MCP Python Client - Example Runner"
    echo "Usage: $0 [COMMAND] [OPTIONS]"
    echo
    echo "Commands:"
    echo "  setup                    Run setup and check dependencies"
    echo "  examples                 Show available examples"
    echo "  merge-request            Run merge request review example"
    echo "  file-review [TYPE]       Run file review example (single, performance, multiple, project)"
    echo "  code-reviewer [OPTIONS]  Run code reviewer CLI with options"
    echo "  test                     Run connection test"
    echo
    echo "Environment Variables:"
    echo "  GITLAB_TOKEN             GitLab personal access token (required)"
    echo "  LLM_API_KEY              LLM API key (required)"
    echo "  GITLAB_MCP_SERVER_URL    GitLab MCP server URL (default: http://localhost:8080)"
    echo "  GITLAB_BASE_URL          GitLab base URL for custom instances (optional)"
    echo
    echo "Examples:"
    echo "  $0 setup                                    # Run setup"
    echo "  $0 merge-request                            # Review merge request"
    echo "  $0 file-review single                       # Review single file"
    echo "  $0 file-review performance                  # Performance review"
    echo "  $0 code-reviewer --project-id group/project --file src/main.py"
    echo
}

# Function to run connection test
run_test() {
    print_header "Running Connection Test"
    
    python3 -c "
import sys
sys.path.insert(0, '.')
from mcp_client import GitLabMCPClient
import os

server_url = os.getenv('GITLAB_MCP_SERVER_URL', 'http://localhost:8080')
gitlab_token = os.getenv('GITLAB_TOKEN')

print(f'Testing connection to {server_url}...')
client = GitLabMCPClient(server_url, gitlab_token)

if client.health_check():
    print('✅ Health check passed')
else:
    print('❌ Health check failed')
    sys.exit(1)

client.initialize()
tools = client.list_tools()
print(f'✅ Found {len(tools)} tools')

print('✅ Connection test successful!')
"
}

# Main script logic
main() {
    # Load environment file if it exists
    load_env_file
    
    # Check command line arguments
    case "${1:-}" in
        "setup")
            check_env_vars
            install_deps
            run_setup
            ;;
        "examples")
            show_examples
            ;;
        "merge-request")
            check_env_vars
            check_server
            run_merge_request_example
            ;;
        "file-review")
            check_env_vars
            check_server
            run_file_review_example "${2:-single}"
            ;;
        "code-reviewer")
            check_env_vars
            check_server
            shift
            run_code_reviewer "$@"
            ;;
        "test")
            check_env_vars
            check_server
            run_test
            ;;
        "help"|"-h"|"--help")
            show_usage
            ;;
        "")
            show_usage
            ;;
        *)
            print_error "Unknown command: $1"
            show_usage
            exit 1
            ;;
    esac
}

# Run main function
main "$@" 
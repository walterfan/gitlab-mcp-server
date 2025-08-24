# GitLab MCP Python Client

A Python client for the GitLab MCP Server that integrates with DeepSeek API for AI-powered code reviews.

## Features

- **🔌 MCP Protocol Support**: Full support for Model Context Protocol 2024-11-05
- **🤖 AI Code Reviews**: Powered by DeepSeek's advanced language models
- **🌐 Multi-Instance Support**: Work with multiple GitLab instances
- **📊 Multiple Review Types**: Security, performance, best practices, bug detection
- **📋 Flexible Output**: Markdown, JSON, and text formats
- **🔄 Comprehensive Coverage**: Review files, merge requests, commits, and entire projects

## Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Configure environment variables:**
```bash
# Option 1: Using .env file (recommended)
cp env.example .env
# Edit .env with your values

# Option 2: Set environment variables directly
export GITLAB_TOKEN="your-gitlab-personal-access-token"
export LLM_API_KEY="your-llm-api-key"
export GITLAB_MCP_SERVER_URL="http://localhost:8080"  # Optional, defaults to localhost:8080
export GITLAB_BASE_URL="https://gitlab.example.com"   # Optional, for custom GitLab instances

# SSL Configuration (for self-signed certificates)
export VERIFY_SSL="false"                             # Disable SSL verification (development only)
export CA_CERT_FILE="/path/to/ca-certificates.pem"    # Custom CA certificate file
```

3. **Ensure GitLab MCP Server is running:**
```bash
# In the main project directory
./gitlab-mcp-server
```

## Quick Start

### Web Application (Recommended)

The easiest way to use the GitLab MCP Code Reviewer is through the web interface:

```bash
# Install dependencies
pip install -r requirements.txt

# Configure using .env file (recommended)
cp env.example .env
# Edit .env with your GitLab token and LLM API key

# Start the web app
python run_web_app.py

# Open your browser to http://localhost:3000
```

The web app provides:
- **User-friendly interface** - No command-line knowledge required
- **Multiple review types** - File, Merge Request, and Project reviews
- **Real-time progress** - Live updates during review processing
- **Configuration management** - Easy setup of API keys and settings
- **Multi-instance support** - Support for multiple GitLab instances

For detailed web app documentation, see [WEB_APP_README.md](WEB_APP_README.md).

### Command Line Usage

```bash
# Review a single file
python code_reviewer.py \
  --gitlab-token $GITLAB_TOKEN \
  --deepseek-api-key $DEEPSEEK_API_KEY \
  --project-id "your-group/your-project" \
  --file "src/main.py"

# Review a merge request
python code_reviewer.py \
  --gitlab-token $GITLAB_TOKEN \
  --deepseek-api-key $DEEPSEEK_API_KEY \
  --project-id "your-group/your-project" \
  --merge-request 123

# Review for security issues
python code_reviewer.py \
  --gitlab-token $GITLAB_TOKEN \
  --deepseek-api-key $DEEPSEEK_API_KEY \
  --project-id "your-group/your-project" \
  --file "src/auth.py" \
  --review-type security

# Review project files
python code_reviewer.py \
  --gitlab-token $GITLAB_TOKEN \
  --deepseek-api-key $DEEPSEEK_API_KEY \
  --project-id "your-group/your-project" \
  --project \
  --file-patterns ".py" ".js"
```

### Python API Usage

```python
from code_reviewer import GitLabCodeReviewer, CodeReviewConfig, ReviewType

# Configuration
config = CodeReviewConfig(
    gitlab_mcp_server_url="http://localhost:8080",
    gitlab_token="your-gitlab-token",
    deepseek_api_key="your-deepseek-api-key",
    gitlab_base_url="https://gitlab.example.com",  # Optional
    default_review_type=ReviewType.GENERAL,
    output_format="markdown"
)

# Create reviewer
reviewer = GitLabCodeReviewer(config)

# Review a file
review = reviewer.review_file(
    project_id="your-group/your-project",
    file_path="src/main.py",
    review_type=ReviewType.SECURITY
)

print(f"Severity: {review.severity}")
print(f"Review: {review.review}")
print(f"Suggestions: {review.suggestions}")

# Review a merge request
reviews = reviewer.review_merge_request(
    project_id="your-group/your-project",
    merge_request_iid=123
)

# Format output
output = reviewer.format_review_output(reviews)
print(output)
```

## SSL Certificate Issues

If you encounter SSL certificate verification errors like:
```
SSLError(SSLCertVerificationError(1, '[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: self-signed certificate in certificate chain (_ssl.c:1028)'))
```

### Solution Options (Ranked by Security)

#### **1. 🥇 System-Level Certificate Installation (Most Secure)**

**Extract Certificate:**
```bash
# Extract certificate from your LLM API endpoint
echo | openssl s_client -connect api.deepseek.com:443 -servername api.deepseek.com 2>/dev/null | openssl x509 -outform PEM > llm-ca.crt
```

**macOS Installation:**
```bash
# Import to system keychain
sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain llm-ca.crt
```

**Ubuntu/Linux Installation:**
```bash
# Install to system certificate store
sudo cp llm-ca.crt /usr/local/share/ca-certificates/llm-ca.crt
sudo update-ca-certificates
```

#### **2. 🥈 Custom CA Certificate File (Recommended for Development)**

```bash
# In your .env file
CA_CERT_FILE=./llm-ca.crt
```

Or in Python code:
```python
from deepseek_client import DeepSeekClient

client = DeepSeekClient(
    api_key="your-api-key",
    ca_cert_file="./llm-ca.crt"
)
```

#### **3. 🥉 Disable SSL Verification (Development Only)**

**⚠️ Warning:** Only use this for development/testing!

```bash
# In your .env file
VERIFY_SSL=false
```

Or in Python code:
```python
from deepseek_client import DeepSeekClient

client = DeepSeekClient(
    api_key="your-api-key",
    verify_ssl=False
)
```

### Testing SSL Configuration

```python
# Test SSL configuration
from deepseek_client import DeepSeekClient

# Test different SSL configurations
configs = [
    {"name": "System Certificates", "verify_ssl": True},
    {"name": "Custom CA", "verify_ssl": True, "ca_cert_file": "./llm-ca.crt"},
    {"name": "SSL Disabled", "verify_ssl": False}
]

for config in configs:
    try:
        client = DeepSeekClient(api_key="test", **{k:v for k,v in config.items() if k != "name"})
        print(f"✅ {config['name']}: Configuration created successfully")
    except Exception as e:
        print(f"❌ {config['name']}: {e}")
```

## Configuration

### CodeReviewConfig Options

- `gitlab_mcp_server_url`: GitLab MCP server URL (default: "http://localhost:8080")
- `gitlab_token`: GitLab personal access token (required)
- `deepseek_api_key`: DeepSeek API key (required)
- `deepseek_base_url`: DeepSeek API base URL (default: "https://api.deepseek.com")
- `gitlab_base_url`: GitLab base URL for custom instances (optional)
- `default_review_type`: Default review type (default: ReviewType.GENERAL)
- `max_files_per_review`: Maximum files to review at once (default: 10)
- `output_format`: Output format - "markdown", "json", or "text" (default: "markdown")

### Review Types

- `ReviewType.GENERAL`: Comprehensive code review
- `ReviewType.SECURITY`: Security vulnerability analysis
- `ReviewType.PERFORMANCE`: Performance optimization suggestions
- `ReviewType.BEST_PRACTICES`: Code style and best practices
- `ReviewType.BUG_DETECTION`: Bug and logic error detection
- `ReviewType.CODE_QUALITY`: Code quality assessment

## Examples

### 1. Review a Merge Request

```python
from examples.review_merge_request import main

# Set environment variables first
os.environ["GITLAB_TOKEN"] = "your-token"
os.environ["DEEPSEEK_API_KEY"] = "your-api-key"

# Run the example
main()
```

### 2. Review Individual Files

```python
from examples.review_files import review_single_file, review_for_performance

# Review a single file
review_single_file()

# Performance analysis
review_for_performance()
```

### 3. Multi-Instance Support

```python
# Review files from different GitLab instances
config_gitlab_com = CodeReviewConfig(
    gitlab_mcp_server_url="http://localhost:8080",
    gitlab_token="token-for-gitlab-com",
    deepseek_api_key="your-deepseek-key",
    gitlab_base_url=None  # Default gitlab.com
)

config_enterprise = CodeReviewConfig(
    gitlab_mcp_server_url="http://localhost:8080",
    gitlab_token="token-for-enterprise",
    deepseek_api_key="your-deepseek-key",
    gitlab_base_url="https://gitlab.company.com"
)

# Use different configs for different instances
reviewer1 = GitLabCodeReviewer(config_gitlab_com)
reviewer2 = GitLabCodeReviewer(config_enterprise)
```

## API Reference

### GitLabMCPClient

Main client for communicating with GitLab MCP Server.

#### Methods:
- `initialize()`: Initialize MCP connection
- `list_tools()`: List available tools
- `read_file(project_id, file_path, ref, gitlab_base_url)`: Read file content
- `get_merge_request(project_id, mr_iid, include_changes, gitlab_base_url)`: Get MR info
- `list_files(project_id, path, ref, recursive, gitlab_base_url)`: List repository files
- `search_projects(query, limit, gitlab_base_url)`: Search projects
- `get_commit(project_id, commit_sha, include_diff, gitlab_base_url)`: Get commit info
- `health_check()`: Check server health

### DeepSeekClient

Client for DeepSeek API code review.

#### Methods:
- `review_code(request)`: Review code with DeepSeek
- `review_merge_request(mr_content, file_changes)`: Review entire MR
- `batch_review(requests)`: Review multiple files
- `generate_summary(reviews)`: Generate review summary

### GitLabCodeReviewer

Main orchestrator combining MCP and DeepSeek.

#### Methods:
- `review_file(project_id, file_path, ref, review_type, context)`: Review single file
- `review_merge_request(project_id, mr_iid, review_type)`: Review merge request
- `review_project_files(project_id, file_patterns, review_type, ref)`: Review project files
- `review_commit(project_id, commit_sha, review_type)`: Review commit
- `format_review_output(reviews)`: Format review results

## Output Formats

### Markdown Format
```markdown
# Code Review Report
Generated on: 2024-01-15 10:30:00

## Summary
Total files reviewed: 3
Severity distribution:
- HIGH: 1
- MEDIUM: 1
- LOW: 1

## Detailed Reviews
### 1. src/main.py
**Type:** security
**Severity:** HIGH
**Confidence:** 0.95

**Review:**
Security vulnerability detected in authentication function...

**Suggestions:**
- Use secure password hashing
- Implement proper input validation
```

### JSON Format
```json
[
  {
    "file_path": "src/main.py",
    "review_type": "security",
    "severity": "HIGH",
    "confidence": 0.95,
    "review": "Security vulnerability detected...",
    "suggestions": [
      "Use secure password hashing",
      "Implement proper input validation"
    ]
  }
]
```

### Text Format
```
CODE REVIEW REPORT
==================================================
Generated: 2024-01-15 10:30:00
Files reviewed: 3

1. src/main.py
   Type: security
   Severity: HIGH
   Confidence: 0.95

   Review:
   Security vulnerability detected in authentication function...

   Suggestions:
   - Use secure password hashing
   - Implement proper input validation
```

## Advanced Usage

### Custom Review Prompts

```python
from deepseek_client import DeepSeekClient, ReviewRequest, ReviewType

client = DeepSeekClient("your-api-key")

# Custom review with specific context
request = ReviewRequest(
    code=code_content,
    file_path="src/critical.py",
    language="python",
    review_type=ReviewType.SECURITY,
    context="This is a critical authentication module handling user credentials",
    max_tokens=3000,
    temperature=0.05  # Lower temperature for more focused analysis
)

review = client.review_code(request)
```

### Batch Processing

```python
# Review multiple files in batch
requests = [
    ReviewRequest(code=code1, file_path="file1.py", review_type=ReviewType.SECURITY),
    ReviewRequest(code=code2, file_path="file2.py", review_type=ReviewType.PERFORMANCE),
    ReviewRequest(code=code3, file_path="file3.py", review_type=ReviewType.BUG_DETECTION)
]

reviews = deepseek_client.batch_review(requests)
summary = deepseek_client.generate_summary(reviews)
```

### Error Handling

```python
try:
    reviewer = GitLabCodeReviewer(config)
    reviews = reviewer.review_file(project_id, file_path)
except Exception as e:
    if "Authentication failed" in str(e):
        print("Check your GitLab token")
    elif "DeepSeek API" in str(e):
        print("Check your DeepSeek API key")
    else:
        print(f"Review failed: {e}")
```

## Troubleshooting

### Common Issues

**1. Authentication Failed**
```
Error: Authentication failed: invalid GitLab token
```
- Verify your GitLab token is valid and has required scopes
- Check if the token has access to the specified project

**2. DeepSeek API Error**
```
Error: DeepSeek API request failed: 401 Unauthorized
```
- Verify your DeepSeek API key is correct
- Check if you have sufficient API credits

**3. Connection Issues**
```
Error: Cannot connect to GitLab MCP Server
```
- Ensure the GitLab MCP server is running
- Check the server URL and port
- Verify network connectivity

**4. File Not Found**
```
Error: Failed to read file: src/main.py
```
- Verify the file path is correct
- Check if the file exists in the specified branch/ref
- Ensure you have read permissions

### Debug Mode

Enable debug logging for troubleshooting:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Performance Considerations

- **API Rate Limits**: Be mindful of GitLab and DeepSeek API rate limits
- **File Size**: Large files may take longer to review
- **Batch Size**: Limit batch reviews to avoid timeouts
- **Caching**: Consider caching results for frequently reviewed files

## Security Notes

- Never commit API keys to version control
- Use environment variables for sensitive configuration
- Regularly rotate API keys
- Review security suggestions carefully before implementing

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
- Check the troubleshooting section
- Review the GitLab MCP server documentation
- Create an issue in the GitHub repository 
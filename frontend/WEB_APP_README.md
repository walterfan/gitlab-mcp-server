# GitLab MCP Code Reviewer Web App

A simple Flask web application that provides a user-friendly interface for the GitLab MCP Code Reviewer. This eliminates the need for complex command-line interactions and makes code reviews accessible through a web browser.

## Features

- **User-friendly web interface** - No command-line knowledge required
- **Multiple review types** - File, Merge Request, and Project reviews
- **Real-time progress** - Live updates during review processing
- **Configuration management** - Easy setup of API keys and settings
- **Multi-instance support** - Support for multiple GitLab instances
- **Detailed results** - Severity levels, confidence scores, and actionable suggestions

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment variables:**
   ```bash
   # Copy the example file and edit with your values
   cp env.example .env
   # Edit .env file with your GitLab token and LLM API key
   ```

3. **Start the web app:**
   ```bash
   python run_web_app.py
   ```

4. **Open your browser:**
   Visit `http://localhost:3000`

## Configuration

### Using .env File (Recommended)

The easiest way to configure the app is using a `.env` file:

1. **Copy the example file:**
   ```bash
   cp env.example .env
   ```

2. **Edit `.env` with your values:**
   ```bash
   # Required
   GITLAB_TOKEN=glpat-xxxxxxxxxxxx
   LLM_API_KEY=sk-xxxxxxxxxxxx
   
   # Optional
   GITLAB_BASE_URL=https://gitlab.example.com
   LLM_MODEL=deepseek-chat
   FLASK_PORT=3000
   ```

### Environment Variables

Alternatively, you can set environment variables directly:

```bash
# Required for functionality
export GITLAB_TOKEN="glpat-xxxxxxxxxxxx"
export LLM_API_KEY="sk-xxxxxxxxxxxx"

# Optional configuration
export GITLAB_BASE_URL="https://gitlab.example.com"
export GITLAB_MCP_SERVER_URL="http://localhost:8080"
export LLM_BASE_URL="https://api.deepseek.com"
export LLM_MODEL="deepseek-chat"
export MAX_FILES_PER_REVIEW=10

# SSL Configuration (for self-signed certificates)
export VERIFY_SSL="false"                    # Disable SSL verification
export CA_CERT_FILE="/path/to/ca-cert.pem"   # Custom CA certificate file

# Flask settings
export FLASK_PORT=3000
export FLASK_DEBUG=false
export FLASK_SECRET_KEY="your-secret-key"
```

### Web Interface Configuration

If you don't set environment variables or use .env, you can configure the app through the web interface:

1. Go to **Settings** in the navigation menu
2. Enter your GitLab token and LLM API key
3. Configure optional settings like GitLab base URL and model
4. Click **Save Settings**

## Usage

### File Review

1. Click **File Review** in the navigation or home page
2. Fill in the form:
   - **Project ID:** GitLab project ID or path (e.g., `group/project` or `123`)
   - **File Path:** Path to the file in the repository (e.g., `src/main.py`)
   - **Branch/Tag:** Git reference (default: `main`)
   - **Review Type:** Type of analysis to perform
   - **Context:** Optional context to help the AI understand the file
3. Click **Review File**
4. View results with severity levels and suggestions

### Merge Request Review

1. Click **Merge Request Review** in the navigation
2. Fill in the form:
   - **Project ID:** GitLab project ID or path
   - **Merge Request IID:** Internal ID of the merge request
   - **Review Type:** Type of analysis to perform
3. Click **Review Merge Request**
4. View summary and individual file reviews

### Project Review

1. Click **Project Review** in the navigation
2. Fill in the form:
   - **Project ID:** GitLab project ID or path
   - **File Patterns:** Comma-separated patterns (e.g., `*.py, *.js`)
   - **Review Type:** Type of analysis to perform
   - **Max Files:** Maximum number of files to review
3. Use quick pattern buttons for common file types
4. Click **Review Project**
5. View summary and individual file reviews

## Review Types

| Type | Description | Best For |
|------|-------------|----------|
| **Security** | Vulnerability detection, input validation | Authentication, API endpoints |
| **Performance** | Algorithmic complexity, optimization | Algorithms, data processing |
| **Best Practices** | Code style, design patterns | Code refactoring, consistency |
| **Bug Detection** | Logic errors, edge cases | Complex logic, error handling |
| **Code Quality** | Maintainability, readability | Code reviews, technical debt |
| **General** | Comprehensive analysis | Overall assessment |

## File Patterns

Use these patterns for project reviews:

- `*.py` - All Python files
- `*.js, *.ts` - JavaScript and TypeScript files
- `src/**/*.java` - All Java files in src directory
- `**/*.go` - All Go files recursively
- `*.py, tests/*.py` - Python files and tests

## API Endpoints

The web app provides REST API endpoints:

- `POST /api/review-file` - Review a single file
- `POST /api/review-merge-request` - Review a merge request
- `POST /api/review-project` - Review project files
- `GET /api/health` - Health check

## Development

### Running in Development Mode

```bash
# Using .env file (recommended)
echo "FLASK_DEBUG=true" >> .env
python run_web_app.py

# Or using environment variables
export FLASK_DEBUG=true
python run_web_app.py
```

### Project Structure

```
python-client/
├── web_app.py              # Main Flask application
├── run_web_app.py          # Startup script
├── templates/              # HTML templates
│   ├── base.html          # Base template
│   ├── index.html         # Home page
│   ├── file_review.html   # File review form
│   ├── merge_request_review.html
│   ├── project_review.html
│   ├── settings.html      # Configuration
│   ├── help.html          # Documentation
│   └── error.html         # Error pages
└── requirements.txt       # Python dependencies
```

### Dependencies

- **Flask** - Web framework
- **Bootstrap 5** - UI components
- **Font Awesome** - Icons
- **Prism.js** - Syntax highlighting

## Troubleshooting

### Common Issues

1. **Port Already in Use**
   - If port 3000 is in use, set `FLASK_PORT=4000` in your `.env` file
   - On macOS, port 5000 is used by AirPlay Receiver (avoid using it)

2. **Connection Issues**
   - Ensure the GitLab MCP server is running on `localhost:8080`
   - Check network connectivity to GitLab and DeepSeek APIs

3. **Authentication Errors**
   - Verify GitLab token has `read_repository` and `read_api` permissions
   - Check LLM API key is valid and not expired

4. **SSL Certificate Errors**
   - If you see "certificate verify failed" errors when connecting to LLM APIs
   - **Recommended**: Add certificates to system trust store (see main README.md)
   - **Alternative**: Set `VERIFY_SSL=false` in .env file (development only)
   - **Custom CA**: Set `CA_CERT_FILE=/path/to/ca-cert.pem` in .env file
   - Example for self-signed certificates:
     ```bash
     # Extract certificate from API endpoint
     echo | openssl s_client -connect api.your-llm.com:443 2>/dev/null | openssl x509 -outform PEM > llm-ca.crt
     
     # Use in .env file
     CA_CERT_FILE=./llm-ca.crt
     ```

5. **File Not Found**
   - Verify file path exists in the specified branch
   - Check project ID format (group/project or numeric ID)

### Health Check

Visit `/api/health` or click **Health Check** in settings to verify:
- System status
- MCP server connectivity
- Configuration validity

## Security Notes

- API keys entered in the web interface are temporary and reset on server restart
- For production use, set environment variables instead of using the web interface
- The web app runs on `0.0.0.0` by default - restrict access if needed
- Use HTTPS in production environments

## Support

- Check the **Help** page in the web interface for detailed documentation
- Use the **Settings** page to test connections and verify configuration
- Review the **Health Check** endpoint for system status 
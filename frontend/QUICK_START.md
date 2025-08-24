# Quick Start Guide - GitLab MCP Python Client

## Prerequisites

1. **DeepSeek API Key**: Sign up at [DeepSeek API](https://api.deepseek.com) and get your API key
2. **GitLab Personal Access Token**: Create a token with `read_api`, `read_repository`, and `read_user` scopes
3. **GitLab MCP Server**: Make sure the server is running on `http://localhost:8080`

## Setup (5 minutes)

### 1. Environment Variables
```bash
export GITLAB_TOKEN="your-gitlab-personal-access-token"
export DEEPSEEK_API_KEY="your-deepseek-api-key"
```

### 2. Install and Setup
```bash
cd python-client
./run_examples.sh setup
```

### 3. Test Connection
```bash
./run_examples.sh test
```

## Usage Examples

### Review a Merge Request
```bash
./run_examples.sh code-reviewer \
  --project-id "your-group/your-project" \
  --merge-request 123
```

### Review a Single File
```bash
./run_examples.sh code-reviewer \
  --project-id "your-group/your-project" \
  --file "src/main.py"
```

### Security Review
```bash
./run_examples.sh code-reviewer \
  --project-id "your-group/your-project" \
  --file "src/auth.py" \
  --review-type security
```

### Performance Review
```bash
./run_examples.sh code-reviewer \
  --project-id "your-group/your-project" \
  --file "src/algorithms.py" \
  --review-type performance
```

### Review Multiple Files
```bash
./run_examples.sh code-reviewer \
  --project-id "your-group/your-project" \
  --project \
  --file-patterns ".py" ".js"
```

## Output Formats

### Markdown (default)
```bash
--output-format markdown
```

### JSON
```bash
--output-format json
```

### Plain Text
```bash
--output-format text
```

## Custom GitLab Instance

```bash
export GITLAB_BASE_URL="https://gitlab.company.com"
```

## Python API Usage

```python
from code_reviewer import GitLabCodeReviewer, CodeReviewConfig, ReviewType

config = CodeReviewConfig(
    gitlab_mcp_server_url="http://localhost:8080",
    gitlab_token="your-token",
    deepseek_api_key="your-api-key",
    default_review_type=ReviewType.SECURITY
)

reviewer = GitLabCodeReviewer(config)
review = reviewer.review_file("group/project", "src/main.py")
print(review.review)
```

## Troubleshooting

- **Authentication Failed**: Check your GitLab token
- **Connection Error**: Ensure GitLab MCP server is running
- **DeepSeek API Error**: Verify your API key and credits
- **File Not Found**: Check project ID and file path

## Next Steps

- Read the full documentation: [`README.md`](README.md)
- Run examples: `./run_examples.sh examples`
- Explore the Python API in the source code 
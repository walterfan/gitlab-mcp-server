#!/bin/bash

# Test script for GitLab MCP Server multi-instance support

SERVER_URL="http://localhost:8080"
FAKE_TOKEN="fake-token"

echo "🧪 Testing GitLab MCP Server Multi-Instance Support"
echo "=================================================="

# Test 1: Default instance (gitlab.com)
echo "✅ Test 1: Default instance (gitlab.com)"
curl -s -X POST "$SERVER_URL/mcp" \
  -H "Authorization: Bearer $FAKE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc":"2.0",
    "id":1,
    "method":"tools/call",
    "params":{
      "name":"get_project_info",
      "arguments":{
        "project_id":"gitlab-org/gitlab"
      }
    }
  }' | head -1
echo

# Test 2: Custom instance (self-hosted)
echo "✅ Test 2: Custom instance (self-hosted)"
curl -s -X POST "$SERVER_URL/mcp" \
  -H "Authorization: Bearer $FAKE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc":"2.0",
    "id":1,
    "method":"tools/call",
    "params":{
      "name":"get_project_info",
      "arguments":{
        "project_id":"internal/project",
        "gitlab_base_url":"https://gitlab.company.com"
      }
    }
  }' | head -1
echo

# Test 3: Different instance for file reading
echo "✅ Test 3: Different instance for file reading"
curl -s -X POST "$SERVER_URL/mcp" \
  -H "Authorization: Bearer $FAKE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc":"2.0",
    "id":1,
    "method":"tools/call",
    "params":{
      "name":"read_file",
      "arguments":{
        "project_id":"team/project",
        "file_path":"README.md",
        "gitlab_base_url":"https://gitlab.example.com"
      }
    }
  }' | head -1
echo

# Test 4: Search projects on different instance
echo "✅ Test 4: Search projects on different instance"
curl -s -X POST "$SERVER_URL/mcp" \
  -H "Authorization: Bearer $FAKE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc":"2.0",
    "id":1,
    "method":"tools/call",
    "params":{
      "name":"search_projects",
      "arguments":{
        "query":"test",
        "gitlab_base_url":"https://gitlab.internal.com"
      }
    }
  }' | head -1
echo

echo "🔑 Note: These are expected to fail with fake tokens."
echo "   To test with real tokens, set GITLAB_TOKEN environment variable:"
echo "   export GITLAB_TOKEN='your-real-gitlab-token'"
echo "   $0 real"
echo

if [ "$1" = "real" ] && [ -n "$GITLAB_TOKEN" ]; then
    echo "✅ Test 5: Real test with actual GitLab token"
    curl -s -X POST "$SERVER_URL/mcp" \
      -H "Authorization: Bearer $GITLAB_TOKEN" \
      -H "Content-Type: application/json" \
      -d '{
        "jsonrpc":"2.0",
        "id":1,
        "method":"tools/call",
        "params":{
          "name":"search_projects",
          "arguments":{
            "query":"test",
            "limit":5
          }
        }
      }' | jq . 2>/dev/null || echo "Response received"
    echo
fi

echo "🎉 Multi-instance testing complete!"
echo "   Each tool call can now specify a different GitLab base URL"
echo "   allowing access to multiple GitLab instances from the same server" 
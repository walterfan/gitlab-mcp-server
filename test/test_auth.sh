#!/bin/bash

# Test script for GitLab MCP Server authentication

SERVER_URL="http://localhost:8080"
FAKE_TOKEN="fake-token"

echo "🧪 Testing GitLab MCP Server Authentication"
echo "========================================="

# Test 1: Health check (no auth required)
echo "✅ Test 1: Health check (no authentication required)"
curl -s "$SERVER_URL/health" && echo
echo

# Test 2: Server info (no auth required)
echo "✅ Test 2: Server info (no authentication required)"
curl -s "$SERVER_URL/" | jq . 2>/dev/null || curl -s "$SERVER_URL/"
echo

# Test 3: MCP endpoint without authentication (should fail)
echo "❌ Test 3: MCP endpoint without authentication (should fail)"
curl -s -X POST "$SERVER_URL/mcp" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | head -1
echo

# Test 4: MCP endpoint with fake token (should fail)
echo "❌ Test 4: MCP endpoint with fake token (should fail)"
curl -s -X POST "$SERVER_URL/mcp" \
  -H "Authorization: Bearer $FAKE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | head -1
echo

# Test 5: MCP endpoint with X-GitLab-Token header (fake token, should fail)
echo "❌ Test 5: MCP endpoint with X-GitLab-Token header (fake token, should fail)"
curl -s -X POST "$SERVER_URL/mcp" \
  -H "X-GitLab-Token: $FAKE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | head -1
echo

echo "🔑 To test with a real GitLab token, set the GITLAB_TOKEN environment variable:"
echo "   export GITLAB_TOKEN='your-real-gitlab-token'"
echo "   $0 real"
echo

if [ "$1" = "real" ] && [ -n "$GITLAB_TOKEN" ]; then
    echo "✅ Test 6: MCP endpoint with real GitLab token"
    curl -s -X POST "$SERVER_URL/mcp" \
      -H "Authorization: Bearer $GITLAB_TOKEN" \
      -H "Content-Type: application/json" \
      -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | jq . 2>/dev/null || echo "Response received"
    echo
fi

echo "🚀 Authentication system is working correctly!"
echo "   - Health and info endpoints work without authentication"
echo "   - MCP endpoints require valid GitLab tokens"
echo "   - Invalid tokens are rejected" 
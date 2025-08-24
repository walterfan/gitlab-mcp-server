#!/usr/bin/env python3
"""
GitLab MCP Client - Python client for the GitLab MCP Server
Supports HTTP communication with the GitLab MCP Server
"""

import json
import requests
import logging
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from urllib.parse import urljoin

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class MCPRequest:
    """MCP request structure"""
    jsonrpc: str = "2.0"
    id: int = 1
    method: str = ""
    params: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        result = {
            "jsonrpc": self.jsonrpc,
            "id": self.id,
            "method": self.method
        }
        if self.params:
            result["params"] = self.params
        return result


@dataclass
class MCPResponse:
    """MCP response structure"""
    jsonrpc: str
    id: int
    result: Optional[Dict[str, Any]] = None
    error: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MCPResponse':
        return cls(
            jsonrpc=data.get("jsonrpc", "2.0"),
            id=data.get("id", 1),
            result=data.get("result"),
            error=data.get("error")
        )


class GitLabMCPClient:
    """Client for GitLab MCP Server"""
    
    def __init__(self, server_url: str, gitlab_token: str, timeout: int = 30):
        """
        Initialize the GitLab MCP Client
        
        Args:
            server_url: GitLab MCP server URL (e.g., "http://localhost:8080")
            gitlab_token: GitLab personal access token
            timeout: Request timeout in seconds
        """
        self.server_url = server_url.rstrip('/')
        self.gitlab_token = gitlab_token
        self.timeout = timeout
        self.session = requests.Session()
        
        # Set up authentication headers
        self.session.headers.update({
            'Authorization': f'Bearer {gitlab_token}',
            'Content-Type': 'application/json',
            'User-Agent': 'GitLab-MCP-Python-Client/1.0'
        })
    
    def _make_request(self, request: MCPRequest) -> MCPResponse:
        """Make an HTTP request to the MCP server"""
        url = urljoin(self.server_url, '/mcp')
        
        try:
            response = self.session.post(
                url,
                json=request.to_dict(),
                timeout=self.timeout
            )
            response.raise_for_status()
            
            data = response.json()
            return MCPResponse.from_dict(data)
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {e}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            raise
    
    def initialize(self) -> Dict[str, Any]:
        """Initialize the MCP connection"""
        request = MCPRequest(
            method="initialize",
            params={
                "protocolVersion": "2024-11-05",
                "capabilities": {
                    "tools": {}
                },
                "clientInfo": {
                    "name": "GitLab MCP Python Client",
                    "version": "1.0.0"
                }
            }
        )
        
        response = self._make_request(request)
        if response.error:
            raise Exception(f"Initialize failed: {response.error}")
        
        return response.result
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """List available tools"""
        request = MCPRequest(method="tools/list")
        response = self._make_request(request)
        
        if response.error:
            raise Exception(f"List tools failed: {response.error}")
        
        return response.result.get("tools", [])
    
    def call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call a specific tool"""
        request = MCPRequest(
            method="tools/call",
            params={
                "name": name,
                "arguments": arguments
            }
        )
        
        response = self._make_request(request)
        if response.error:
            raise Exception(f"Tool call failed: {response.error}")
        
        return response.result
    
    def ping(self) -> Dict[str, Any]:
        """Ping the server"""
        request = MCPRequest(method="ping")
        response = self._make_request(request)
        
        if response.error:
            raise Exception(f"Ping failed: {response.error}")
        
        return response.result
    
    # GitLab-specific convenience methods
    
    def read_file(self, project_id: str, file_path: str, ref: str = "main", 
                  gitlab_base_url: Optional[str] = None) -> str:
        """Read a file from GitLab repository"""
        arguments = {
            "project_id": project_id,
            "file_path": file_path,
            "ref": ref
        }
        
        if gitlab_base_url:
            arguments["gitlab_base_url"] = gitlab_base_url
        
        result = self.call_tool("read_file", arguments)
        content = result.get("content", [])
        
        if content and len(content) > 0:
            return content[0].get("text", "")
        
        return ""
    
    def list_files(self, project_id: str, path: str = "", ref: str = "main", 
                   recursive: bool = False, gitlab_base_url: Optional[str] = None) -> List[str]:
        """List files in a GitLab repository"""
        arguments = {
            "project_id": project_id,
            "path": path,
            "ref": ref,
            "recursive": recursive
        }
        
        if gitlab_base_url:
            arguments["gitlab_base_url"] = gitlab_base_url
        
        result = self.call_tool("list_files", arguments)
        content = result.get("content", [])
        
        if content and len(content) > 0:
            return content[0].get("text", "").split('\n')
        
        return []
    
    def get_merge_request(self, project_id: str, merge_request_iid: int, 
                         include_changes: bool = False, gitlab_base_url: Optional[str] = None) -> str:
        """Get merge request information"""
        arguments = {
            "project_id": project_id,
            "merge_request_iid": merge_request_iid,
            "include_changes": include_changes
        }
        
        if gitlab_base_url:
            arguments["gitlab_base_url"] = gitlab_base_url
        
        result = self.call_tool("get_merge_request", arguments)
        content = result.get("content", [])
        
        if content and len(content) > 0:
            return content[0].get("text", "")
        
        return ""
    
    def list_merge_requests(self, project_id: str, state: str = "opened", 
                           limit: int = 20, gitlab_base_url: Optional[str] = None) -> str:
        """List merge requests for a project"""
        arguments = {
            "project_id": project_id,
            "state": state,
            "limit": limit
        }
        
        if gitlab_base_url:
            arguments["gitlab_base_url"] = gitlab_base_url
        
        result = self.call_tool("list_merge_requests", arguments)
        content = result.get("content", [])
        
        if content and len(content) > 0:
            return content[0].get("text", "")
        
        return ""
    
    def get_project_info(self, project_id: str, gitlab_base_url: Optional[str] = None) -> str:
        """Get project information"""
        arguments = {
            "project_id": project_id
        }
        
        if gitlab_base_url:
            arguments["gitlab_base_url"] = gitlab_base_url
        
        result = self.call_tool("get_project_info", arguments)
        content = result.get("content", [])
        
        if content and len(content) > 0:
            return content[0].get("text", "")
        
        return ""
    
    def search_projects(self, query: str, limit: int = 10, 
                       gitlab_base_url: Optional[str] = None) -> str:
        """Search for projects"""
        arguments = {
            "query": query,
            "limit": limit
        }
        
        if gitlab_base_url:
            arguments["gitlab_base_url"] = gitlab_base_url
        
        result = self.call_tool("search_projects", arguments)
        content = result.get("content", [])
        
        if content and len(content) > 0:
            return content[0].get("text", "")
        
        return ""
    
    def get_commit(self, project_id: str, commit_sha: str, include_diff: bool = False,
                   gitlab_base_url: Optional[str] = None) -> str:
        """Get commit information"""
        arguments = {
            "project_id": project_id,
            "commit_sha": commit_sha,
            "include_diff": include_diff
        }
        
        if gitlab_base_url:
            arguments["gitlab_base_url"] = gitlab_base_url
        
        result = self.call_tool("get_commit", arguments)
        content = result.get("content", [])
        
        if content and len(content) > 0:
            return content[0].get("text", "")
        
        return ""
    
    def health_check(self) -> bool:
        """Check if the server is healthy"""
        try:
            url = urljoin(self.server_url, '/health')
            response = self.session.get(url, timeout=5)
            return response.status_code == 200
        except:
            return False


if __name__ == "__main__":
    # Example usage
    import os
    
    # Configuration
    server_url = os.getenv("GITLAB_MCP_SERVER_URL", "http://localhost:8080")
    gitlab_token = os.getenv("GITLAB_TOKEN")
    
    if not gitlab_token:
        print("Error: GITLAB_TOKEN environment variable is required")
        exit(1)
    
    # Create client
    client = GitLabMCPClient(server_url, gitlab_token)
    
    # Test connection
    if not client.health_check():
        print("Error: Cannot connect to GitLab MCP Server")
        exit(1)
    
    print("✅ Connected to GitLab MCP Server")
    
    # Initialize
    try:
        init_result = client.initialize()
        print(f"✅ Initialized: {init_result}")
        
        # List tools
        tools = client.list_tools()
        print(f"✅ Available tools: {len(tools)}")
        for tool in tools:
            print(f"  - {tool['name']}: {tool['description']}")
        
        # Test ping
        ping_result = client.ping()
        print(f"✅ Ping: {ping_result}")
        
    except Exception as e:
        print(f"❌ Error: {e}") 
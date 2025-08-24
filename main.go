package main

import (
	"flag"
	"fmt"
	"log"
	"os"
	"os/signal"
	"syscall"

	"github.com/walter/gitlab-mcp-server/pkg/config"
	"github.com/walter/gitlab-mcp-server/pkg/gitlab"
	"github.com/walter/gitlab-mcp-server/pkg/server"
)

func main() {
	var (
		configFile = flag.String("config", "", "Path to configuration file")
		genConfig  = flag.Bool("generate-config", false, "Generate example configuration file")
		showHelp   = flag.Bool("help", false, "Show help message")
	)
	flag.Parse()

	if *showHelp {
		showUsage()
		return
	}

	if *genConfig {
		fmt.Println(config.GenerateExampleConfig())
		return
	}

	// Load configuration
	cfg, err := config.LoadConfig(*configFile)
	if err != nil {
		log.Fatalf("Failed to load configuration: %v", err)
	}

	if err := cfg.Validate(); err != nil {
		log.Fatalf("Invalid configuration: %v", err)
	}

	// Test GitLab connection if token is provided in config (optional)
	if cfg.GitLab.Token != "" {
		log.Println("Testing GitLab connection with server token...")
		gitlabClient, err := gitlab.NewClient(gitlab.Config{
			BaseURL:    cfg.GitLab.BaseURL,
			Token:      cfg.GitLab.Token,
			VerifySSL:  cfg.GitLab.VerifySSL,
			CACertFile: cfg.GitLab.CACertFile,
		})
		if err != nil {
			log.Printf("Warning: Failed to create GitLab client: %v", err)
		} else {
			user, err := gitlabClient.GetCurrentUser()
			if err != nil {
				log.Printf("Warning: Failed to connect to GitLab: %v", err)
			} else {
				log.Printf("Successfully connected to GitLab as: %s (%s)", user.Name, user.Username)
			}
		}
	} else {
		log.Println("No server GitLab token provided - server will use user-provided tokens for authentication")
	}

	// Create MCP server
	mcpServer := server.NewMCPServer(cfg.GitLab.BaseURL, cfg.GitLab.VerifySSL, cfg.GitLab.CACertFile)

	// Handle graceful shutdown
	go func() {
		sigChan := make(chan os.Signal, 1)
		signal.Notify(sigChan, syscall.SIGINT, syscall.SIGTERM)
		<-sigChan
		log.Println("Shutting down server...")
		os.Exit(0)
	}()

	// Start server
	log.Printf("Starting GitLab MCP Server...")
	if err := mcpServer.Start(cfg.Server.Port); err != nil {
		log.Fatalf("Server failed to start: %v", err)
	}
}

func showUsage() {
	fmt.Println(`GitLab MCP Server

A Model Context Protocol server that provides GitLab API integration.

Usage:
  gitlab-mcp-server [options]

Options:
  --config string
        Path to configuration file (optional)
  --generate-config
        Generate example configuration file
  --help
        Show this help message

Environment Variables:
  GITLAB_BASE_URL     GitLab base URL (default: https://gitlab.com)
  PORT                Server port (default: 8080)
  GITLAB_TOKEN        Optional server token for testing connection
  VERIFY_SSL          SSL certificate verification (default: true)
                      Set to false for self-signed certificates
  CA_CERT_FILE        Path to custom CA certificate file
  SSL_CERT_FILE       Alternative name for CA certificate file
  CA_BUNDLE           Alternative name for CA certificate file

Authentication:
  Users must provide their GitLab personal access token with each request.
  
  HTTP Authentication:
    Authorization: Bearer <your-gitlab-token>
    X-GitLab-Token: <your-gitlab-token>
  
  WebSocket Authentication:
    ws://localhost:8080/ws?token=<your-gitlab-token>
    Sec-WebSocket-Protocol: gitlab-token-<your-gitlab-token>

Examples:
  # Start server with default settings
  gitlab-mcp-server

  # Start server with config file
  gitlab-mcp-server -config config.yaml

  # Generate example config file
  gitlab-mcp-server -generate-config > config.yaml

  # Use custom CA certificate for self-signed certificates
  export CA_CERT_FILE=/path/to/gitlab-ca.pem
  gitlab-mcp-server

  # Test HTTP endpoint with curl
  curl -X POST http://localhost:8080/mcp \
    -H "Authorization: Bearer your-gitlab-token" \
    -H "Content-Type: application/json" \
    -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'

Available Tools:
  - read_file: Read file contents from a GitLab repository
  - list_files: List files and directories in a repository
  - get_merge_request: Get detailed merge request information
  - list_merge_requests: List merge requests for a project
  - get_project_info: Get project information
  - list_branches: List repository branches
  - get_commit: Get commit information with optional diff
  - list_issues: List project issues
  - get_issue: Get detailed issue information
  - search_projects: Search for projects

Token Requirements:
  Your GitLab personal access token should have the following scopes:
  - read_api: Access the authenticated user's API
  - read_repository: Read repository files and metadata
  - read_user: Read user information

Endpoints:
  WebSocket: ws://localhost:8080/ws?token=<your-gitlab-token>
  HTTP:      http://localhost:8080/mcp (with Authorization header)
  Health:    http://localhost:8080/health
  Info:      http://localhost:8080/

Security:
  - All API endpoints require authentication
  - GitLab tokens are validated on each request
  - No tokens are stored server-side
  - Each user uses their own GitLab permissions

For more information, visit: https://github.com/walter/gitlab-mcp-server
`)
}

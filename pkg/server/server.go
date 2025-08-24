package server

import (
	"encoding/json"
	"fmt"
	"log"
	"net/http"

	"github.com/walter/gitlab-mcp-server/pkg/auth"
	"github.com/walter/gitlab-mcp-server/pkg/mcp"
	"github.com/walter/gitlab-mcp-server/pkg/tools"

	"github.com/gorilla/mux"
	"github.com/gorilla/websocket"
)

const (
	MCPVersion = "2024-11-05"
)

type MCPServer struct {
	tools         *tools.GitLabTools
	authenticator *auth.Authenticator
	upgrader      websocket.Upgrader
}

func NewMCPServer(gitlabBaseURL string, verifySSL bool, caCertFile string) *MCPServer {
	return &MCPServer{
		tools:         tools.NewGitLabTools(),
		authenticator: auth.NewAuthenticator(gitlabBaseURL, verifySSL, caCertFile),
		upgrader: websocket.Upgrader{
			CheckOrigin: func(r *http.Request) bool {
				return true // Allow all origins for now
			},
		},
	}
}

func (s *MCPServer) handleWebSocket(w http.ResponseWriter, r *http.Request) {
	// Authenticate WebSocket connection
	authCtx, err := s.authenticator.AuthWebSocketUpgrade(r)
	if err != nil {
		log.Printf("WebSocket authentication failed: %v", err)
		http.Error(w, fmt.Sprintf("Authentication failed: %v", err), http.StatusUnauthorized)
		return
	}

	conn, err := s.upgrader.Upgrade(w, r, nil)
	if err != nil {
		log.Printf("WebSocket upgrade error: %v", err)
		return
	}
	defer conn.Close()

	log.Printf("WebSocket connection established for user with token: %s...", authCtx.GitLabToken[:10])

	for {
		var request mcp.Request
		err := conn.ReadJSON(&request)
		if err != nil {
			log.Printf("Read error: %v", err)
			break
		}

		log.Printf("Received request: %s", request.Method)

		response := s.handleRequest(request, authCtx)

		err = conn.WriteJSON(response)
		if err != nil {
			log.Printf("Write error: %v", err)
			break
		}
	}
}

func (s *MCPServer) handleRequest(request mcp.Request, authCtx *auth.AuthContext) mcp.Response {
	switch request.Method {
	case "initialize":
		return s.handleInitialize(request)
	case "tools/list":
		return s.handleListTools(request)
	case "tools/call":
		return s.handleCallTool(request, authCtx)
	case "ping":
		return s.handlePing(request)
	default:
		return mcp.Response{
			JSONRPC: "2.0",
			ID:      request.ID,
			Error: &mcp.Error{
				Code:    -32601,
				Message: fmt.Sprintf("Method not found: %s", request.Method),
			},
		}
	}
}

func (s *MCPServer) handleInitialize(request mcp.Request) mcp.Response {
	var params mcp.InitializeParams
	if err := json.Unmarshal(request.Params, &params); err != nil {
		return mcp.Response{
			JSONRPC: "2.0",
			ID:      request.ID,
			Error: &mcp.Error{
				Code:    -32602,
				Message: "Invalid params",
				Data:    err.Error(),
			},
		}
	}

	result := mcp.InitializeResult{
		ProtocolVersion: MCPVersion,
		Capabilities: mcp.ServerCapabilities{
			Tools: &mcp.ToolsCapabilities{
				ListChanged: false,
			},
		},
		ServerInfo: mcp.ServerInfo{
			Name:    "GitLab MCP Server",
			Version: "1.0.0",
		},
	}

	return mcp.Response{
		JSONRPC: "2.0",
		ID:      request.ID,
		Result:  result,
	}
}

func (s *MCPServer) handleListTools(request mcp.Request) mcp.Response {
	availableTools := s.tools.GetAvailableTools()

	result := mcp.ListToolsResult{
		Tools: availableTools,
	}

	return mcp.Response{
		JSONRPC: "2.0",
		ID:      request.ID,
		Result:  result,
	}
}

func (s *MCPServer) handleCallTool(request mcp.Request, authCtx *auth.AuthContext) mcp.Response {
	var params mcp.CallToolParams
	if err := json.Unmarshal(request.Params, &params); err != nil {
		return mcp.Response{
			JSONRPC: "2.0",
			ID:      request.ID,
			Error: &mcp.Error{
				Code:    -32602,
				Message: "Invalid params",
				Data:    err.Error(),
			},
		}
	}

	result, err := s.tools.ExecuteTool(params.Name, params.Arguments, authCtx.Client, s.authenticator.GetDefaultBaseURL(), authCtx.GitLabToken, s.authenticator.GetVerifySSL(), s.authenticator.GetCACertFile())
	if err != nil {
		return mcp.Response{
			JSONRPC: "2.0",
			ID:      request.ID,
			Error: &mcp.Error{
				Code:    -32603,
				Message: "Tool execution failed",
				Data:    err.Error(),
			},
		}
	}

	return mcp.Response{
		JSONRPC: "2.0",
		ID:      request.ID,
		Result:  result,
	}
}

func (s *MCPServer) handlePing(request mcp.Request) mcp.Response {
	return mcp.Response{
		JSONRPC: "2.0",
		ID:      request.ID,
		Result:  map[string]string{"status": "pong"},
	}
}

func (s *MCPServer) handleHTTP(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
		return
	}

	// Get authentication context from middleware
	authCtx, ok := auth.GetAuthFromContext(r.Context())
	if !ok {
		http.Error(w, "Authentication context not found", http.StatusInternalServerError)
		return
	}

	var request mcp.Request
	err := json.NewDecoder(r.Body).Decode(&request)
	if err != nil {
		http.Error(w, "Invalid JSON", http.StatusBadRequest)
		return
	}

	response := s.handleRequest(request, authCtx)

	w.Header().Set("Content-Type", "application/json")
	json.NewEncoder(w).Encode(response)
}

func (s *MCPServer) SetupRoutes() *mux.Router {
	router := mux.NewRouter()

	// WebSocket endpoint (authentication handled in handler)
	router.HandleFunc("/ws", s.handleWebSocket)

	// HTTP endpoint with authentication middleware
	router.HandleFunc("/mcp", s.authenticator.AuthMiddleware(s.handleHTTP)).Methods("POST")

	// Health check endpoint (no authentication required)
	router.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(http.StatusOK)
		w.Write([]byte("OK"))
	}).Methods("GET")

	// Root endpoint with info (no authentication required)
	router.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		info := map[string]interface{}{
			"name":        "GitLab MCP Server",
			"version":     "1.0.0",
			"description": "Model Context Protocol server for GitLab API integration",
			"authentication": map[string]interface{}{
				"required": true,
				"methods": []string{
					"HTTP: Authorization: Bearer <token>",
					"HTTP: X-GitLab-Token: <token>",
					"WebSocket: ?token=<token>",
					"WebSocket: Sec-WebSocket-Protocol: gitlab-token-<token>",
				},
			},
			"endpoints": map[string]string{
				"websocket": "/ws",
				"http":      "/mcp",
				"health":    "/health",
			},
		}
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(info)
	}).Methods("GET")

	return router
}

func (s *MCPServer) Start(port string) error {
	router := s.SetupRoutes()

	log.Printf("Starting GitLab MCP Server on port %s", port)
	log.Printf("Authentication is REQUIRED for all API endpoints")
	log.Printf("WebSocket endpoint: ws://localhost:%s/ws?token=<your-gitlab-token>", port)
	log.Printf("HTTP endpoint: http://localhost:%s/mcp (with Authorization header)", port)
	log.Printf("Health check: http://localhost:%s/health", port)

	return http.ListenAndServe(":"+port, router)
}

package auth

import (
	"context"
	"fmt"
	"net/http"
	"strings"

	"github.com/walter/gitlab-mcp-server/pkg/gitlab"
)

// AuthContext holds authentication information for a request
type AuthContext struct {
	GitLabToken string
	Client      *gitlab.Client
}

// Authenticator handles authentication logic
type Authenticator struct {
	gitlabBaseURL string
	verifySSL     bool
	caCertFile    string
}

// NewAuthenticator creates a new authenticator
func NewAuthenticator(gitlabBaseURL string, verifySSL bool, caCertFile string) *Authenticator {
	return &Authenticator{
		gitlabBaseURL: gitlabBaseURL,
		verifySSL:     verifySSL,
		caCertFile:    caCertFile,
	}
}

// GetDefaultBaseURL returns the default GitLab base URL
func (a *Authenticator) GetDefaultBaseURL() string {
	return a.gitlabBaseURL
}

// GetVerifySSL returns the SSL verification setting
func (a *Authenticator) GetVerifySSL() bool {
	return a.verifySSL
}

// GetCACertFile returns the CA certificate file path
func (a *Authenticator) GetCACertFile() string {
	return a.caCertFile
}

// ExtractTokenFromHeader extracts the GitLab token from HTTP headers
func (a *Authenticator) ExtractTokenFromHeader(r *http.Request) (string, error) {
	// Check Authorization header first (Bearer token)
	authHeader := r.Header.Get("Authorization")
	if authHeader != "" {
		parts := strings.SplitN(authHeader, " ", 2)
		if len(parts) == 2 && strings.ToLower(parts[0]) == "bearer" {
			return parts[1], nil
		}
	}

	// Check X-GitLab-Token header
	gitlabToken := r.Header.Get("X-GitLab-Token")
	if gitlabToken != "" {
		return gitlabToken, nil
	}

	return "", fmt.Errorf("no GitLab token found in request headers")
}

// ExtractTokenFromWebSocket extracts the GitLab token from WebSocket connection
// This can be done via query parameters or subprotocol
func (a *Authenticator) ExtractTokenFromWebSocket(r *http.Request) (string, error) {
	// Check query parameter
	token := r.URL.Query().Get("token")
	if token != "" {
		return token, nil
	}

	// Check subprotocol header for token
	subprotocols := r.Header.Get("Sec-WebSocket-Protocol")
	if subprotocols != "" {
		protocols := strings.Split(subprotocols, ",")
		for _, protocol := range protocols {
			protocol = strings.TrimSpace(protocol)
			if strings.HasPrefix(protocol, "gitlab-token-") {
				return strings.TrimPrefix(protocol, "gitlab-token-"), nil
			}
		}
	}

	return "", fmt.Errorf("no GitLab token found in WebSocket connection")
}

// ValidateToken validates the GitLab token and creates an authenticated client
func (a *Authenticator) ValidateToken(token string) (*AuthContext, error) {
	if token == "" {
		return nil, fmt.Errorf("empty GitLab token")
	}

	// Create GitLab client with the provided token
	client, err := gitlab.NewClient(gitlab.Config{
		BaseURL:    a.gitlabBaseURL,
		Token:      token,
		VerifySSL:  a.verifySSL,
		CACertFile: a.caCertFile,
	})
	if err != nil {
		return nil, fmt.Errorf("failed to create GitLab client: %w", err)
	}

	// Test the token by getting current user info
	_, err = client.GetCurrentUser()
	if err != nil {
		return nil, fmt.Errorf("invalid GitLab token: %w", err)
	}

	return &AuthContext{
		GitLabToken: token,
		Client:      client,
	}, nil
}

// AuthMiddleware provides HTTP middleware for authentication
func (a *Authenticator) AuthMiddleware(next http.HandlerFunc) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		token, err := a.ExtractTokenFromHeader(r)
		if err != nil {
			http.Error(w, fmt.Sprintf("Authentication required: %v", err), http.StatusUnauthorized)
			return
		}

		authCtx, err := a.ValidateToken(token)
		if err != nil {
			http.Error(w, fmt.Sprintf("Authentication failed: %v", err), http.StatusUnauthorized)
			return
		}

		// Store auth context in request context
		ctx := r.Context()
		ctx = NewContextWithAuth(ctx, authCtx)
		r = r.WithContext(ctx)

		next.ServeHTTP(w, r)
	}
}

// AuthWebSocketUpgrade handles WebSocket authentication during upgrade
func (a *Authenticator) AuthWebSocketUpgrade(r *http.Request) (*AuthContext, error) {
	token, err := a.ExtractTokenFromWebSocket(r)
	if err != nil {
		return nil, fmt.Errorf("authentication required: %w", err)
	}

	authCtx, err := a.ValidateToken(token)
	if err != nil {
		return nil, fmt.Errorf("authentication failed: %w", err)
	}

	return authCtx, nil
}

// Context key for storing authentication context
type contextKey string

const authContextKey contextKey = "auth"

// NewContextWithAuth creates a new context with authentication information
func NewContextWithAuth(ctx context.Context, authCtx *AuthContext) context.Context {
	return context.WithValue(ctx, authContextKey, authCtx)
}

// GetAuthFromContext retrieves authentication information from context
func GetAuthFromContext(ctx context.Context) (*AuthContext, bool) {
	authCtx, ok := ctx.Value(authContextKey).(*AuthContext)
	return authCtx, ok
}

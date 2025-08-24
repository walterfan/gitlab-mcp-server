package config

import (
	"fmt"
	"os"
	"strconv"
	"strings"

	"gopkg.in/yaml.v3"
)

type Config struct {
	Server ServerConfig `yaml:"server"`
	GitLab GitLabConfig `yaml:"gitlab"`
}

type ServerConfig struct {
	Port string `yaml:"port"`
}

type GitLabConfig struct {
	BaseURL    string `yaml:"base_url"`
	Token      string `yaml:"token"`        // Optional - now used only for testing connection
	VerifySSL  bool   `yaml:"verify_ssl"`   // SSL certificate verification
	CACertFile string `yaml:"ca_cert_file"` // Path to custom CA certificate file
}

func LoadConfig(configFile string) (*Config, error) {
	config := &Config{
		Server: ServerConfig{
			Port: "8080",
		},
		GitLab: GitLabConfig{
			BaseURL:   "https://gitlab.com",
			VerifySSL: true, // Default to secure
		},
	}

	// Load from file if it exists
	if configFile != "" {
		if _, err := os.Stat(configFile); err == nil {
			data, err := os.ReadFile(configFile)
			if err != nil {
				return nil, fmt.Errorf("failed to read config file: %w", err)
			}

			if err := yaml.Unmarshal(data, config); err != nil {
				return nil, fmt.Errorf("failed to parse config file: %w", err)
			}
		}
	}

	// Override with environment variables
	if port := os.Getenv("PORT"); port != "" {
		config.Server.Port = port
	}

	if baseURL := os.Getenv("GITLAB_BASE_URL"); baseURL != "" {
		config.GitLab.BaseURL = baseURL
	}

	if token := os.Getenv("GITLAB_TOKEN"); token != "" {
		config.GitLab.Token = token
	}

	if verifySSL := os.Getenv("VERIFY_SSL"); verifySSL != "" {
		config.GitLab.VerifySSL = strings.ToLower(verifySSL) != "false"
	}

	// Support common SSL certificate environment variables
	if caCertFile := os.Getenv("CA_CERT_FILE"); caCertFile != "" {
		config.GitLab.CACertFile = caCertFile
	} else if sslCertFile := os.Getenv("SSL_CERT_FILE"); sslCertFile != "" {
		config.GitLab.CACertFile = sslCertFile
	} else if caBundle := os.Getenv("CA_BUNDLE"); caBundle != "" {
		config.GitLab.CACertFile = caBundle
	}

	return config, nil
}

func (c *Config) Validate() error {
	if c.GitLab.BaseURL == "" {
		return fmt.Errorf("GitLab base URL is required")
	}

	if c.Server.Port == "" {
		return fmt.Errorf("server port is required")
	}

	// Validate port is a valid number
	if _, err := strconv.Atoi(c.Server.Port); err != nil {
		return fmt.Errorf("invalid port number: %s", c.Server.Port)
	}

	return nil
}

func GenerateExampleConfig() string {
	return `# GitLab MCP Server Configuration

server:
  port: "8080"

gitlab:
  base_url: "https://gitlab.com"
  # token: "optional-server-token-for-testing"  # Optional - users provide their own tokens
  verify_ssl: true  # Set to false for self-signed certificates
  # ca_cert_file: "/path/to/ca-certificates.pem"  # Custom CA certificate file
`
}

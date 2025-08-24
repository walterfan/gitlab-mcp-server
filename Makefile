.PHONY: build run test clean install deps help

# Variables
BINARY_NAME=gitlab-mcp-server
VERSION := $(shell git describe --tags --always --dirty)
LDFLAGS=-ldflags "-X main.version=$(VERSION)"

# Default target
all: build

# Build the application
build:
	go build $(LDFLAGS) -o $(BINARY_NAME) .

# Build for multiple platforms
build-all:
	GOOS=linux GOARCH=amd64 go build $(LDFLAGS) -o $(BINARY_NAME)-linux-amd64 .
	GOOS=darwin GOARCH=amd64 go build $(LDFLAGS) -o $(BINARY_NAME)-darwin-amd64 .
	GOOS=darwin GOARCH=arm64 go build $(LDFLAGS) -o $(BINARY_NAME)-darwin-arm64 .
	GOOS=windows GOARCH=amd64 go build $(LDFLAGS) -o $(BINARY_NAME)-windows-amd64.exe .

# Run the application
run:
	go run $(LDFLAGS) . $(ARGS)

# Run tests
test:
	go test -v ./...

# Test multi-instance support
test-multi-instance:
	@echo "Testing multi-instance support..."
	@if [ ! -f gitlab-mcp-server ]; then echo "Error: gitlab-mcp-server binary not found. Run 'make build' first."; exit 1; fi
	@echo "Note: This test requires the server to be running on localhost:8080"
	@./test/test_multi_instance.sh

# Run tests with coverage
test-coverage:
	go test -v -coverprofile=coverage.out ./...
	go tool cover -html=coverage.out -o coverage.html

# Install dependencies
deps:
	go mod download
	go mod tidy

# Clean build artifacts
clean:
	rm -f $(BINARY_NAME)*
	rm -f coverage.out coverage.html

# Install the binary
install: build
	cp $(BINARY_NAME) /usr/local/bin/

# Generate configuration example
config:
	./$(BINARY_NAME) -generate-config > config.yaml

# Development server (requires GITLAB_TOKEN)
dev:
	@if [ -z "$(GITLAB_TOKEN)" ]; then echo "Error: GITLAB_TOKEN environment variable is required"; exit 1; fi
	go run . -config config.yaml

# Format code
fmt:
	go fmt ./...

# Lint code
lint:
	golangci-lint run

# Security scan
security:
	gosec ./...

# Show help
help:
	@echo "Available targets:"
	@echo "  build               Build the application"
	@echo "  build-all           Build for multiple platforms"
	@echo "  run                 Run the application"
	@echo "  test                Run tests"
	@echo "  test-multi-instance Test multi-instance support"
	@echo "  test-coverage       Run tests with coverage"
	@echo "  deps                Install dependencies"
	@echo "  clean               Clean build artifacts"
	@echo "  install             Install the binary"
	@echo "  config              Generate configuration example"
	@echo "  dev                 Run development server (requires GITLAB_TOKEN)"
	@echo "  fmt                 Format code"
	@echo "  lint                Lint code"
	@echo "  security            Security scan"
	@echo "  help                Show this help message" 
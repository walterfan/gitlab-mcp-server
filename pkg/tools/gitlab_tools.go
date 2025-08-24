package tools

import (
	"fmt"
	"strings"
	"time"

	"github.com/walter/gitlab-mcp-server/pkg/gitlab"
	"github.com/walter/gitlab-mcp-server/pkg/mcp"

	gitlabapi "github.com/xanzy/go-gitlab"
)

type GitLabTools struct {
	// Remove the single client since we'll use per-request clients
}

func NewGitLabTools() *GitLabTools {
	return &GitLabTools{}
}

func (g *GitLabTools) GetAvailableTools() []mcp.Tool {
	return []mcp.Tool{
		{
			Name:        "read_file",
			Description: "Read the contents of a file from a GitLab repository",
			InputSchema: map[string]interface{}{
				"type": "object",
				"properties": map[string]interface{}{
					"project_id": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab project ID or path (e.g., 'group/project' or '123')",
					},
					"file_path": map[string]interface{}{
						"type":        "string",
						"description": "The path to the file in the repository",
					},
					"ref": map[string]interface{}{
						"type":        "string",
						"description": "The branch, tag, or commit SHA to read from (default: 'main')",
						"default":     "main",
					},
					"gitlab_base_url": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab base URL (e.g., 'https://gitlab.com' or 'https://gitlab.example.com'). If not provided, uses the server default.",
					},
				},
				"required": []string{"project_id", "file_path"},
			},
		},
		{
			Name:        "list_files",
			Description: "List files and directories in a GitLab repository",
			InputSchema: map[string]interface{}{
				"type": "object",
				"properties": map[string]interface{}{
					"project_id": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab project ID or path (e.g., 'group/project' or '123')",
					},
					"path": map[string]interface{}{
						"type":        "string",
						"description": "The directory path to list (empty for root)",
						"default":     "",
					},
					"ref": map[string]interface{}{
						"type":        "string",
						"description": "The branch, tag, or commit SHA to list from (default: 'main')",
						"default":     "main",
					},
					"recursive": map[string]interface{}{
						"type":        "boolean",
						"description": "Whether to list files recursively",
						"default":     false,
					},
					"gitlab_base_url": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab base URL (e.g., 'https://gitlab.com' or 'https://gitlab.example.com'). If not provided, uses the server default.",
					},
				},
				"required": []string{"project_id"},
			},
		},
		{
			Name:        "get_merge_request",
			Description: "Get detailed information about a specific merge request",
			InputSchema: map[string]interface{}{
				"type": "object",
				"properties": map[string]interface{}{
					"project_id": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab project ID or path (e.g., 'group/project' or '123')",
					},
					"merge_request_iid": map[string]interface{}{
						"type":        "integer",
						"description": "The internal ID of the merge request",
					},
					"include_changes": map[string]interface{}{
						"type":        "boolean",
						"description": "Whether to include file changes in the response",
						"default":     false,
					},
					"gitlab_base_url": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab base URL (e.g., 'https://gitlab.com' or 'https://gitlab.example.com'). If not provided, uses the server default.",
					},
				},
				"required": []string{"project_id", "merge_request_iid"},
			},
		},
		{
			Name:        "list_merge_requests",
			Description: "List merge requests for a project",
			InputSchema: map[string]interface{}{
				"type": "object",
				"properties": map[string]interface{}{
					"project_id": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab project ID or path (e.g., 'group/project' or '123')",
					},
					"state": map[string]interface{}{
						"type":        "string",
						"description": "Filter by state: 'opened', 'closed', 'locked', 'merged'",
						"default":     "opened",
					},
					"limit": map[string]interface{}{
						"type":        "integer",
						"description": "Maximum number of merge requests to return",
						"default":     20,
					},
					"gitlab_base_url": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab base URL (e.g., 'https://gitlab.com' or 'https://gitlab.example.com'). If not provided, uses the server default.",
					},
				},
				"required": []string{"project_id"},
			},
		},
		{
			Name:        "get_project_info",
			Description: "Get detailed information about a GitLab project",
			InputSchema: map[string]interface{}{
				"type": "object",
				"properties": map[string]interface{}{
					"project_id": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab project ID or path (e.g., 'group/project' or '123')",
					},
					"gitlab_base_url": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab base URL (e.g., 'https://gitlab.com' or 'https://gitlab.example.com'). If not provided, uses the server default.",
					},
				},
				"required": []string{"project_id"},
			},
		},
		{
			Name:        "list_branches",
			Description: "List branches in a GitLab repository",
			InputSchema: map[string]interface{}{
				"type": "object",
				"properties": map[string]interface{}{
					"project_id": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab project ID or path (e.g., 'group/project' or '123')",
					},
					"search": map[string]interface{}{
						"type":        "string",
						"description": "Search for branches by name",
					},
					"gitlab_base_url": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab base URL (e.g., 'https://gitlab.com' or 'https://gitlab.example.com'). If not provided, uses the server default.",
					},
				},
				"required": []string{"project_id"},
			},
		},
		{
			Name:        "get_commit",
			Description: "Get detailed information about a specific commit",
			InputSchema: map[string]interface{}{
				"type": "object",
				"properties": map[string]interface{}{
					"project_id": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab project ID or path (e.g., 'group/project' or '123')",
					},
					"commit_sha": map[string]interface{}{
						"type":        "string",
						"description": "The commit SHA hash",
					},
					"include_diff": map[string]interface{}{
						"type":        "boolean",
						"description": "Whether to include the diff in the response",
						"default":     false,
					},
					"gitlab_base_url": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab base URL (e.g., 'https://gitlab.com' or 'https://gitlab.example.com'). If not provided, uses the server default.",
					},
				},
				"required": []string{"project_id", "commit_sha"},
			},
		},
		{
			Name:        "list_issues",
			Description: "List issues for a project",
			InputSchema: map[string]interface{}{
				"type": "object",
				"properties": map[string]interface{}{
					"project_id": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab project ID or path (e.g., 'group/project' or '123')",
					},
					"state": map[string]interface{}{
						"type":        "string",
						"description": "Filter by state: 'opened', 'closed'",
						"default":     "opened",
					},
					"limit": map[string]interface{}{
						"type":        "integer",
						"description": "Maximum number of issues to return",
						"default":     20,
					},
					"gitlab_base_url": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab base URL (e.g., 'https://gitlab.com' or 'https://gitlab.example.com'). If not provided, uses the server default.",
					},
				},
				"required": []string{"project_id"},
			},
		},
		{
			Name:        "get_issue",
			Description: "Get detailed information about a specific issue",
			InputSchema: map[string]interface{}{
				"type": "object",
				"properties": map[string]interface{}{
					"project_id": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab project ID or path (e.g., 'group/project' or '123')",
					},
					"issue_iid": map[string]interface{}{
						"type":        "integer",
						"description": "The internal ID of the issue",
					},
					"gitlab_base_url": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab base URL (e.g., 'https://gitlab.com' or 'https://gitlab.example.com'). If not provided, uses the server default.",
					},
				},
				"required": []string{"project_id", "issue_iid"},
			},
		},
		{
			Name:        "search_projects",
			Description: "Search for GitLab projects",
			InputSchema: map[string]interface{}{
				"type": "object",
				"properties": map[string]interface{}{
					"query": map[string]interface{}{
						"type":        "string",
						"description": "Search query for project names or descriptions",
					},
					"limit": map[string]interface{}{
						"type":        "integer",
						"description": "Maximum number of projects to return",
						"default":     10,
					},
					"gitlab_base_url": map[string]interface{}{
						"type":        "string",
						"description": "The GitLab base URL (e.g., 'https://gitlab.com' or 'https://gitlab.example.com'). If not provided, uses the server default.",
					},
				},
				"required": []string{"query"},
			},
		},
	}
}

func (g *GitLabTools) ExecuteTool(toolName string, arguments map[string]interface{}, defaultClient *gitlab.Client, defaultBaseURL string, authToken string, verifySSL bool, caCertFile string) (*mcp.CallToolResult, error) {
	// Check if a custom GitLab base URL is provided
	client := defaultClient
	if baseURLArg, ok := arguments["gitlab_base_url"].(string); ok && baseURLArg != "" {
		// Create a new client with the provided base URL
		newClient, err := gitlab.NewClient(gitlab.Config{
			BaseURL:    baseURLArg,
			Token:      authToken,
			VerifySSL:  verifySSL,
			CACertFile: caCertFile,
		})
		if err != nil {
			return nil, fmt.Errorf("failed to create GitLab client for base URL %s: %w", baseURLArg, err)
		}
		client = newClient
	}

	switch toolName {
	case "read_file":
		return g.readFile(arguments, client)
	case "list_files":
		return g.listFiles(arguments, client)
	case "get_merge_request":
		return g.getMergeRequest(arguments, client)
	case "list_merge_requests":
		return g.listMergeRequests(arguments, client)
	case "get_project_info":
		return g.getProjectInfo(arguments, client)
	case "list_branches":
		return g.listBranches(arguments, client)
	case "get_commit":
		return g.getCommit(arguments, client)
	case "list_issues":
		return g.listIssues(arguments, client)
	case "get_issue":
		return g.getIssue(arguments, client)
	case "search_projects":
		return g.searchProjects(arguments, client)
	default:
		return nil, fmt.Errorf("unknown tool: %s", toolName)
	}
}

func (g *GitLabTools) readFile(args map[string]interface{}, client *gitlab.Client) (*mcp.CallToolResult, error) {
	projectID, ok := args["project_id"].(string)
	if !ok {
		return nil, fmt.Errorf("project_id is required and must be a string")
	}

	filePath, ok := args["file_path"].(string)
	if !ok {
		return nil, fmt.Errorf("file_path is required and must be a string")
	}

	ref := "main"
	if r, ok := args["ref"].(string); ok {
		ref = r
	}

	parsedID, err := client.ParseProjectID(projectID)
	if err != nil {
		return nil, fmt.Errorf("invalid project_id: %w", err)
	}

	content, err := client.GetRawFile(parsedID, filePath, ref)
	if err != nil {
		return nil, fmt.Errorf("failed to read file: %w", err)
	}

	return &mcp.CallToolResult{
		Content: []mcp.Content{
			{
				Type: "text",
				Text: fmt.Sprintf("File: %s (ref: %s)\n\n%s", filePath, ref, string(content)),
			},
		},
	}, nil
}

func (g *GitLabTools) listFiles(args map[string]interface{}, client *gitlab.Client) (*mcp.CallToolResult, error) {
	projectID, ok := args["project_id"].(string)
	if !ok {
		return nil, fmt.Errorf("project_id is required and must be a string")
	}

	path := ""
	if p, ok := args["path"].(string); ok {
		path = p
	}

	ref := "main"
	if r, ok := args["ref"].(string); ok {
		ref = r
	}

	recursive := false
	if r, ok := args["recursive"].(bool); ok {
		recursive = r
	}

	parsedID, err := client.ParseProjectID(projectID)
	if err != nil {
		return nil, fmt.Errorf("invalid project_id: %w", err)
	}

	options := &gitlabapi.ListTreeOptions{
		Path:      &path,
		Ref:       &ref,
		Recursive: &recursive,
	}

	tree, err := client.ListTree(parsedID, options)
	if err != nil {
		return nil, fmt.Errorf("failed to list files: %w", err)
	}

	var result strings.Builder
	result.WriteString(fmt.Sprintf("Files in %s (ref: %s, path: %s):\n\n", projectID, ref, path))

	for _, node := range tree {
		nodeType := "file"
		if node.Type == "tree" {
			nodeType = "directory"
		}
		result.WriteString(fmt.Sprintf("- %s [%s]\n", node.Path, nodeType))
	}

	return &mcp.CallToolResult{
		Content: []mcp.Content{
			{
				Type: "text",
				Text: result.String(),
			},
		},
	}, nil
}

func (g *GitLabTools) getMergeRequest(args map[string]interface{}, client *gitlab.Client) (*mcp.CallToolResult, error) {
	projectID, ok := args["project_id"].(string)
	if !ok {
		return nil, fmt.Errorf("project_id is required and must be a string")
	}

	mrIID, ok := args["merge_request_iid"].(float64)
	if !ok {
		return nil, fmt.Errorf("merge_request_iid is required and must be a number")
	}

	includeChanges := false
	if ic, ok := args["include_changes"].(bool); ok {
		includeChanges = ic
	}

	parsedID, err := client.ParseProjectID(projectID)
	if err != nil {
		return nil, fmt.Errorf("invalid project_id: %w", err)
	}

	var mr *gitlabapi.MergeRequest
	if includeChanges {
		mr, err = client.GetMergeRequestChanges(parsedID, int(mrIID))
	} else {
		mr, err = client.GetMergeRequest(parsedID, int(mrIID))
	}

	if err != nil {
		return nil, fmt.Errorf("failed to get merge request: %w", err)
	}

	var result strings.Builder
	result.WriteString(fmt.Sprintf("Merge Request #%d: %s\n", mr.IID, mr.Title))
	result.WriteString(fmt.Sprintf("State: %s\n", mr.State))
	result.WriteString(fmt.Sprintf("Author: %s\n", mr.Author.Name))
	result.WriteString(fmt.Sprintf("Source Branch: %s\n", mr.SourceBranch))
	result.WriteString(fmt.Sprintf("Target Branch: %s\n", mr.TargetBranch))
	result.WriteString(fmt.Sprintf("Created: %s\n", mr.CreatedAt.Format(time.RFC3339)))
	if mr.UpdatedAt != nil {
		result.WriteString(fmt.Sprintf("Updated: %s\n", mr.UpdatedAt.Format(time.RFC3339)))
	}
	result.WriteString(fmt.Sprintf("Web URL: %s\n\n", mr.WebURL))

	if mr.Description != "" {
		result.WriteString(fmt.Sprintf("Description:\n%s\n\n", mr.Description))
	}

	if includeChanges && mr.Changes != nil {
		result.WriteString("Changes:\n")
		for _, change := range mr.Changes {
			result.WriteString(fmt.Sprintf("- %s\n", change.NewPath))
		}
	}

	return &mcp.CallToolResult{
		Content: []mcp.Content{
			{
				Type: "text",
				Text: result.String(),
			},
		},
	}, nil
}

func (g *GitLabTools) listMergeRequests(args map[string]interface{}, client *gitlab.Client) (*mcp.CallToolResult, error) {
	projectID, ok := args["project_id"].(string)
	if !ok {
		return nil, fmt.Errorf("project_id is required and must be a string")
	}

	state := "opened"
	if s, ok := args["state"].(string); ok {
		state = s
	}

	limit := 20
	if l, ok := args["limit"].(float64); ok {
		limit = int(l)
	}

	parsedID, err := client.ParseProjectID(projectID)
	if err != nil {
		return nil, fmt.Errorf("invalid project_id: %w", err)
	}

	options := &gitlabapi.ListProjectMergeRequestsOptions{
		State:       &state,
		ListOptions: gitlabapi.ListOptions{PerPage: limit},
	}

	mrs, err := client.ListMergeRequests(parsedID, options)
	if err != nil {
		return nil, fmt.Errorf("failed to list merge requests: %w", err)
	}

	var result strings.Builder
	result.WriteString(fmt.Sprintf("Merge Requests in %s (state: %s):\n\n", projectID, state))

	for _, mr := range mrs {
		result.WriteString(fmt.Sprintf("- #%d: %s\n", mr.IID, mr.Title))
		result.WriteString(fmt.Sprintf("  Author: %s\n", mr.Author.Name))
		result.WriteString(fmt.Sprintf("  Source → Target: %s → %s\n", mr.SourceBranch, mr.TargetBranch))
		result.WriteString(fmt.Sprintf("  Created: %s\n", mr.CreatedAt.Format(time.RFC3339)))
		result.WriteString(fmt.Sprintf("  URL: %s\n\n", mr.WebURL))
	}

	return &mcp.CallToolResult{
		Content: []mcp.Content{
			{
				Type: "text",
				Text: result.String(),
			},
		},
	}, nil
}

func (g *GitLabTools) getProjectInfo(args map[string]interface{}, client *gitlab.Client) (*mcp.CallToolResult, error) {
	projectID, ok := args["project_id"].(string)
	if !ok {
		return nil, fmt.Errorf("project_id is required and must be a string")
	}

	parsedID, err := client.ParseProjectID(projectID)
	if err != nil {
		return nil, fmt.Errorf("invalid project_id: %w", err)
	}

	project, err := client.GetProject(parsedID)
	if err != nil {
		return nil, fmt.Errorf("failed to get project: %w", err)
	}

	var result strings.Builder
	result.WriteString(fmt.Sprintf("Project: %s\n", project.Name))
	result.WriteString(fmt.Sprintf("Path: %s\n", project.PathWithNamespace))
	result.WriteString(fmt.Sprintf("ID: %d\n", project.ID))
	result.WriteString(fmt.Sprintf("Description: %s\n", project.Description))
	result.WriteString(fmt.Sprintf("Default Branch: %s\n", project.DefaultBranch))
	result.WriteString(fmt.Sprintf("Visibility: %s\n", project.Visibility))
	result.WriteString(fmt.Sprintf("Created: %s\n", project.CreatedAt.Format(time.RFC3339)))
	result.WriteString(fmt.Sprintf("Last Activity: %s\n", project.LastActivityAt.Format(time.RFC3339)))
	result.WriteString(fmt.Sprintf("Web URL: %s\n", project.WebURL))

	return &mcp.CallToolResult{
		Content: []mcp.Content{
			{
				Type: "text",
				Text: result.String(),
			},
		},
	}, nil
}

func (g *GitLabTools) listBranches(args map[string]interface{}, client *gitlab.Client) (*mcp.CallToolResult, error) {
	projectID, ok := args["project_id"].(string)
	if !ok {
		return nil, fmt.Errorf("project_id is required and must be a string")
	}

	search := ""
	if s, ok := args["search"].(string); ok {
		search = s
	}

	parsedID, err := client.ParseProjectID(projectID)
	if err != nil {
		return nil, fmt.Errorf("invalid project_id: %w", err)
	}

	options := &gitlabapi.ListBranchesOptions{}
	if search != "" {
		options.Search = &search
	}

	branches, err := client.ListBranches(parsedID, options)
	if err != nil {
		return nil, fmt.Errorf("failed to list branches: %w", err)
	}

	var result strings.Builder
	result.WriteString(fmt.Sprintf("Branches in %s:\n\n", projectID))

	for _, branch := range branches {
		result.WriteString(fmt.Sprintf("- %s", branch.Name))
		if branch.Protected {
			result.WriteString(" (protected)")
		}
		if branch.Default {
			result.WriteString(" (default)")
		}
		result.WriteString("\n")
	}

	return &mcp.CallToolResult{
		Content: []mcp.Content{
			{
				Type: "text",
				Text: result.String(),
			},
		},
	}, nil
}

func (g *GitLabTools) getCommit(args map[string]interface{}, client *gitlab.Client) (*mcp.CallToolResult, error) {
	projectID, ok := args["project_id"].(string)
	if !ok {
		return nil, fmt.Errorf("project_id is required and must be a string")
	}

	commitSHA, ok := args["commit_sha"].(string)
	if !ok {
		return nil, fmt.Errorf("commit_sha is required and must be a string")
	}

	includeDiff := false
	if id, ok := args["include_diff"].(bool); ok {
		includeDiff = id
	}

	parsedID, err := client.ParseProjectID(projectID)
	if err != nil {
		return nil, fmt.Errorf("invalid project_id: %w", err)
	}

	commit, err := client.GetCommit(parsedID, commitSHA)
	if err != nil {
		return nil, fmt.Errorf("failed to get commit: %w", err)
	}

	var result strings.Builder
	result.WriteString(fmt.Sprintf("Commit: %s\n", commit.ID))
	result.WriteString(fmt.Sprintf("Title: %s\n", commit.Title))
	result.WriteString(fmt.Sprintf("Author: %s <%s>\n", commit.AuthorName, commit.AuthorEmail))
	result.WriteString(fmt.Sprintf("Date: %s\n", commit.AuthoredDate.Format(time.RFC3339)))
	result.WriteString(fmt.Sprintf("Message:\n%s\n\n", commit.Message))

	if includeDiff {
		diffs, err := client.GetCommitDiff(parsedID, commitSHA)
		if err != nil {
			return nil, fmt.Errorf("failed to get commit diff: %w", err)
		}

		result.WriteString("Diff:\n")
		for _, diff := range diffs {
			result.WriteString(fmt.Sprintf("--- %s\n", diff.OldPath))
			result.WriteString(fmt.Sprintf("+++ %s\n", diff.NewPath))
			result.WriteString(fmt.Sprintf("%s\n", diff.Diff))
		}
	}

	return &mcp.CallToolResult{
		Content: []mcp.Content{
			{
				Type: "text",
				Text: result.String(),
			},
		},
	}, nil
}

func (g *GitLabTools) listIssues(args map[string]interface{}, client *gitlab.Client) (*mcp.CallToolResult, error) {
	projectID, ok := args["project_id"].(string)
	if !ok {
		return nil, fmt.Errorf("project_id is required and must be a string")
	}

	state := "opened"
	if s, ok := args["state"].(string); ok {
		state = s
	}

	limit := 20
	if l, ok := args["limit"].(float64); ok {
		limit = int(l)
	}

	parsedID, err := client.ParseProjectID(projectID)
	if err != nil {
		return nil, fmt.Errorf("invalid project_id: %w", err)
	}

	options := &gitlabapi.ListProjectIssuesOptions{
		State:       &state,
		ListOptions: gitlabapi.ListOptions{PerPage: limit},
	}

	issues, err := client.ListIssues(parsedID, options)
	if err != nil {
		return nil, fmt.Errorf("failed to list issues: %w", err)
	}

	var result strings.Builder
	result.WriteString(fmt.Sprintf("Issues in %s (state: %s):\n\n", projectID, state))

	for _, issue := range issues {
		result.WriteString(fmt.Sprintf("- #%d: %s\n", issue.IID, issue.Title))
		result.WriteString(fmt.Sprintf("  Author: %s\n", issue.Author.Name))
		result.WriteString(fmt.Sprintf("  Created: %s\n", issue.CreatedAt.Format(time.RFC3339)))
		result.WriteString(fmt.Sprintf("  URL: %s\n\n", issue.WebURL))
	}

	return &mcp.CallToolResult{
		Content: []mcp.Content{
			{
				Type: "text",
				Text: result.String(),
			},
		},
	}, nil
}

func (g *GitLabTools) getIssue(args map[string]interface{}, client *gitlab.Client) (*mcp.CallToolResult, error) {
	projectID, ok := args["project_id"].(string)
	if !ok {
		return nil, fmt.Errorf("project_id is required and must be a string")
	}

	issueIID, ok := args["issue_iid"].(float64)
	if !ok {
		return nil, fmt.Errorf("issue_iid is required and must be a number")
	}

	parsedID, err := client.ParseProjectID(projectID)
	if err != nil {
		return nil, fmt.Errorf("invalid project_id: %w", err)
	}

	issue, err := client.GetIssue(parsedID, int(issueIID))
	if err != nil {
		return nil, fmt.Errorf("failed to get issue: %w", err)
	}

	var result strings.Builder
	result.WriteString(fmt.Sprintf("Issue #%d: %s\n", issue.IID, issue.Title))
	result.WriteString(fmt.Sprintf("State: %s\n", issue.State))
	result.WriteString(fmt.Sprintf("Author: %s\n", issue.Author.Name))
	result.WriteString(fmt.Sprintf("Created: %s\n", issue.CreatedAt.Format(time.RFC3339)))
	if issue.UpdatedAt != nil {
		result.WriteString(fmt.Sprintf("Updated: %s\n", issue.UpdatedAt.Format(time.RFC3339)))
	}
	result.WriteString(fmt.Sprintf("Web URL: %s\n\n", issue.WebURL))

	if issue.Description != "" {
		result.WriteString(fmt.Sprintf("Description:\n%s\n", issue.Description))
	}

	return &mcp.CallToolResult{
		Content: []mcp.Content{
			{
				Type: "text",
				Text: result.String(),
			},
		},
	}, nil
}

func (g *GitLabTools) searchProjects(args map[string]interface{}, client *gitlab.Client) (*mcp.CallToolResult, error) {
	query, ok := args["query"].(string)
	if !ok {
		return nil, fmt.Errorf("query is required and must be a string")
	}

	limit := 10
	if l, ok := args["limit"].(float64); ok {
		limit = int(l)
	}

	projects, err := client.SearchProjects(query)
	if err != nil {
		return nil, fmt.Errorf("failed to search projects: %w", err)
	}

	var result strings.Builder
	result.WriteString(fmt.Sprintf("Projects matching '%s':\n\n", query))

	count := 0
	for _, project := range projects {
		if count >= limit {
			break
		}
		result.WriteString(fmt.Sprintf("- %s (ID: %d)\n", project.PathWithNamespace, project.ID))
		result.WriteString(fmt.Sprintf("  Description: %s\n", project.Description))
		result.WriteString(fmt.Sprintf("  URL: %s\n\n", project.WebURL))
		count++
	}

	return &mcp.CallToolResult{
		Content: []mcp.Content{
			{
				Type: "text",
				Text: result.String(),
			},
		},
	}, nil
}

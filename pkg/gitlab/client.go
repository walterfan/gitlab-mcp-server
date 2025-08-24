package gitlab

import (
	"crypto/tls"
	"crypto/x509"
	"fmt"
	"io/ioutil"
	"net/http"
	"strconv"

	"github.com/xanzy/go-gitlab"
)

type Client struct {
	gl *gitlab.Client
}

type Config struct {
	BaseURL    string
	Token      string
	VerifySSL  bool
	CACertFile string
}

func NewClient(config Config) (*Client, error) {
	// Configure HTTP client for SSL handling
	httpClient := &http.Client{}

	// Configure TLS settings
	tlsConfig := &tls.Config{}

	// Handle SSL verification
	if !config.VerifySSL {
		tlsConfig.InsecureSkipVerify = true
	}

	// Handle custom CA certificates
	if config.CACertFile != "" {
		// Load custom CA certificate
		caCert, err := ioutil.ReadFile(config.CACertFile)
		if err != nil {
			return nil, fmt.Errorf("failed to read CA certificate file %s: %w", config.CACertFile, err)
		}

		// Create certificate pool and add CA certificate
		caCertPool := x509.NewCertPool()
		if !caCertPool.AppendCertsFromPEM(caCert) {
			return nil, fmt.Errorf("failed to parse CA certificate from %s", config.CACertFile)
		}

		tlsConfig.RootCAs = caCertPool
	}

	// Set up HTTP transport with TLS configuration
	httpClient.Transport = &http.Transport{
		TLSClientConfig: tlsConfig,
	}

	// Create GitLab client with custom HTTP client
	gl, err := gitlab.NewClient(config.Token,
		gitlab.WithBaseURL(config.BaseURL),
		gitlab.WithHTTPClient(httpClient),
	)
	if err != nil {
		return nil, fmt.Errorf("failed to create GitLab client: %w", err)
	}

	return &Client{gl: gl}, nil
}

// Repository operations
func (c *Client) GetProject(projectID interface{}) (*gitlab.Project, error) {
	project, _, err := c.gl.Projects.GetProject(projectID, nil)
	if err != nil {
		return nil, fmt.Errorf("failed to get project: %w", err)
	}
	return project, nil
}

func (c *Client) ListProjects(options *gitlab.ListProjectsOptions) ([]*gitlab.Project, error) {
	projects, _, err := c.gl.Projects.ListProjects(options)
	if err != nil {
		return nil, fmt.Errorf("failed to list projects: %w", err)
	}
	return projects, nil
}

func (c *Client) GetFile(projectID interface{}, filePath, ref string) (*gitlab.File, error) {
	file, _, err := c.gl.RepositoryFiles.GetFile(projectID, filePath, &gitlab.GetFileOptions{
		Ref: &ref,
	})
	if err != nil {
		return nil, fmt.Errorf("failed to get file: %w", err)
	}
	return file, nil
}

func (c *Client) ListTree(projectID interface{}, options *gitlab.ListTreeOptions) ([]*gitlab.TreeNode, error) {
	tree, _, err := c.gl.Repositories.ListTree(projectID, options)
	if err != nil {
		return nil, fmt.Errorf("failed to list tree: %w", err)
	}
	return tree, nil
}

func (c *Client) GetRawFile(projectID interface{}, filePath, ref string) ([]byte, error) {
	content, _, err := c.gl.RepositoryFiles.GetRawFile(projectID, filePath, &gitlab.GetRawFileOptions{
		Ref: &ref,
	})
	if err != nil {
		return nil, fmt.Errorf("failed to get raw file: %w", err)
	}
	return content, nil
}

// Branch operations
func (c *Client) ListBranches(projectID interface{}, options *gitlab.ListBranchesOptions) ([]*gitlab.Branch, error) {
	branches, _, err := c.gl.Branches.ListBranches(projectID, options)
	if err != nil {
		return nil, fmt.Errorf("failed to list branches: %w", err)
	}
	return branches, nil
}

func (c *Client) GetBranch(projectID interface{}, branchName string) (*gitlab.Branch, error) {
	branch, _, err := c.gl.Branches.GetBranch(projectID, branchName)
	if err != nil {
		return nil, fmt.Errorf("failed to get branch: %w", err)
	}
	return branch, nil
}

// Merge Request operations
func (c *Client) ListMergeRequests(projectID interface{}, options *gitlab.ListProjectMergeRequestsOptions) ([]*gitlab.MergeRequest, error) {
	mrs, _, err := c.gl.MergeRequests.ListProjectMergeRequests(projectID, options)
	if err != nil {
		return nil, fmt.Errorf("failed to list merge requests: %w", err)
	}
	return mrs, nil
}

func (c *Client) GetMergeRequest(projectID interface{}, mergeRequestIID int) (*gitlab.MergeRequest, error) {
	mr, _, err := c.gl.MergeRequests.GetMergeRequest(projectID, mergeRequestIID, nil)
	if err != nil {
		return nil, fmt.Errorf("failed to get merge request: %w", err)
	}
	return mr, nil
}

func (c *Client) GetMergeRequestChanges(projectID interface{}, mergeRequestIID int) (*gitlab.MergeRequest, error) {
	mr, _, err := c.gl.MergeRequests.GetMergeRequestChanges(projectID, mergeRequestIID, nil)
	if err != nil {
		return nil, fmt.Errorf("failed to get merge request changes: %w", err)
	}
	return mr, nil
}

func (c *Client) GetMergeRequestCommits(projectID interface{}, mergeRequestIID int) ([]*gitlab.Commit, error) {
	commits, _, err := c.gl.MergeRequests.GetMergeRequestCommits(projectID, mergeRequestIID, nil)
	if err != nil {
		return nil, fmt.Errorf("failed to get merge request commits: %w", err)
	}
	return commits, nil
}

func (c *Client) ListMergeRequestNotes(projectID interface{}, mergeRequestIID int) ([]*gitlab.Note, error) {
	notes, _, err := c.gl.Notes.ListMergeRequestNotes(projectID, mergeRequestIID, nil)
	if err != nil {
		return nil, fmt.Errorf("failed to list merge request notes: %w", err)
	}
	return notes, nil
}

func (c *Client) ApproveMergeRequest(projectID interface{}, mergeRequestIID int) (*gitlab.MergeRequestApprovals, error) {
	approval, _, err := c.gl.MergeRequestApprovals.ApproveMergeRequest(projectID, mergeRequestIID, nil)
	if err != nil {
		return nil, fmt.Errorf("failed to approve merge request: %w", err)
	}
	return approval, nil
}

// Issue operations
func (c *Client) ListIssues(projectID interface{}, options *gitlab.ListProjectIssuesOptions) ([]*gitlab.Issue, error) {
	issues, _, err := c.gl.Issues.ListProjectIssues(projectID, options)
	if err != nil {
		return nil, fmt.Errorf("failed to list issues: %w", err)
	}
	return issues, nil
}

func (c *Client) GetIssue(projectID interface{}, issueIID int) (*gitlab.Issue, error) {
	issue, _, err := c.gl.Issues.GetIssue(projectID, issueIID)
	if err != nil {
		return nil, fmt.Errorf("failed to get issue: %w", err)
	}
	return issue, nil
}

func (c *Client) ListIssueNotes(projectID interface{}, issueIID int) ([]*gitlab.Note, error) {
	notes, _, err := c.gl.Notes.ListIssueNotes(projectID, issueIID, nil)
	if err != nil {
		return nil, fmt.Errorf("failed to list issue notes: %w", err)
	}
	return notes, nil
}

// Commit operations
func (c *Client) ListCommits(projectID interface{}, options *gitlab.ListCommitsOptions) ([]*gitlab.Commit, error) {
	commits, _, err := c.gl.Commits.ListCommits(projectID, options)
	if err != nil {
		return nil, fmt.Errorf("failed to list commits: %w", err)
	}
	return commits, nil
}

func (c *Client) GetCommit(projectID interface{}, sha string) (*gitlab.Commit, error) {
	commit, _, err := c.gl.Commits.GetCommit(projectID, sha)
	if err != nil {
		return nil, fmt.Errorf("failed to get commit: %w", err)
	}
	return commit, nil
}

func (c *Client) GetCommitDiff(projectID interface{}, sha string) ([]*gitlab.Diff, error) {
	diffs, _, err := c.gl.Commits.GetCommitDiff(projectID, sha, nil)
	if err != nil {
		return nil, fmt.Errorf("failed to get commit diff: %w", err)
	}
	return diffs, nil
}

// Pipeline operations
func (c *Client) ListProjectPipelines(projectID interface{}, options *gitlab.ListProjectPipelinesOptions) ([]*gitlab.PipelineInfo, error) {
	pipelines, _, err := c.gl.Pipelines.ListProjectPipelines(projectID, options)
	if err != nil {
		return nil, fmt.Errorf("failed to list pipelines: %w", err)
	}
	return pipelines, nil
}

func (c *Client) GetPipeline(projectID interface{}, pipelineID int) (*gitlab.Pipeline, error) {
	pipeline, _, err := c.gl.Pipelines.GetPipeline(projectID, pipelineID)
	if err != nil {
		return nil, fmt.Errorf("failed to get pipeline: %w", err)
	}
	return pipeline, nil
}

// Helper functions
func (c *Client) ParseProjectID(projectIDStr string) (interface{}, error) {
	if projectIDStr == "" {
		return nil, fmt.Errorf("project ID cannot be empty")
	}

	// Try to parse as integer first
	if id, err := strconv.Atoi(projectIDStr); err == nil {
		return id, nil
	}

	// If not integer, treat as project path (group/project)
	return projectIDStr, nil
}

func (c *Client) GetProjectPath(projectID interface{}) (string, error) {
	project, err := c.GetProject(projectID)
	if err != nil {
		return "", err
	}
	return project.PathWithNamespace, nil
}

func (c *Client) SearchProjects(query string) ([]*gitlab.Project, error) {
	projects, _, err := c.gl.Search.Projects(query, nil)
	if err != nil {
		return nil, fmt.Errorf("failed to search projects: %w", err)
	}
	return projects, nil
}

func (c *Client) GetCurrentUser() (*gitlab.User, error) {
	user, _, err := c.gl.Users.CurrentUser()
	if err != nil {
		return nil, fmt.Errorf("failed to get current user: %w", err)
	}
	return user, nil
}

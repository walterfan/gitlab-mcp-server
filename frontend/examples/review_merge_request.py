#!/usr/bin/env python3
"""
Example: Review a GitLab merge request using MCP and LLM
This script demonstrates how to review a merge request for code quality issues
"""

import os
import sys
import logging
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from code_reviewer import GitLabCodeReviewer, CodeReviewConfig, ReviewType

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Review a merge request example"""
    
    # Configuration from environment variables
    config = CodeReviewConfig(
        gitlab_mcp_server_url=os.getenv("GITLAB_MCP_SERVER_URL", "http://localhost:8080"),
        gitlab_token=os.getenv("GITLAB_TOKEN"),
        llm_api_key=os.getenv("LLM_API_KEY"),
        gitlab_base_url=os.getenv("GITLAB_BASE_URL"),  # Optional: for custom GitLab instances
        default_review_type=ReviewType.GENERAL,
        output_format="markdown"
    )
    
    # Validate configuration
    if not config.gitlab_token:
        logger.error("GITLAB_TOKEN environment variable is required")
        sys.exit(1)
    
    if not config.llm_api_key:
        logger.error("LLM_API_KEY environment variable is required")
        sys.exit(1)
    
    # Example project and merge request
    project_id = "your-group/your-project"  # Replace with your project
    merge_request_iid = 123  # Replace with your merge request IID
    
    try:
        # Create reviewer
        logger.info("Initializing GitLab Code Reviewer...")
        reviewer = GitLabCodeReviewer(config)
        
        # Review the merge request
        logger.info(f"Reviewing merge request #{merge_request_iid} in project {project_id}")
        reviews = reviewer.review_merge_request(
            project_id=project_id,
            merge_request_iid=merge_request_iid,
            review_type=ReviewType.GENERAL
        )
        
        # Format and display results
        output = reviewer.format_review_output(reviews)
        print(output)
        
        # Save to file
        output_file = f"mr_{merge_request_iid}_review.md"
        with open(output_file, 'w') as f:
            f.write(output)
        
        logger.info(f"Review saved to: {output_file}")
        
    except Exception as e:
        logger.error(f"Review failed: {e}")
        sys.exit(1)


def review_for_security():
    """Example: Review a merge request specifically for security issues"""
    
    config = CodeReviewConfig(
        gitlab_mcp_server_url=os.getenv("GITLAB_MCP_SERVER_URL", "http://localhost:8080"),
        gitlab_token=os.getenv("GITLAB_TOKEN"),
        llm_api_key=os.getenv("LLM_API_KEY"),
        gitlab_base_url=os.getenv("GITLAB_BASE_URL"),
        default_review_type=ReviewType.SECURITY,  # Focus on security
        output_format="markdown"
    )
    
    if not config.gitlab_token or not config.llm_api_key:
        logger.error("GITLAB_TOKEN and LLM_API_KEY environment variables are required")
        sys.exit(1)
    
    project_id = "your-group/your-project"
    merge_request_iid = 123
    
    try:
        reviewer = GitLabCodeReviewer(config)
        
        logger.info(f"Performing security review of MR #{merge_request_iid}")
        reviews = reviewer.review_merge_request(
            project_id=project_id,
            merge_request_iid=merge_request_iid,
            review_type=ReviewType.SECURITY
        )
        
        # Filter for high severity issues
        high_severity_reviews = [r for r in reviews if r.severity in ["HIGH", "CRITICAL"]]
        
        if high_severity_reviews:
            print("🚨 HIGH SEVERITY SECURITY ISSUES FOUND:")
            for review in high_severity_reviews:
                print(f"\nFile: {review.file_path}")
                print(f"Severity: {review.severity}")
                print(f"Issues: {review.review}")
                print("-" * 50)
        else:
            print("✅ No high severity security issues found")
        
        # Save full report
        output = reviewer.format_review_output(reviews)
        with open(f"security_review_mr_{merge_request_iid}.md", 'w') as f:
            f.write(output)
        
    except Exception as e:
        logger.error(f"Security review failed: {e}")
        sys.exit(1)


def review_multiple_instances():
    """Example: Review merge requests from different GitLab instances"""
    
    # List of different GitLab instances and their configurations
    instances = [
        {
            "name": "gitlab.com",
            "base_url": None,  # Default
            "token": os.getenv("GITLAB_TOKEN"),
            "project": "public-org/public-project",
            "mr_iid": 1
        },
        {
            "name": "Enterprise GitLab",
            "base_url": "https://gitlab.company.com",
            "token": os.getenv("ENTERPRISE_GITLAB_TOKEN"),
            "project": "internal/enterprise-project",
            "mr_iid": 2
        }
    ]
    
    llm_api_key = os.getenv("LLM_API_KEY")
    if not llm_api_key:
        logger.error("LLM_API_KEY environment variable is required")
        sys.exit(1)
    
    for instance in instances:
        if not instance["token"]:
            logger.warning(f"Skipping {instance['name']} - no token provided")
            continue
        
        try:
            config = CodeReviewConfig(
                gitlab_mcp_server_url=os.getenv("GITLAB_MCP_SERVER_URL", "http://localhost:8080"),
                gitlab_token=instance["token"],
                llm_api_key=llm_api_key,
                gitlab_base_url=instance["base_url"],
                default_review_type=ReviewType.CODE_QUALITY,
                output_format="markdown"
            )
            
            reviewer = GitLabCodeReviewer(config)
            
            logger.info(f"Reviewing MR from {instance['name']}")
            reviews = reviewer.review_merge_request(
                project_id=instance["project"],
                merge_request_iid=instance["mr_iid"]
            )
            
            output = reviewer.format_review_output(reviews)
            
            # Save with instance name
            filename = f"review_{instance['name'].replace(' ', '_').lower()}_mr_{instance['mr_iid']}.md"
            with open(filename, 'w') as f:
                f.write(output)
            
            logger.info(f"Review for {instance['name']} saved to: {filename}")
            
        except Exception as e:
            logger.error(f"Failed to review {instance['name']}: {e}")


if __name__ == "__main__":
    # Run the basic example
    main()
    
    # Uncomment to run other examples:
    # review_for_security()
    # review_multiple_instances() 
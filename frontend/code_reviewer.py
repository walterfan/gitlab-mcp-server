#!/usr/bin/env python3
"""
Code Reviewer - Main orchestrator for GitLab code review using MCP and LLM
Combines GitLab MCP server and LLM API for comprehensive code review
"""

import os
import sys
import json
import logging
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from datetime import datetime

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional for command-line usage

from mcp_client import GitLabMCPClient
from llm_client import LLMClient, ReviewRequest, ReviewType, ReviewResponse

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class CodeReviewConfig:
    """Configuration for code review"""
    gitlab_mcp_server_url: str
    gitlab_token: str
    llm_api_key: str
    llm_base_url: str = "https://api.deepseek.com"
    llm_model: str = "deepseek-chat"
    gitlab_base_url: Optional[str] = None
    default_review_type: ReviewType = ReviewType.GENERAL
    max_files_per_review: int = 10
    output_format: str = "markdown"  # markdown, json, text
    verify_ssl: bool = False  # SSL certificate verification
    ca_cert_file: Optional[str] = None  # Custom CA certificate file


class GitLabCodeReviewer:
    """Main code reviewer class"""
    
    def __init__(self, config: CodeReviewConfig):
        """Initialize the code reviewer"""
        self.config = config
        
        # Initialize clients
        self.gitlab_client = GitLabMCPClient(
            server_url=config.gitlab_mcp_server_url,
            gitlab_token=config.gitlab_token
        )
        
        self.llm_client = LLMClient(
            api_key=config.llm_api_key,
            base_url=config.llm_base_url,
            model=config.llm_model,
            verify_ssl=config.verify_ssl,
            ca_cert_file=config.ca_cert_file
        )
        
        # Initialize connections
        self._initialize_connections()
    
    def _initialize_connections(self):
        """Initialize connections to both services"""
        # Test GitLab MCP connection
        if not self.gitlab_client.health_check():
            raise Exception("Cannot connect to GitLab MCP Server")
        
        # Initialize MCP connection
        self.gitlab_client.initialize()
        logger.info("✅ Connected to GitLab MCP Server")
    
    def close(self):
        """Close connections"""
        if hasattr(self, 'llm_client'):
            self.llm_client.close()
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
    
    def review_file(self, project_id: str, file_path: str, ref: str = "main",
                   review_type: ReviewType = None, context: str = None) -> ReviewResponse:
        """Review a single file"""
        review_type = review_type or self.config.default_review_type
        
        # Get file content from GitLab
        file_content = self.gitlab_client.read_file(
            project_id=project_id,
            file_path=file_path,
            ref=ref,
            gitlab_base_url=self.config.gitlab_base_url
        )
        
        if not file_content:
            raise Exception(f"Failed to read file: {file_path}")
        
        # Extract actual code content (remove MCP response formatting)
        code_lines = file_content.split('\n')
        code_start = 0
        for i, line in enumerate(code_lines):
            if line.strip() and not line.startswith('File:'):
                code_start = i
                break
        
        actual_code = '\n'.join(code_lines[code_start:])
        
        # Detect language
        language = self._detect_language(file_path)
        
        # Create review request
        review_request = ReviewRequest(
            code=actual_code,
            file_path=file_path,
            language=language,
            review_type=review_type,
            context=context
        )
        
        # Get review from LLM
        return self.llm_client.review_code(review_request)
    
    def review_merge_request(self, project_id: str, merge_request_iid: int,
                           review_type: ReviewType = None) -> List[ReviewResponse]:
        """Review an entire merge request"""
        review_type = review_type or self.config.default_review_type
        
        # Get merge request information
        mr_content = self.gitlab_client.get_merge_request(
            project_id=project_id,
            merge_request_iid=merge_request_iid,
            include_changes=True,
            gitlab_base_url=self.config.gitlab_base_url
        )
        
        if not mr_content:
            raise Exception(f"Failed to get merge request: {merge_request_iid}")
        
        # Parse merge request content to extract changed files
        changed_files = self._extract_changed_files(mr_content)
        
        reviews = []
        
        # Review the merge request summary
        mr_request = ReviewRequest(
            code=mr_content,
            file_path=f"MR#{merge_request_iid}",
            review_type=ReviewType.GENERAL,
            context="Merge request overview"
        )
        
        reviews.append(self.llm_client.review_code(mr_request))
        
        # Review individual changed files
        for file_path in changed_files[:self.config.max_files_per_review]:
            try:
                file_review = self.review_file(
                    project_id=project_id,
                    file_path=file_path,
                    review_type=review_type,
                    context=f"File changed in MR#{merge_request_iid}"
                )
                reviews.append(file_review)
            except Exception as e:
                logger.error(f"Failed to review file {file_path}: {e}")
        
        return reviews
    
    def review_project_files(self, project_id: str, file_patterns: List[str] = None,
                           review_type: ReviewType = None, ref: str = "main") -> List[ReviewResponse]:
        """Review multiple files in a project"""
        review_type = review_type or self.config.default_review_type
        
        # Get file list
        file_list = self.gitlab_client.list_files(
            project_id=project_id,
            recursive=True,
            ref=ref,
            gitlab_base_url=self.config.gitlab_base_url
        )
        
        # Filter files based on patterns
        files_to_review = []
        if file_patterns:
            for file_info in file_list:
                if any(pattern in file_info for pattern in file_patterns):
                    # Extract file path from the listing
                    if " [file]" in file_info:
                        file_path = file_info.replace(" [file]", "").strip("- ")
                        files_to_review.append(file_path)
        else:
            # Review all code files
            code_extensions = ['.py', '.js', '.ts', '.java', '.cpp', '.c', '.go', '.rb', '.php']
            for file_info in file_list:
                if " [file]" in file_info:
                    file_path = file_info.replace(" [file]", "").strip("- ")
                    if any(file_path.endswith(ext) for ext in code_extensions):
                        files_to_review.append(file_path)
        
        # Limit number of files
        files_to_review = files_to_review[:self.config.max_files_per_review]
        
        # Review each file
        reviews = []
        for file_path in files_to_review:
            try:
                review = self.review_file(
                    project_id=project_id,
                    file_path=file_path,
                    ref=ref,
                    review_type=review_type,
                    context=f"Project file review"
                )
                reviews.append(review)
            except Exception as e:
                logger.error(f"Failed to review file {file_path}: {e}")
        
        return reviews
    
    def review_commit(self, project_id: str, commit_sha: str,
                     review_type: ReviewType = None) -> List[ReviewResponse]:
        """Review a specific commit"""
        review_type = review_type or self.config.default_review_type
        
        # Get commit information with diff
        commit_info = self.gitlab_client.get_commit(
            project_id=project_id,
            commit_sha=commit_sha,
            include_diff=True,
            gitlab_base_url=self.config.gitlab_base_url
        )
        
        if not commit_info:
            raise Exception(f"Failed to get commit: {commit_sha}")
        
        # Review the commit
        commit_request = ReviewRequest(
            code=commit_info,
            file_path=f"commit_{commit_sha[:8]}",
            review_type=review_type,
            context="Commit review with diff"
        )
        
        return [self.llm_client.review_code(commit_request)]
    
    def _extract_changed_files(self, mr_content: str) -> List[str]:
        """Extract changed files from merge request content"""
        changed_files = []
        lines = mr_content.split('\n')
        
        in_changes_section = False
        for line in lines:
            if "Changes:" in line:
                in_changes_section = True
                continue
            
            if in_changes_section:
                if line.startswith("- "):
                    file_path = line[2:].strip()
                    if file_path and not file_path.startswith("http"):
                        changed_files.append(file_path)
        
        return changed_files
    
    def _detect_language(self, file_path: str) -> str:
        """Detect programming language from file extension"""
        extension_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.java': 'java',
            '.cpp': 'cpp',
            '.c': 'c',
            '.cs': 'csharp',
            '.go': 'go',
            '.rb': 'ruby',
            '.php': 'php',
            '.swift': 'swift',
            '.kt': 'kotlin',
            '.rs': 'rust',
            '.scala': 'scala',
            '.sh': 'bash',
            '.sql': 'sql',
            '.html': 'html',
            '.css': 'css',
            '.xml': 'xml',
            '.json': 'json',
            '.yaml': 'yaml',
            '.yml': 'yaml',
            '.md': 'markdown'
        }
        
        for ext, lang in extension_map.items():
            if file_path.endswith(ext):
                return lang
        
        return 'text'
    
    def format_review_output(self, reviews: List[ReviewResponse]) -> str:
        """Format review output based on configuration"""
        if self.config.output_format == "json":
            return self._format_json_output(reviews)
        elif self.config.output_format == "markdown":
            return self._format_markdown_output(reviews)
        else:
            return self._format_text_output(reviews)
    
    def _format_json_output(self, reviews: List[ReviewResponse]) -> str:
        """Format reviews as JSON"""
        output = []
        for review in reviews:
            output.append({
                "file_path": review.file_path,
                "review_type": review.review_type.value,
                "severity": review.severity,
                "confidence": review.confidence,
                "review": review.review,
                "suggestions": review.suggestions
            })
        
        return json.dumps(output, indent=2)
    
    def _format_markdown_output(self, reviews: List[ReviewResponse]) -> str:
        """Format reviews as Markdown"""
        output = []
        output.append("# Code Review Report")
        output.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        output.append("")
        
        # Summary
        output.append("## Summary")
        output.append(f"Total files reviewed: {len(reviews)}")
        
        severity_counts = {}
        for review in reviews:
            severity_counts[review.severity] = severity_counts.get(review.severity, 0) + 1
        
        output.append("Severity distribution:")
        for severity, count in sorted(severity_counts.items()):
            output.append(f"- {severity}: {count}")
        output.append("")
        
        # Individual reviews
        output.append("## Detailed Reviews")
        for i, review in enumerate(reviews, 1):
            output.append(f"### {i}. {review.file_path}")
            output.append(f"**Type:** {review.review_type.value}")
            output.append(f"**Severity:** {review.severity}")
            output.append(f"**Confidence:** {review.confidence:.2f}")
            output.append("")
            output.append("**Review:**")
            output.append(review.review)
            output.append("")
            
            if review.suggestions:
                output.append("**Suggestions:**")
                for suggestion in review.suggestions:
                    output.append(f"- {suggestion}")
                output.append("")
            
            output.append("---")
            output.append("")
        
        return "\n".join(output)
    
    def _format_text_output(self, reviews: List[ReviewResponse]) -> str:
        """Format reviews as plain text"""
        output = []
        output.append("CODE REVIEW REPORT")
        output.append("=" * 50)
        output.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        output.append(f"Files reviewed: {len(reviews)}")
        output.append("")
        
        for i, review in enumerate(reviews, 1):
            output.append(f"{i}. {review.file_path}")
            output.append(f"   Type: {review.review_type.value}")
            output.append(f"   Severity: {review.severity}")
            output.append(f"   Confidence: {review.confidence:.2f}")
            output.append("")
            output.append("   Review:")
            for line in review.review.split('\n'):
                output.append(f"   {line}")
            output.append("")
            
            if review.suggestions:
                output.append("   Suggestions:")
                for suggestion in review.suggestions:
                    output.append(f"   - {suggestion}")
                output.append("")
            
            output.append("-" * 50)
            output.append("")
        
        return "\n".join(output)


def main():
    """Main function for command-line usage"""
    import argparse
    
    parser = argparse.ArgumentParser(description="GitLab Code Reviewer using MCP and LLM")
    parser.add_argument("--gitlab-mcp-server", default="http://localhost:8080",
                       help="GitLab MCP server URL")
    parser.add_argument("--gitlab-token", required=True,
                       help="GitLab personal access token")
    parser.add_argument("--llm-api-key", required=True,
                       help="LLM API key")
    parser.add_argument("--gitlab-base-url",
                       help="GitLab base URL (for custom instances)")
    parser.add_argument("--project-id", required=True,
                       help="GitLab project ID or path")
    parser.add_argument("--review-type", default="general",
                       choices=["general", "security", "performance", "best_practices", "bug_detection", "code_quality"],
                       help="Type of code review")
    parser.add_argument("--output-format", default="markdown",
                       choices=["markdown", "json", "text"],
                       help="Output format")
    
    # Review targets
    target_group = parser.add_mutually_exclusive_group(required=True)
    target_group.add_argument("--file", help="Review a single file")
    target_group.add_argument("--merge-request", type=int, help="Review a merge request")
    target_group.add_argument("--commit", help="Review a commit")
    target_group.add_argument("--project", action="store_true", help="Review project files")
    
    parser.add_argument("--ref", default="main", help="Git reference (branch/tag)")
    parser.add_argument("--file-patterns", nargs="*", help="File patterns to include")
    parser.add_argument("--output-file", help="Output file path")
    
    args = parser.parse_args()
    
    # Create configuration
    config = CodeReviewConfig(
        gitlab_mcp_server_url=args.gitlab_mcp_server,
        gitlab_token=args.gitlab_token,
        llm_api_key=args.llm_api_key,
        gitlab_base_url=args.gitlab_base_url,
        default_review_type=ReviewType(args.review_type),
        output_format=args.output_format
    )
    
    try:
        # Create reviewer
        reviewer = GitLabCodeReviewer(config)
        
        # Perform review based on target
        reviews = []
        if args.file:
            review = reviewer.review_file(args.project_id, args.file, args.ref)
            reviews = [review]
        elif args.merge_request:
            reviews = reviewer.review_merge_request(args.project_id, args.merge_request)
        elif args.commit:
            reviews = reviewer.review_commit(args.project_id, args.commit)
        elif args.project:
            reviews = reviewer.review_project_files(args.project_id, args.file_patterns, ref=args.ref)
        
        # Format output
        output = reviewer.format_review_output(reviews)
        
        # Write output
        if args.output_file:
            with open(args.output_file, 'w') as f:
                f.write(output)
            print(f"Review saved to: {args.output_file}")
        else:
            print(output)
            
    except Exception as e:
        logger.error(f"Review failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main() 
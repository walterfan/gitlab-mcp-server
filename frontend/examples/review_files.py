#!/usr/bin/env python3
"""
Example: Review individual files using MCP and LLM
This script demonstrates how to review specific files for different types of issues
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


def review_single_file():
    """Example: Review a single file for code quality"""
    
    config = CodeReviewConfig(
        gitlab_mcp_server_url=os.getenv("GITLAB_MCP_SERVER_URL", "http://localhost:8080"),
        gitlab_token=os.getenv("GITLAB_TOKEN"),
        llm_api_key=os.getenv("LLM_API_KEY"),
        gitlab_base_url=os.getenv("GITLAB_BASE_URL"),
        default_review_type=ReviewType.CODE_QUALITY,
        output_format="markdown"
    )
    
    if not config.gitlab_token or not config.llm_api_key:
        logger.error("GITLAB_TOKEN and LLM_API_KEY environment variables are required")
        sys.exit(1)
    
    # Configuration
    project_id = "your-group/your-project"  # Replace with your project
    file_path = "src/main.py"  # Replace with your file path
    ref = "main"  # Branch or tag
    
    try:
        reviewer = GitLabCodeReviewer(config)
        
        logger.info(f"Reviewing file: {file_path}")
        review = reviewer.review_file(
            project_id=project_id,
            file_path=file_path,
            ref=ref,
            review_type=ReviewType.CODE_QUALITY
        )
        
        # Display results
        print(f"📁 File: {review.file_path}")
        print(f"🔍 Review Type: {review.review_type.value}")
        print(f"⚠️  Severity: {review.severity}")
        print(f"📊 Confidence: {review.confidence:.2f}")
        print(f"\n📝 Review:")
        print(review.review)
        
        if review.suggestions:
            print(f"\n💡 Suggestions:")
            for suggestion in review.suggestions:
                print(f"  - {suggestion}")
        
        # Save to file
        output = reviewer.format_review_output([review])
        with open(f"file_review_{file_path.replace('/', '_')}.md", 'w') as f:
            f.write(output)
        
    except Exception as e:
        logger.error(f"Review failed: {e}")
        sys.exit(1)


def review_for_performance():
    """Example: Review a file specifically for performance issues"""
    
    config = CodeReviewConfig(
        gitlab_mcp_server_url=os.getenv("GITLAB_MCP_SERVER_URL", "http://localhost:8080"),
        gitlab_token=os.getenv("GITLAB_TOKEN"),
        llm_api_key=os.getenv("LLM_API_KEY"),
        gitlab_base_url=os.getenv("GITLAB_BASE_URL"),
        default_review_type=ReviewType.PERFORMANCE,
        output_format="text"
    )
    
    if not config.gitlab_token or not config.llm_api_key:
        logger.error("GITLAB_TOKEN and LLM_API_KEY environment variables are required")
        sys.exit(1)
    
    project_id = "your-group/your-project"
    file_path = "src/algorithms.py"  # Typically a file with algorithms
    
    try:
        reviewer = GitLabCodeReviewer(config)
        
        logger.info(f"Analyzing performance of: {file_path}")
        review = reviewer.review_file(
            project_id=project_id,
            file_path=file_path,
            review_type=ReviewType.PERFORMANCE,
            context="Focus on algorithmic complexity and optimization opportunities"
        )
        
        print("🚀 PERFORMANCE ANALYSIS")
        print("=" * 50)
        print(f"File: {review.file_path}")
        print(f"Severity: {review.severity}")
        print(f"Analysis: {review.review}")
        
        # Extract performance recommendations
        performance_suggestions = [s for s in review.suggestions if any(
            keyword in s.lower() for keyword in ['optimize', 'performance', 'slow', 'fast', 'memory', 'cpu']
        )]
        
        if performance_suggestions:
            print("\n🔧 PERFORMANCE RECOMMENDATIONS:")
            for suggestion in performance_suggestions:
                print(f"  • {suggestion}")
        
    except Exception as e:
        logger.error(f"Performance analysis failed: {e}")
        sys.exit(1)


def review_multiple_files():
    """Example: Review multiple files with different review types"""
    
    config = CodeReviewConfig(
        gitlab_mcp_server_url=os.getenv("GITLAB_MCP_SERVER_URL", "http://localhost:8080"),
        gitlab_token=os.getenv("GITLAB_TOKEN"),
        llm_api_key=os.getenv("LLM_API_KEY"),
        gitlab_base_url=os.getenv("GITLAB_BASE_URL"),
        output_format="json"
    )
    
    if not config.gitlab_token or not config.llm_api_key:
        logger.error("GITLAB_TOKEN and LLM_API_KEY environment variables are required")
        sys.exit(1)
    
    project_id = "your-group/your-project"
    
    # Files to review with specific focus areas
    files_to_review = [
        {
            "path": "src/auth.py",
            "review_type": ReviewType.SECURITY,
            "context": "Authentication and authorization code"
        },
        {
            "path": "src/database.py",
            "review_type": ReviewType.PERFORMANCE,
            "context": "Database operations and queries"
        },
        {
            "path": "src/utils.py",
            "review_type": ReviewType.BEST_PRACTICES,
            "context": "Utility functions and helper code"
        },
        {
            "path": "src/main.py",
            "review_type": ReviewType.BUG_DETECTION,
            "context": "Main application logic"
        }
    ]
    
    try:
        reviewer = GitLabCodeReviewer(config)
        all_reviews = []
        
        for file_config in files_to_review:
            try:
                logger.info(f"Reviewing {file_config['path']} for {file_config['review_type'].value}")
                
                review = reviewer.review_file(
                    project_id=project_id,
                    file_path=file_config["path"],
                    review_type=file_config["review_type"],
                    context=file_config["context"]
                )
                
                all_reviews.append(review)
                
                # Show immediate feedback
                status = "🔴" if review.severity in ["HIGH", "CRITICAL"] else "🟡" if review.severity == "MEDIUM" else "🟢"
                print(f"{status} {file_config['path']}: {review.severity}")
                
            except Exception as e:
                logger.error(f"Failed to review {file_config['path']}: {e}")
        
        # Generate combined report
        if all_reviews:
            output = reviewer.format_review_output(all_reviews)
            
            # Save as JSON
            with open("multi_file_review.json", 'w') as f:
                f.write(output)
            
            logger.info("Multi-file review saved to: multi_file_review.json")
            
            # Summary
            print("\n📊 REVIEW SUMMARY")
            print("=" * 30)
            severity_counts = {}
            for review in all_reviews:
                severity_counts[review.severity] = severity_counts.get(review.severity, 0) + 1
            
            for severity, count in sorted(severity_counts.items()):
                print(f"{severity}: {count} files")
    
    except Exception as e:
        logger.error(f"Multi-file review failed: {e}")
        sys.exit(1)


def review_project_files():
    """Example: Review all Python files in a project"""
    
    config = CodeReviewConfig(
        gitlab_mcp_server_url=os.getenv("GITLAB_MCP_SERVER_URL", "http://localhost:8080"),
        gitlab_token=os.getenv("GITLAB_TOKEN"),
        llm_api_key=os.getenv("LLM_API_KEY"),
        gitlab_base_url=os.getenv("GITLAB_BASE_URL"),
        default_review_type=ReviewType.GENERAL,
        max_files_per_review=5,  # Limit to avoid API rate limits
        output_format="markdown"
    )
    
    if not config.gitlab_token or not config.llm_api_key:
        logger.error("GITLAB_TOKEN and LLM_API_KEY environment variables are required")
        sys.exit(1)
    
    project_id = "your-group/your-project"
    file_patterns = [".py", ".js", ".ts"]  # File patterns to include
    
    try:
        reviewer = GitLabCodeReviewer(config)
        
        logger.info(f"Reviewing project files matching patterns: {file_patterns}")
        reviews = reviewer.review_project_files(
            project_id=project_id,
            file_patterns=file_patterns,
            review_type=ReviewType.GENERAL
        )
        
        if reviews:
            print(f"📋 Reviewed {len(reviews)} files")
            
            # Show quick summary
            for review in reviews:
                status = "❌" if review.severity in ["HIGH", "CRITICAL"] else "⚠️" if review.severity == "MEDIUM" else "✅"
                print(f"{status} {review.file_path} ({review.severity})")
            
            # Save full report
            output = reviewer.format_review_output(reviews)
            with open("project_review.md", 'w') as f:
                f.write(output)
            
            logger.info("Project review saved to: project_review.md")
        else:
            print("No files found matching the specified patterns")
    
    except Exception as e:
        logger.error(f"Project review failed: {e}")
        sys.exit(1)


def main():
    """Main function to run examples"""
    import argparse
    
    parser = argparse.ArgumentParser(description="File review examples")
    parser.add_argument("--example", choices=[
        "single", "performance", "multiple", "project"
    ], default="single", help="Example to run")
    
    args = parser.parse_args()
    
    if args.example == "single":
        review_single_file()
    elif args.example == "performance":
        review_for_performance()
    elif args.example == "multiple":
        review_multiple_files()
    elif args.example == "project":
        review_project_files()


if __name__ == "__main__":
    main() 
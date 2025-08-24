#!/usr/bin/env python3
"""
Flask Web App for GitLab MCP Code Reviewer
Provides a simple web interface for code reviews using DeepSeek API
"""

import os
import logging
from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
from datetime import datetime
import markdown
from dotenv import load_dotenv

from code_reviewer import GitLabCodeReviewer, CodeReviewConfig, ReviewType
from llm_client import ReviewResponse

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'gitlab-mcp-code-reviewer-secret-key')

# Global configuration
DEFAULT_CONFIG = {
    'gitlab_mcp_server_url': os.getenv('GITLAB_MCP_SERVER_URL', 'http://localhost:8080'),
    'gitlab_token': os.getenv('GITLAB_TOKEN', ''),
    'llm_api_key': os.getenv('LLM_API_KEY', ''),
    'llm_base_url': os.getenv('LLM_BASE_URL', 'https://api.deepseek.com'),
    'llm_model': os.getenv('LLM_MODEL', 'deepseek-chat'),
    'gitlab_base_url': os.getenv('GITLAB_BASE_URL', ''),
    'max_files_per_review': int(os.getenv('MAX_FILES_PER_REVIEW', '10')),
    'verify_ssl': os.getenv('VERIFY_SSL', 'true').lower() != 'false',
    'ca_cert_file': os.getenv('CA_CERT_FILE') or os.getenv('SSL_CERT_FILE') or os.getenv('CA_BUNDLE')
}

def create_reviewer_config(form_data=None):
    """Create reviewer configuration from form data or environment"""
    config_data = DEFAULT_CONFIG.copy()
    
    if form_data:
        # Override with form data if provided
        config_data.update({
            'gitlab_token': form_data.get('gitlab_token', config_data['gitlab_token']),
            'llm_api_key': form_data.get('llm_api_key', config_data['llm_api_key']),
            'llm_base_url': form_data.get('llm_base_url', config_data['llm_base_url']),
            'llm_model': form_data.get('llm_model', config_data['llm_model']),
            'gitlab_base_url': form_data.get('gitlab_base_url', config_data['gitlab_base_url']),
            'verify_ssl': form_data.get('verify_ssl', config_data['verify_ssl']),
            'ca_cert_file': form_data.get('ca_cert_file', config_data['ca_cert_file']),
        })

    return CodeReviewConfig(
        gitlab_mcp_server_url=config_data['gitlab_mcp_server_url'],
        gitlab_token=config_data['gitlab_token'],
        llm_api_key=config_data['llm_api_key'],
        llm_base_url=config_data['llm_base_url'],
        llm_model=config_data['llm_model'],
        gitlab_base_url=config_data['gitlab_base_url'] if config_data['gitlab_base_url'] else None,
        default_review_type=ReviewType.GENERAL,
        max_files_per_review=config_data['max_files_per_review'],
        output_format="markdown",
        verify_ssl=config_data['verify_ssl'],
        ca_cert_file=config_data['ca_cert_file'] if config_data['ca_cert_file'] else None
    )

def validate_config(config):
    """Validate that required configuration is present"""
    errors = []
    
    if not config.gitlab_token:
        errors.append("GitLab token is required")
    
    if not config.llm_api_key:
        errors.append("LLM API key is required")
    
    return errors

@app.route('/')
def index():
    """Main page with review options"""
    return render_template('index.html', config=DEFAULT_CONFIG)

@app.route('/file-review')
def file_review_form():
    """File review form"""
    return render_template('file_review.html', 
                         config=DEFAULT_CONFIG,
                         review_types=[(rt.value, rt.value.replace('_', ' ').title()) for rt in ReviewType])

@app.route('/merge-request-review')
def merge_request_review_form():
    """Merge request review form"""
    return render_template('merge_request_review.html',
                         config=DEFAULT_CONFIG,
                         review_types=[(rt.value, rt.value.replace('_', ' ').title()) for rt in ReviewType])

@app.route('/project-review')
def project_review_form():
    """Project review form"""
    return render_template('project_review.html',
                         config=DEFAULT_CONFIG,
                         review_types=[(rt.value, rt.value.replace('_', ' ').title()) for rt in ReviewType])

@app.route('/api/review-file', methods=['POST'])
def api_review_file():
    """API endpoint to review a single file"""
    try:
        # Get form data
        form_data = request.get_json() if request.is_json else request.form
        
        # Create configuration
        config = create_reviewer_config(form_data)
        
        # Validate configuration
        errors = validate_config(config)
        if errors:
            return jsonify({'success': False, 'errors': errors}), 400
        
        # Extract parameters
        project_id = form_data.get('project_id', '').strip()
        file_path = form_data.get('file_path', '').strip()
        ref = form_data.get('ref', 'main').strip()
        review_type = ReviewType(form_data.get('review_type', 'general'))
        context = form_data.get('context', '').strip()
        
        if not project_id or not file_path:
            return jsonify({'success': False, 'errors': ['Project ID and file path are required']}), 400
        
        # Create reviewer and perform review
        reviewer = GitLabCodeReviewer(config)
        review = reviewer.review_file(
            project_id=project_id,
            file_path=file_path,
            ref=ref,
            review_type=review_type,
            context=context if context else None
        )
        
        # Format response
        response = {
            'success': True,
            'review': {
                'file_path': review.file_path,
                'review_type': review.review_type.value,
                'severity': review.severity,
                'confidence': review.confidence,
                'review_text': review.review,
                'suggestions': review.suggestions,
                'timestamp': datetime.now().isoformat()
            }
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"File review failed: {e}")
        return jsonify({'success': False, 'errors': [str(e)]}), 500

@app.route('/api/review-merge-request', methods=['POST'])
def api_review_merge_request():
    """API endpoint to review a merge request"""
    try:
        # Get form data
        form_data = request.get_json() if request.is_json else request.form
        
        # Create configuration
        config = create_reviewer_config(form_data)
        
        # Validate configuration
        errors = validate_config(config)
        if errors:
            return jsonify({'success': False, 'errors': errors}), 400
        
        # Extract parameters
        project_id = form_data.get('project_id', '').strip()
        merge_request_iid = form_data.get('merge_request_iid', '').strip()
        review_type = ReviewType(form_data.get('review_type', 'general'))
        
        if not project_id or not merge_request_iid:
            return jsonify({'success': False, 'errors': ['Project ID and merge request IID are required']}), 400
        
        try:
            merge_request_iid = int(merge_request_iid)
        except ValueError:
            return jsonify({'success': False, 'errors': ['Merge request IID must be a number']}), 400
        
        # Create reviewer and perform review
        reviewer = GitLabCodeReviewer(config)
        reviews = reviewer.review_merge_request(
            project_id=project_id,
            merge_request_iid=merge_request_iid,
            review_type=review_type
        )
        
        # Format response
        response = {
            'success': True,
            'reviews': [{
                'file_path': review.file_path,
                'review_type': review.review_type.value,
                'severity': review.severity,
                'confidence': review.confidence,
                'review_text': review.review,
                'suggestions': review.suggestions
            } for review in reviews],
            'summary': {
                'total_files': len(reviews),
                'high_severity': len([r for r in reviews if r.severity in ['HIGH', 'CRITICAL']]),
                'medium_severity': len([r for r in reviews if r.severity == 'MEDIUM']),
                'low_severity': len([r for r in reviews if r.severity == 'LOW']),
                'avg_confidence': sum(r.confidence for r in reviews) / len(reviews) if reviews else 0
            },
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Merge request review failed: {e}")
        return jsonify({'success': False, 'errors': [str(e)]}), 500

@app.route('/api/review-project', methods=['POST'])
def api_review_project():
    """API endpoint to review project files"""
    try:
        # Get form data
        form_data = request.get_json() if request.is_json else request.form
        
        # Create configuration
        config = create_reviewer_config(form_data)
        
        # Validate configuration
        errors = validate_config(config)
        if errors:
            return jsonify({'success': False, 'errors': errors}), 400
        
        # Extract parameters
        project_id = form_data.get('project_id', '').strip()
        ref = form_data.get('ref', 'main').strip()
        review_type = ReviewType(form_data.get('review_type', 'general'))
        file_patterns = form_data.get('file_patterns', '').strip()
        
        if not project_id:
            return jsonify({'success': False, 'errors': ['Project ID is required']}), 400
        
        # Parse file patterns
        patterns = [p.strip() for p in file_patterns.split(',') if p.strip()] if file_patterns else None
        
        # Create reviewer and perform review
        reviewer = GitLabCodeReviewer(config)
        reviews = reviewer.review_project_files(
            project_id=project_id,
            file_patterns=patterns,
            review_type=review_type,
            ref=ref
        )
        
        # Format response
        response = {
            'success': True,
            'reviews': [{
                'file_path': review.file_path,
                'review_type': review.review_type.value,
                'severity': review.severity,
                'confidence': review.confidence,
                'review_text': review.review,
                'suggestions': review.suggestions
            } for review in reviews],
            'summary': {
                'total_files': len(reviews),
                'high_severity': len([r for r in reviews if r.severity in ['HIGH', 'CRITICAL']]),
                'medium_severity': len([r for r in reviews if r.severity == 'MEDIUM']),
                'low_severity': len([r for r in reviews if r.severity == 'LOW']),
                'avg_confidence': sum(r.confidence for r in reviews) / len(reviews) if reviews else 0
            },
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Project review failed: {e}")
        return jsonify({'success': False, 'errors': [str(e)]}), 500

@app.route('/api/health')
def api_health():
    """Health check endpoint"""
    try:
        # Check if we can create a basic config
        config = create_reviewer_config()
        
        # Test MCP server connection if tokens are available
        status = {'mcp_server': 'unknown', 'configuration': 'missing'}
        
        if config.gitlab_token and config.llm_api_key:
            try:
                from mcp_client import GitLabMCPClient
                client = GitLabMCPClient(config.gitlab_mcp_server_url, config.gitlab_token)
                if client.health_check():
                    status['mcp_server'] = 'connected'
                    status['configuration'] = 'valid'
                else:
                    status['mcp_server'] = 'disconnected'
            except Exception as e:
                status['mcp_server'] = 'error'
                status['error'] = str(e)
        
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'services': status
        })
        
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/settings')
def settings():
    """Settings page"""
    return render_template('settings.html', config=DEFAULT_CONFIG)

@app.route('/help')
def help_page():
    """Help page"""
    return render_template('help.html')

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', 
                         error_code=404, 
                         error_message="Page not found"), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('error.html', 
                         error_code=500, 
                         error_message="Internal server error"), 500

if __name__ == '__main__':
    # Check if basic configuration is available
    if not DEFAULT_CONFIG['gitlab_token'] or not DEFAULT_CONFIG['llm_api_key']:
        print("⚠️  Warning: GitLab token and/or LLM API key not configured")
        print("Set environment variables GITLAB_TOKEN and LLM_API_KEY")
        print("You can also configure them through the web interface")
    
    # Start the Flask app
    port = int(os.getenv('FLASK_PORT', 3000))  # Changed from 5000 to avoid macOS AirPlay conflict
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    print(f"🚀 Starting GitLab MCP Code Reviewer Web App on port {port}")
    print(f"📱 Open your browser to: http://localhost:{port}")
    
    app.run(host='0.0.0.0', port=port, debug=debug) 
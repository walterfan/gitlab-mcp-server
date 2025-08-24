#!/usr/bin/env python3
"""
LLM API Client - Python client for various LLM APIs
Provides code review capabilities using language models (DeepSeek, OpenAI, etc.)
"""

import json
import httpx
import logging
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from enum import Enum

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReviewType(Enum):
    """Types of code reviews"""
    GENERAL = "general"
    SECURITY = "security"
    PERFORMANCE = "performance"
    BEST_PRACTICES = "best_practices"
    BUG_DETECTION = "bug_detection"
    CODE_QUALITY = "code_quality"


@dataclass
class ReviewRequest:
    """Code review request structure"""
    code: str
    file_path: str
    language: Optional[str] = None
    review_type: ReviewType = ReviewType.GENERAL
    context: Optional[str] = None
    max_tokens: int = 2000
    temperature: float = 0.1


@dataclass
class ReviewResponse:
    """Code review response structure"""
    review: str
    suggestions: List[str]
    severity: str
    confidence: float
    file_path: str
    review_type: ReviewType


class LLMClient:
    """Client for various LLM APIs (DeepSeek, OpenAI, etc.)"""

    def __init__(self, api_key: str, base_url: str = "https://api.deepseek.com", model: str = "deepseek-chat", 
                 timeout: int = 60, verify_ssl: bool = False, ca_cert_file: Optional[str] = None):
        """
        Initialize LLM API client
        
        Args:
            api_key: LLM API key
            base_url: LLM API base URL
            model: LLM model to use
            timeout: Request timeout in seconds
            verify_ssl: Whether to verify SSL certificates (default: True)
            ca_cert_file: Path to custom CA certificate file (optional)
        """
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.model = model
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self.ca_cert_file = ca_cert_file
        
        # Set up headers
        self.headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
            'User-Agent': 'LLM-Python-Client/1.0'
        }
        
        # Configure SSL verification
        if not verify_ssl:
            # Disable SSL verification
            self.client = httpx.Client(verify=False, headers=self.headers)
        elif ca_cert_file:
            # Use custom CA certificate file
            self.client = httpx.Client(verify=ca_cert_file, headers=self.headers)
        else:
            # Use default system certificates
            self.client = httpx.Client(verify=True, headers=self.headers)
    
    def _make_request(self, endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Make a request to the LLM API"""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        try:
            response = self.client.post(url, json=data, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except httpx.RequestError as e:
            logger.error(f"LLM API request failed: {e}")
            raise
        except httpx.HTTPStatusError as e:
            logger.error(f"LLM API returned error status: {e}")
            raise
    
    def _get_review_prompt(self, request: ReviewRequest) -> str:
        """Generate review prompt based on request type"""
        base_prompt = f"""
Please review the following code from file: {request.file_path}

Code:
```{request.language or 'text'}
{request.code}
```
"""
        
        if request.context:
            base_prompt += f"\nContext: {request.context}\n"
        
        review_prompts = {
            ReviewType.GENERAL: """
Provide a comprehensive code review focusing on:
1. Code structure and organization
2. Readability and maintainability
3. Potential bugs or issues
4. Suggestions for improvement

Please provide specific, actionable feedback.
""",
            ReviewType.SECURITY: """
Perform a security-focused code review looking for:
1. Security vulnerabilities
2. Input validation issues
3. Authentication and authorization flaws
4. Data exposure risks
5. Injection attacks possibilities

Rate the severity of any issues found (LOW, MEDIUM, HIGH, CRITICAL).
""",
            ReviewType.PERFORMANCE: """
Analyze the code for performance issues:
1. Algorithmic complexity
2. Memory usage
3. Resource management
4. Optimization opportunities
5. Bottlenecks

Provide specific performance improvement suggestions.
""",
            ReviewType.BEST_PRACTICES: """
Review the code against best practices:
1. Code style and conventions
2. Design patterns usage
3. Error handling
4. Documentation
5. Testing considerations

Suggest improvements to follow best practices.
""",
            ReviewType.BUG_DETECTION: """
Focus on finding potential bugs:
1. Logic errors
2. Edge cases not handled
3. Null pointer exceptions
4. Race conditions
5. Off-by-one errors

Explain each potential bug and how to fix it.
""",
            ReviewType.CODE_QUALITY: """
Assess code quality focusing on:
1. Code complexity
2. Maintainability
3. Testability
4. Reusability
5. Documentation quality

Provide a quality score and improvement recommendations.
"""
        }

        return base_prompt + review_prompts[request.review_type]

    def _parse_review_response(self, response_text: str, request: ReviewRequest) -> ReviewResponse:
        """Parse the review response from LLM API"""
        # Extract suggestions (lines starting with numbers or bullet points)
        suggestions = []
        lines = response_text.split('\n')
        
        for line in lines:
            line = line.strip()
            if line and (line.startswith(('-', '*', '•')) or 
                        any(line.startswith(f"{i}.") for i in range(1, 10))):
                suggestions.append(line)
        
        # Determine severity based on keywords
        severity = "LOW"
        severity_keywords = {
            "CRITICAL": ["critical", "severe", "dangerous", "security risk"],
            "HIGH": ["high", "major", "important", "significant"],
            "MEDIUM": ["medium", "moderate", "considerable"],
            "LOW": ["low", "minor", "small"]
        }
        
        response_lower = response_text.lower()
        for sev, keywords in severity_keywords.items():
            if any(keyword in response_lower for keyword in keywords):
                severity = sev
                break
        
        # Calculate confidence based on response quality
        confidence = 0.8  # Default confidence
        if len(suggestions) > 3:
            confidence += 0.1
        if any(word in response_lower for word in ["recommend", "suggest", "should", "must"]):
            confidence += 0.05
        
        confidence = min(confidence, 1.0)
        
        return ReviewResponse(
            review=response_text,
            suggestions=suggestions,
            severity=severity,
            confidence=confidence,
            file_path=request.file_path,
            review_type=request.review_type
        )
    
    def review_code(self, request: ReviewRequest) -> ReviewResponse:
        """Review code using LLM API"""
        prompt = self._get_review_prompt(request)
        
        api_request = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are an expert code reviewer. Provide detailed, constructive feedback on code quality, potential issues, and improvement suggestions."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
            "stream": False
        }
        
        try:
            response = self._make_request("chat/completions", api_request)
            
            if 'choices' in response and len(response['choices']) > 0:
                review_text = response['choices'][0]['message']['content']
                return self._parse_review_response(review_text, request)
            else:
                raise Exception("No response from LLM API")
                
        except Exception as e:
            logger.error(f"Code review failed: {e}")
            raise
    
    def review_merge_request(self, mr_content: str, file_changes: List[str]) -> List[ReviewResponse]:
        """Review an entire merge request"""
        reviews = []
        
        # Review the overall merge request
        mr_request = ReviewRequest(
            code=mr_content,
            file_path="merge_request",
            review_type=ReviewType.GENERAL,
            context="This is a merge request summary"
        )
        
        reviews.append(self.review_code(mr_request))
        
        # Review individual file changes
        for change in file_changes:
            if change.strip():
                # Extract file path from change description
                file_path = "unknown"
                if change.startswith("- "):
                    file_path = change[2:].split()[0]
                
                # Determine language from file extension
                language = self._detect_language(file_path)
                
                change_request = ReviewRequest(
                    code=change,
                    file_path=file_path,
                    language=language,
                    review_type=ReviewType.CODE_QUALITY
                )
                
                reviews.append(self.review_code(change_request))
        
        return reviews
    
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
    
    def batch_review(self, requests: List[ReviewRequest]) -> List[ReviewResponse]:
        """Review multiple files in batch"""
        reviews = []
        
        for request in requests:
            try:
                review = self.review_code(request)
                reviews.append(review)
            except Exception as e:
                logger.error(f"Failed to review {request.file_path}: {e}")
                # Create error response
                error_review = ReviewResponse(
                    review=f"Review failed: {str(e)}",
                    suggestions=[],
                    severity="ERROR",
                    confidence=0.0,
                    file_path=request.file_path,
                    review_type=request.review_type
                )
                reviews.append(error_review)
        
        return reviews
    
    def close(self):
        """Close the HTTP client"""
        self.client.close()
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
    
    def generate_summary(self, reviews: List[ReviewResponse]) -> str:
        """Generate a summary of multiple reviews"""
        if not reviews:
            return "No reviews to summarize."
        
        # Count severity levels
        severity_counts = {}
        for review in reviews:
            severity_counts[review.severity] = severity_counts.get(review.severity, 0) + 1
        
        # Generate summary
        summary = f"Code Review Summary ({len(reviews)} files reviewed)\n"
        summary += "=" * 50 + "\n\n"
        
        if severity_counts:
            summary += "Severity Distribution:\n"
            for severity, count in sorted(severity_counts.items()):
                summary += f"  {severity}: {count} files\n"
            summary += "\n"
        
        # Top suggestions
        all_suggestions = []
        for review in reviews:
            all_suggestions.extend(review.suggestions)
        
        if all_suggestions:
            summary += "Key Recommendations:\n"
            # Take first 5 suggestions
            for i, suggestion in enumerate(all_suggestions[:5], 1):
                summary += f"  {i}. {suggestion}\n"
            summary += "\n"
        
        # Average confidence
        avg_confidence = sum(review.confidence for review in reviews) / len(reviews)
        summary += f"Average Confidence: {avg_confidence:.2f}\n\n"
        
        return summary


if __name__ == "__main__":
    # Example usage
    import os
    
    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        print("Error: LLM_API_KEY environment variable is required")
        exit(1)
    
    # Test code review
    test_code = """
def calculate_fibonacci(n):
    if n <= 1:
        return n
    return calculate_fibonacci(n-1) + calculate_fibonacci(n-2)

# Usage
result = calculate_fibonacci(10)
print(result)
"""
    
    request = ReviewRequest(
        code=test_code,
        file_path="fibonacci.py",
        language="python",
        review_type=ReviewType.PERFORMANCE
    )
    
    try:
        with LLMClient(api_key) as client:
            review = client.review_code(request)
            print(f"Review for {review.file_path}:")
            print(f"Severity: {review.severity}")
            print(f"Confidence: {review.confidence}")
            print(f"Review: {review.review}")
            print(f"Suggestions: {review.suggestions}")
    except Exception as e:
        print(f"Error: {e}") 
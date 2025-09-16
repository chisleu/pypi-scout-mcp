"""
Source Code Fetcher Module

Handles fetching source code from repositories (GitHub, GitLab, etc.) with security safeguards.
Provides safe access to repository files for AST analysis.
"""

import requests
import json
import re
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse

# --- Security Configuration ---

# Allowed repository hosts (security measure)
ALLOWED_HOSTS = {
    'github.com',
    'gitlab.com',
    'bitbucket.org'
}

# File size limits (security measure)
MAX_FILE_SIZE = 1024 * 1024  # 1MB max per file
MAX_TOTAL_SIZE = 5 * 1024 * 1024  # 5MB max total per request

# Request timeouts (security measure)
REQUEST_TIMEOUT = 15  # seconds

# GitHub API configuration
GITHUB_API_BASE = "https://api.github.com"
GITHUB_RAW_BASE = "https://raw.githubusercontent.com"

# --- Helper Functions ---

def validate_repository_url(url: str) -> bool:
    """
    Validate that a repository URL is from an allowed host.
    
    Args:
        url: Repository URL to validate
        
    Returns:
        True if URL is safe to access, False otherwise
    """
    try:
        parsed = urlparse(url.lower())
        return parsed.netloc in ALLOWED_HOSTS
    except Exception:
        return False

def extract_github_info(url: str) -> Optional[Tuple[str, str]]:
    """
    Extract owner and repository name from GitHub URL.
    
    Args:
        url: GitHub repository URL
        
    Returns:
        Tuple of (owner, repo) or None if invalid
    """
    try:
        # Handle various GitHub URL formats
        patterns = [
            r'github\.com[:/]([^/]+)/([^/\.]+)(?:\.git)?/?$',
            r'github\.com[:/]([^/]+)/([^/]+)/tree/.*$',
            r'github\.com[:/]([^/]+)/([^/]+)/blob/.*$'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url.lower())
            if match:
                owner, repo = match.groups()
                # Clean up common suffixes
                repo = repo.rstrip('.git')
                return owner, repo
        
        return None
    except Exception:
        return None

def get_github_auth_headers(token: Optional[str] = None) -> Dict[str, str]:
    """
    Get GitHub API headers with optional authentication.
    
    Args:
        token: Optional GitHub token for authentication
        
    Returns:
        Headers dictionary for GitHub API requests
    """
    headers = {
        'Accept': 'application/vnd.github.v3+json',
        'User-Agent': 'PyPI-Scout/1.0'
    }
    
    if token:
        headers['Authorization'] = f'token {token}'
    
    return headers

# --- Repository Information Functions ---

def get_repository_info(repo_url: str, github_token: Optional[str] = None) -> Dict:
    """
    Get basic repository information from GitHub API.
    
    Args:
        repo_url: Repository URL
        github_token: Optional GitHub authentication token
        
    Returns:
        Dictionary with repository information
    """
    if not validate_repository_url(repo_url):
        return {'error': 'Repository URL not from allowed host'}
    
    github_info = extract_github_info(repo_url)
    if not github_info:
        return {'error': 'Unable to parse GitHub repository URL'}
    
    owner, repo = github_info
    
    try:
        url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}"
        headers = get_github_auth_headers(github_token)
        
        response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
        
        if response.status_code == 404:
            return {'error': f'Repository {owner}/{repo} not found or not accessible'}
        elif response.status_code == 403:
            return {'error': 'GitHub API rate limit exceeded or access denied'}
        elif response.status_code != 200:
            return {'error': f'GitHub API error: HTTP {response.status_code}'}
        
        data = response.json()
        
        return {
            'owner': owner,
            'repo': repo,
            'full_name': data.get('full_name', f'{owner}/{repo}'),
            'description': data.get('description', ''),
            'language': data.get('language', ''),
            'default_branch': data.get('default_branch', 'main'),
            'size': data.get('size', 0),
            'private': data.get('private', False)
        }
        
    except requests.exceptions.RequestException as e:
        return {'error': f'Network error accessing GitHub API: {str(e)}'}
    except Exception as e:
        return {'error': f'Unexpected error: {str(e)}'}

def list_python_files(repo_url: str, github_token: Optional[str] = None, max_files: int = 20) -> Dict:
    """
    List Python files in a repository.
    
    Args:
        repo_url: Repository URL
        github_token: Optional GitHub authentication token  
        max_files: Maximum number of files to return
        
    Returns:
        Dictionary with list of Python files
    """
    if not validate_repository_url(repo_url):
        return {'error': 'Repository URL not from allowed host'}
    
    github_info = extract_github_info(repo_url)
    if not github_info:
        return {'error': 'Unable to parse GitHub repository URL'}
    
    owner, repo = github_info
    
    try:
        # Get repository info first to get default branch
        repo_info = get_repository_info(repo_url, github_token)
        if 'error' in repo_info:
            return repo_info
        
        default_branch = repo_info.get('default_branch', 'main')
        
        # Use GitHub API to get repository tree
        url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/git/trees/{default_branch}?recursive=1"
        headers = get_github_auth_headers(github_token)
        
        response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
        
        if response.status_code != 200:
            return {'error': f'Unable to fetch file list: HTTP {response.status_code}'}
        
        data = response.json()
        tree = data.get('tree', [])
        
        # Filter for Python files
        python_files = []
        for item in tree:
            if item.get('type') == 'blob':  # Regular file
                path = item.get('path', '')
                if path.endswith('.py'):
                    python_files.append({
                        'path': path,
                        'size': item.get('size', 0),
                        'sha': item.get('sha', '')
                    })
        
        # Sort by path and limit results
        python_files.sort(key=lambda x: x['path'])
        limited_files = python_files[:max_files]
        
        return {
            'owner': owner,
            'repo': repo,
            'branch': default_branch,
            'python_files': limited_files,
            'total_python_files': len(python_files),
            'showing_files': len(limited_files)
        }
        
    except requests.exceptions.RequestException as e:
        return {'error': f'Network error: {str(e)}'}
    except Exception as e:
        return {'error': f'Unexpected error: {str(e)}'}

def fetch_file_content(repo_url: str, file_path: str, github_token: Optional[str] = None) -> Dict:
    """
    Fetch the content of a specific file from a repository.
    
    Args:
        repo_url: Repository URL
        file_path: Path to the file within the repository
        github_token: Optional GitHub authentication token
        
    Returns:
        Dictionary with file content or error information
    """
    if not validate_repository_url(repo_url):
        return {'error': 'Repository URL not from allowed host'}
    
    github_info = extract_github_info(repo_url)
    if not github_info:
        return {'error': 'Unable to parse GitHub repository URL'}
    
    owner, repo = github_info
    
    try:
        # Get repository info to get default branch
        repo_info = get_repository_info(repo_url, github_token)
        if 'error' in repo_info:
            return repo_info
        
        default_branch = repo_info.get('default_branch', 'main')
        
        # Use raw GitHub URL for file content (simpler and no API rate limit)
        raw_url = f"{GITHUB_RAW_BASE}/{owner}/{repo}/{default_branch}/{file_path}"
        
        response = requests.get(raw_url, timeout=REQUEST_TIMEOUT)
        
        if response.status_code == 404:
            return {'error': f'File {file_path} not found in repository'}
        elif response.status_code != 200:
            return {'error': f'Unable to fetch file: HTTP {response.status_code}'}
        
        # Security check: file size limit
        content = response.text
        if len(content.encode('utf-8')) > MAX_FILE_SIZE:
            return {'error': f'File too large (max {MAX_FILE_SIZE // 1024}KB)'}
        
        return {
            'owner': owner,
            'repo': repo,
            'file_path': file_path,
            'branch': default_branch,
            'content': content,
            'size': len(content.encode('utf-8'))
        }
        
    except requests.exceptions.RequestException as e:
        return {'error': f'Network error: {str(e)}'}
    except Exception as e:
        return {'error': f'Unexpected error: {str(e)}'}

# --- High-Level Interface Functions ---

def analyze_package_repository(repo_url: str, github_token: Optional[str] = None) -> Dict:
    """
    Get comprehensive analysis of a package repository.
    
    Args:
        repo_url: Repository URL  
        github_token: Optional GitHub authentication token
        
    Returns:
        Dictionary with repository analysis
    """
    if not validate_repository_url(repo_url):
        return {'error': 'Repository URL not from allowed host'}
    
    try:
        # Get basic repository information
        repo_info = get_repository_info(repo_url, github_token)
        if 'error' in repo_info:
            return repo_info
        
        # Get Python file listing
        files_info = list_python_files(repo_url, github_token, max_files=10)
        if 'error' in files_info:
            return files_info
        
        # Combine information
        return {
            'repository': repo_info,
            'python_files': files_info['python_files'],
            'total_python_files': files_info['total_python_files'],
            'analysis_summary': f"Found {files_info['total_python_files']} Python files in {repo_info['full_name']}"
        }
        
    except Exception as e:
        return {'error': f'Analysis error: {str(e)}'}

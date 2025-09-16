"""
PyPI API Module

Handles all interactions with the Python Package Index (PyPI) JSON API.
Provides functions for fetching package information, versions, and basic search.
"""

import requests
import json
from typing import Dict, Optional

# --- PyPI API Constants ---

PYPI_BASE_URL = "https://pypi.org"
PYPI_JSON_API = f"{PYPI_BASE_URL}/pypi"
PYPI_SEARCH_API = f"{PYPI_BASE_URL}/search"

# --- API Functions ---

def get_pypi_package_data(package_name: str) -> Optional[Dict]:
    """
    Fetch raw package data from PyPI JSON API.
    
    Args:
        package_name: The package name to fetch
        
    Returns:
        Dict containing PyPI response data, or None if error
    """
    if not package_name or not package_name.strip():
        return None
    
    package_name = package_name.strip()
    
    try:
        url = f"{PYPI_JSON_API}/{package_name}/json"
        response = requests.get(url, timeout=10)
        
        if response.status_code != 200:
            return None
        
        return response.json()
        
    except (requests.exceptions.RequestException, json.JSONDecodeError):
        return None

def extract_package_info(data: Dict) -> Dict:
    """
    Extract package information from PyPI response data.
    
    Args:
        data: Raw PyPI JSON response
        
    Returns:
        Dict with extracted package information
    """
    info = data.get("info", {})
    
    return {
        'name': info.get("name", "Unknown"),
        'version': info.get("version", "Unknown"),
        'summary': info.get("summary", "No description available"),
        'author': info.get("author", "Unknown"),
        'home_page': info.get("home_page", "Not specified"),
        'license_info': info.get("license", "Not specified"),
        'keywords': info.get("keywords", "None"),
        'requires_python': info.get("requires_python", "Not specified"),
        'requires_dist': info.get("requires_dist", []),
        'project_urls': info.get("project_urls", {}),
    }

def extract_version_info(data: Dict) -> Dict:
    """
    Extract version information from PyPI response data.
    
    Args:
        data: Raw PyPI JSON response
        
    Returns:
        Dict with version information
    """
    info = data.get("info", {})
    releases = data.get("releases", {})
    
    return {
        'name': info.get("name", "Unknown"),
        'latest_version': info.get("version", "Unknown"),
        'all_versions': list(releases.keys()),
        'total_versions': len(releases)
    }

def extract_repository_urls(data: Dict) -> Dict:
    """
    Extract repository URLs from PyPI package data.
    
    Args:
        data: Raw PyPI JSON response
        
    Returns:
        Dict with repository information
    """
    info = data.get("info", {})
    project_urls = info.get("project_urls", {})
    
    # Common repository URL patterns
    repo_keys = ['repository', 'source', 'homepage', 'github', 'gitlab', 'bitbucket']
    repo_info = {}
    
    # Check project URLs for repository links
    for key, url in project_urls.items():
        key_lower = key.lower()
        if any(repo_key in key_lower for repo_key in repo_keys):
            if 'github.com' in url.lower():
                repo_info['github'] = url
            elif 'gitlab.com' in url.lower():
                repo_info['gitlab'] = url
            elif 'bitbucket.org' in url.lower():
                repo_info['bitbucket'] = url
    
    # Fallback to home_page if it looks like a repository
    home_page = info.get("home_page", "")
    if home_page and not repo_info:
        if 'github.com' in home_page.lower():
            repo_info['github'] = home_page
        elif 'gitlab.com' in home_page.lower():
            repo_info['gitlab'] = home_page
        elif 'bitbucket.org' in home_page.lower():
            repo_info['bitbucket'] = home_page
    
    return repo_info

def package_exists(package_name: str) -> bool:
    """
    Check if a package exists on PyPI.
    
    Args:
        package_name: Package name to check
        
    Returns:
        True if package exists, False otherwise
    """
    data = get_pypi_package_data(package_name)
    return data is not None

def get_package_info_formatted(package_name: str) -> str:
    """
    Get formatted package information (legacy function for compatibility).
    This will be moved to formatters.py in the next step.
    
    Args:
        package_name: Package name to look up
        
    Returns:
        Formatted string with package information
    """
    if not package_name or not package_name.strip():
        return "Error: Package name cannot be empty."
    
    data = get_pypi_package_data(package_name)
    
    if not data:
        return f"Package '{package_name}' not found on PyPI. Check the spelling or try searching for similar packages."
    
    try:
        from formatters import format_package_info
        return format_package_info(data)
    except ImportError:
        # Fallback formatting if formatters module not available yet
        info = extract_package_info(data)
        return f"""Package: {info['name']}
Latest Version: {info['version']}
Description: {info['summary']}
Author: {info['author']}"""

def get_package_versions_formatted(package_name: str, limit: int = 20) -> str:
    """
    Get formatted package versions (legacy function for compatibility).
    This will be moved to formatters.py in the next step.
    
    Args:
        package_name: Package name to look up
        limit: Maximum versions to show
        
    Returns:
        Formatted string with version information
    """
    if not package_name or not package_name.strip():
        return "Error: Package name cannot be empty."
    
    # Validate limit
    if limit < 1:
        limit = 20
    elif limit > 100:
        limit = 100
    
    data = get_pypi_package_data(package_name)
    
    if not data:
        return f"Package '{package_name}' not found on PyPI. Check the spelling or try searching for similar packages."
    
    try:
        from formatters import format_versions_list
        return format_versions_list(data, limit)
    except ImportError:
        # Fallback formatting if formatters module not available yet
        version_info = extract_version_info(data)
        versions = version_info['all_versions']
        versions.reverse()  # Most recent first
        
        result = f"Package: {version_info['name']}\nLatest Version: {version_info['latest_version']}\n\n"
        result += f"Available Versions ({version_info['total_versions']} total):\n"
        
        shown_versions = versions[:limit]
        for i, version in enumerate(shown_versions, 1):
            marker = " ← Latest" if version == version_info['latest_version'] else ""
            result += f"{i:2d}. {version}{marker}\n"
        
        if len(versions) > limit:
            result += f"\n... and {len(versions) - limit} more versions"
        
        return result

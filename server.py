"""
PyPI Scout MCP Server

An MCP server that provides Python Package Index (PyPI) information and 
generates comprehensive user guides for Python packages using LLM analysis.
"""

import os
import asyncio
from mcp.server.fastmcp import FastMCP
from pypi_api import get_pypi_package_data, extract_repository_urls
from formatters import format_package_info, format_versions_list
from source_fetcher import get_repository_info, list_python_files, fetch_file_content
import litellm

# --- Configuration ---

# LLM Configuration
PYPI_SCOUT_MODEL = os.getenv("PYPI_SCOUT_MODEL", "gemini/gemini-2.5-pro")

# Context Window and File Limits
PYPI_SCOUT_MAX_FILES = int(os.getenv("PYPI_SCOUT_MAX_FILES", "100"))
PYPI_SCOUT_MAX_TOTAL_CHARS = int(os.getenv("PYPI_SCOUT_MAX_TOTAL_CHARS", "2500000"))
PYPI_SCOUT_MAX_FILE_CHARS = int(os.getenv("PYPI_SCOUT_MAX_FILE_CHARS", "100000"))

# Request Configuration  
PYPI_SCOUT_TIMEOUT = int(os.getenv("PYPI_SCOUT_TIMEOUT", "120"))

# --- Core Server Setup ---

# Create the MCP server instance
mcp = FastMCP("PyPI Scout")

# --- MCP Tools ---

@mcp.tool()
def get_package_info(package_name: str) -> str:
    """
    Get detailed information about a Python package from PyPI.
    
    Retrieves the latest version, description, author, dependencies, and other
    metadata for the specified package.
    
    Args:
        package_name: The name of the Python package to look up
        
    Returns:
        Formatted package information including version, description, author, etc.
    """
    if not package_name or not package_name.strip():
        return "Error: Package name cannot be empty."
    
    package_name = package_name.strip()
    
    try:
        data = get_pypi_package_data(package_name)
        
        if not data:
            return f"Package '{package_name}' not found on PyPI. Check the spelling or try searching for similar packages."
        
        return format_package_info(data)
        
    except Exception as e:
        return f"Unexpected error: {str(e)}"

@mcp.tool()
def get_package_versions(package_name: str, limit: int = 20) -> str:
    """
    Get all available versions of a Python package from PyPI.
    
    Lists all published versions of the package, with the most recent first.
    Useful for seeing version history and finding specific versions.
    
    Args:
        package_name: The name of the Python package to look up
        limit: Maximum number of versions to display (default: 20)
        
    Returns:
        Formatted list of available versions with the latest version highlighted
    """
    if not package_name or not package_name.strip():
        return "Error: Package name cannot be empty."
    
    package_name = package_name.strip()
    
    # Validate limit
    if limit < 1:
        limit = 20
    elif limit > 100:
        limit = 100
    
    try:
        data = get_pypi_package_data(package_name)
        
        if not data:
            return f"Package '{package_name}' not found on PyPI. Check the spelling or try searching for similar packages."
        
        return format_versions_list(data, limit)
        
    except Exception as e:
        return f"Unexpected error: {str(e)}"

@mcp.tool()
def get_repo_info(package_name: str) -> str:
    """
    Get repository information for a Python package from PyPI.
    
    Extracts repository URLs (GitHub, GitLab, etc.) from package metadata.
    This is needed to access the source code for user guide generation.
    
    Args:
        package_name: The name of the Python package to look up
        
    Returns:
        Formatted repository information including URLs
    """
    if not package_name or not package_name.strip():
        return "Error: Package name cannot be empty."
    
    package_name = package_name.strip()
    
    try:
        data = get_pypi_package_data(package_name)
        
        if not data:
            return f"Package '{package_name}' not found on PyPI. Check the spelling or try searching for similar packages."
        
        repo_info = extract_repository_urls(data)
        
        if not repo_info:
            return f"No repository information found for package '{package_name}'.\nThe package may not have a public repository or the URLs may not be properly configured in PyPI metadata."
        
        result = f"Repository Information for '{package_name}':\n\n"
        for repo_type, url in repo_info.items():
            result += f"  • {repo_type.title()}: {url}\n"
        
        return result
        
    except Exception as e:
        return f"Unexpected error: {str(e)}"

@mcp.tool()
def get_readme(package_name: str) -> str:
    """
    Get the README content for a Python package from its repository.
    
    Fast retrieval of package documentation by fetching the README file
    directly from the repository without LLM processing.
    
    Args:
        package_name: The name of the Python package to look up
        
    Returns:
        Raw README content (markdown, rst, or text format)
    """
    if not package_name or not package_name.strip():
        return "Error: Package name cannot be empty."
    
    package_name = package_name.strip()
    
    try:
        # Get package and repository information
        pypi_data = get_pypi_package_data(package_name)
        if not pypi_data:
            return f"Package '{package_name}' not found on PyPI. Check the spelling or try searching for similar packages."
        
        repo_info = extract_repository_urls(pypi_data)
        if not repo_info:
            return f"No repository information found for package '{package_name}'.\nUnable to fetch README without repository access."
        
        # Use the first available repository (prefer GitHub)
        repo_url = repo_info.get('github') or next(iter(repo_info.values()))
        
        # Get GitHub token from environment
        github_token = os.getenv('GITHUB_TOKEN')
        
        # Try common README file names in order of preference
        readme_candidates = [
            'README.md',
            'README.rst', 
            'README.txt',
            'README',
            'readme.md',
            'readme.rst',
            'readme.txt',
            'readme'
        ]
        
        for readme_filename in readme_candidates:
            file_result = fetch_file_content(repo_url, readme_filename, github_token)
            if 'error' not in file_result:
                content = file_result['content']
                
                # Add header with metadata
                header = f"""# README for {package_name}

**Package**: {package_name}  
**Repository**: {repo_url}  
**README File**: {readme_filename}

---

"""
                return header + content
        
        # If no README found, return helpful message
        return f"No README file found for package '{package_name}' in repository {repo_url}.\nTried: {', '.join(readme_candidates)}"
        
    except Exception as e:
        return f"Unexpected error fetching README for '{package_name}': {str(e)}"

@mcp.tool()
async def generate_user_guide(package_name: str, focus_areas: str = "") -> str:
    """
    Generate a comprehensive user guide for a Python package using LLM analysis.
    
    Analyzes the package's source code repository and generates a practical user guide
    with examples, common usage patterns, authentication, error handling, and more.
    
    Args:
        package_name: The name of the Python package to analyze
        focus_areas: Optional comma-separated focus areas (e.g., "authentication,async,errors")
        
    Returns:
        Comprehensive markdown user guide with practical examples and usage patterns
    """
    if not package_name or not package_name.strip():
        return "Error: Package name cannot be empty."
    
    package_name = package_name.strip()
    
    try:
        # Get package and repository information
        pypi_data = get_pypi_package_data(package_name)
        if not pypi_data:
            return f"Package '{package_name}' not found on PyPI. Check the spelling or try searching for similar packages."
        
        repo_info = extract_repository_urls(pypi_data)
        if not repo_info:
            return f"No repository information found for package '{package_name}'.\nUnable to generate user guide without repository access."
        
        # Use the first available repository (prefer GitHub)
        repo_url = repo_info.get('github') or next(iter(repo_info.values()))
        
        # Get GitHub token from environment
        github_token = os.getenv('GITHUB_TOKEN')
        
        # Get repository information
        repo_details = get_repository_info(repo_url, github_token)
        if 'error' in repo_details:
            return f"Error accessing repository for '{package_name}': {repo_details['error']}"
        
        # Get Python files (use configurable max files)
        files_info = list_python_files(repo_url, github_token, max_files=PYPI_SCOUT_MAX_FILES)
        if 'error' in files_info:
            return f"Error listing files for '{package_name}': {files_info['error']}"
        
        # Collect key files for analysis
        key_files = []
        python_files = files_info['python_files']
        
        # Prioritize important files
        priority_patterns = ['__init__.py', 'main.py', 'api.py', 'core.py', 'client.py', 'README', 'setup.py']
        
        priority_limit = min(25, PYPI_SCOUT_MAX_FILES // 4)  # Use 1/4 of max files for priority
        for pattern in priority_patterns:
            for file_info in python_files:
                if pattern.lower() in file_info['path'].lower() and file_info not in key_files:
                    key_files.append(file_info)
                    if len(key_files) >= priority_limit:
                        break
            if len(key_files) >= priority_limit:
                break
        
        # Add remaining files up to limit
        for file_info in python_files:
            if file_info not in key_files and len(key_files) < PYPI_SCOUT_MAX_FILES:
                key_files.append(file_info)
        
        # Fetch file contents (use configurable limits)
        file_contents = []
        total_size = 0
        
        for file_info in key_files:
            if total_size >= PYPI_SCOUT_MAX_TOTAL_CHARS:
                break
                
            file_result = fetch_file_content(repo_url, file_info['path'], github_token)
            if 'error' not in file_result:
                content = file_result['content']
                if len(content) > PYPI_SCOUT_MAX_FILE_CHARS:
                    continue
                    
                file_contents.append({
                    'path': file_info['path'],
                    'content': content
                })
                total_size += len(content)
        
        if not file_contents:
            return f"Error: Could not fetch any source files for analysis from package '{package_name}'."
        
        # Run the analysis asynchronously
        return await _generate_guide_async(package_name, pypi_data, repo_details, file_contents, focus_areas)
        
    except Exception as e:
        return f"Unexpected error during guide generation: {str(e)}"

async def _generate_guide_async(package_name: str, pypi_data: dict, repo_details: dict, file_contents: list, focus_areas: str) -> str:
    """
    Generate user guide using LLM analysis (async helper function).
    """
    try:
        # Prepare the context for the LLM
        package_info = pypi_data.get("info", {})
        
        context = f"""Package: {package_info.get('name', package_name)}
Version: {package_info.get('version', 'Unknown')}
Description: {package_info.get('summary', 'No description available')}
Author: {package_info.get('author', 'Unknown')}
Dependencies: {', '.join(package_info.get('requires_dist', []) or [])}

Repository: {repo_details['full_name']}
Primary Language: {repo_details['language']}
Repository Description: {repo_details['description']}

Source Files Analyzed:
"""
        
        for file_data in file_contents:
            context += f"\n--- {file_data['path']} ---\n{file_data['content']}\n"
        
        # Create the prompt for comprehensive user guide generation
        focus_text = f"\n\nPlease pay special attention to: {focus_areas}" if focus_areas.strip() else ""
        
        system_prompt = """You are an expert Python developer and technical writer. You have been given the complete source code of a Python package. Your task is to create a comprehensive, practical User Guide in markdown format that helps developers understand how to actually USE this package effectively.

IMPORTANT: Focus on PRACTICAL USAGE, not code analysis. Think like a developer who needs to integrate this package into their project.

Your guide should include:

1. **Quick Start** - Simple installation and basic usage example
2. **Core Concepts** - Key classes, functions, and patterns users need to understand  
3. **Common Use Cases** - Real-world examples with complete code snippets
4. **Authentication/Configuration** - How to set up API keys, configs, etc. (if applicable)
5. **Error Handling** - Common errors and how to handle them
6. **Advanced Features** - More complex usage patterns
7. **Best Practices** - Recommended patterns and gotchas to avoid
8. **Troubleshooting** - Common issues and solutions

Make sure your examples are:
- Complete and runnable (show imports, setup, etc.)
- Show actual return values and response formats
- Include error handling where appropriate
- Cover the most common use cases developers would encounter

Extract real usage patterns from the test files, example files, and docstrings you see in the source code."""

        user_prompt = f"""Analyze this Python package and create a comprehensive User Guide:

{context}{focus_text}

Generate a practical User Guide in markdown format that focuses on HOW TO USE this package, not how it works internally. Include complete, runnable code examples."""

        # Use configured model for analysis
        response = await litellm.acompletion(
            model=PYPI_SCOUT_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1,  # Keep it factual
            timeout=PYPI_SCOUT_TIMEOUT
        )
        
        guide_content = response['choices'][0]['message']['content']
        
        # Add header with metadata
        header = f"""# {package_name} User Guide

*Generated automatically from source code analysis*

**Package Version:** {package_info.get('version', 'Unknown')}  
**Repository:** {repo_details['full_name']}  
**Generated:** {asyncio.get_event_loop().time()}

---

"""
        
        return header + guide_content
        
    except Exception as e:
        return f"Error generating user guide with LLM: {str(e)}\n\nThis may be due to API key configuration or network issues."

# --- Server Execution ---

if __name__ == "__main__":
    print("Starting PyPI Scout MCP Server...")
    print(f"Configuration:")
    print(f"  LLM Model: {PYPI_SCOUT_MODEL}")
    print(f"  Max Files: {PYPI_SCOUT_MAX_FILES}")
    print(f"  Max Total Chars: {PYPI_SCOUT_MAX_TOTAL_CHARS:,}")
    print(f"  Max File Chars: {PYPI_SCOUT_MAX_FILE_CHARS:,}")
    print(f"  Timeout: {PYPI_SCOUT_TIMEOUT}s")
    print(f"  GitHub Token: {'✓ Set' if os.getenv('GITHUB_TOKEN') else '✗ Not Set'}")
    print()
    mcp.run()

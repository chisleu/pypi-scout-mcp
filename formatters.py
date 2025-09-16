"""
Output Formatting Module

Handles all human-readable formatting of PyPI data.
Creates clean, structured output optimized for AI consumption.
"""

from typing import Dict

def format_package_info(data: Dict) -> str:
    """Format package information into a readable string."""
    info = data.get("info", {})
    
    # Basic information
    name = info.get("name", "Unknown")
    version = info.get("version", "Unknown")
    summary = info.get("summary", "No description available")
    author = info.get("author", "Unknown")
    home_page = info.get("home_page", "Not specified")
    
    # Additional details
    license_info = info.get("license", "Not specified")
    keywords = info.get("keywords", "None")
    requires_python = info.get("requires_python", "Not specified")
    
    # Dependencies
    requires_dist = info.get("requires_dist") or []
    dependencies = ", ".join(requires_dist) if requires_dist else "None listed"
    
    # Project URLs
    project_urls = info.get("project_urls") or {}
    urls_text = ""
    if project_urls:
        urls_text = "\n".join([f"  • {name}: {url}" for name, url in project_urls.items()])
    
    result = f"""Package: {name}
Latest Version: {version}
Description: {summary}
Author: {author}
License: {license_info}
Python Requirement: {requires_python}
Keywords: {keywords}
Dependencies: {dependencies}
Home Page: {home_page}"""
    
    if urls_text:
        result += f"\nProject URLs:\n{urls_text}"
    
    return result

def format_versions_list(data: Dict, limit: int = 20) -> str:
    """Format the versions list into a readable string."""
    info = data.get("info", {})
    releases = data.get("releases", {})
    
    name = info.get("name", "Unknown")
    latest = info.get("version", "Unknown")
    
    # Get all versions and sort them (most recent first)
    versions = list(releases.keys())
    versions.reverse()  # PyPI typically returns them in chronological order
    
    if not versions:
        return f"No versions found for package: {name}"
    
    # Show limited number of versions
    shown_versions = versions[:limit]
    
    result = f"Package: {name}\nLatest Version: {latest}\n\nAvailable Versions ({len(versions)} total):\n"
    
    for i, version in enumerate(shown_versions, 1):
        marker = " ← Latest" if version == latest else ""
        result += f"{i:2d}. {version}{marker}\n"
    
    if len(versions) > limit:
        result += f"\n... and {len(versions) - limit} more versions"
    
    return result

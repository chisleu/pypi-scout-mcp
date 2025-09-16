# PyPI Scout 🕵️

**An intelligent MCP server for Python Package Index (PyPI) exploration and analysis**

PyPI Scout provides powerful tools for discovering, analyzing, and understanding Python packages through both traditional PyPI metadata and cutting-edge LLM-powered source code analysis. Generate comprehensive user guides, explore package details, and get practical usage examples for any Python package.

## ✨ Key Features

- **🔍 Package Discovery**: Get detailed PyPI metadata, versions, and repository information
- **🧠 LLM-Powered Analysis**: Generate comprehensive user guides by analyzing entire repository codebases
- **📚 Practical Documentation**: Create runnable examples, authentication patterns, and best practices
- **🔒 Security-First**: Rate limiting, file size controls, and repository host validation
- **🌐 Multi-Provider Support**: Works with any LiteLLM-supported model (Gemini, Claude, GPT-4, local models, etc.)
- **⚡ Configurable Limits**: Adjust context window usage for different model capabilities

## 🔧 Environment Configuration

**This section is critical for proper operation!** PyPI Scout requires specific environment variables depending on your chosen LLM provider.

### Core Configuration

```bash
# Required for GitHub repository access (avoids rate limits)
GITHUB_TOKEN=your-github-token

# LLM Model Selection (configurable)
PYPI_SCOUT_MODEL=gemini/gemini-2.5-pro  # Default - see provider options below

# Context Window Limits (adjust based on your model)
PYPI_SCOUT_MAX_FILES=100          # Max Python files to analyze
PYPI_SCOUT_MAX_TOTAL_CHARS=2500000  # Max total characters (~625K tokens)
PYPI_SCOUT_MAX_FILE_CHARS=100000    # Max characters per file (~1600 lines)
PYPI_SCOUT_TIMEOUT=120            # Request timeout in seconds
```

### LLM Provider Options

Choose your preferred provider and set the corresponding environment variables:

| Provider | Model String Example | Required Environment Variables | Context Window | Recommended Limits |
|----------|---------------------|-------------------------------|----------------|-------------------|
| **Google Gemini** | `gemini/gemini-2.5-pro` | `GEMINI_API_KEY` | 1M tokens | Default settings |
| **Anthropic** | `anthropic/claude-3-5-sonnet-20240620` | `ANTHROPIC_API_KEY` | 200K tokens | 20 files, 800K chars |
| **OpenAI** | `gpt-4-turbo` | `OPENAI_API_KEY` | 128K tokens | 10 files, 400K chars |
| **Azure OpenAI** | `azure/gpt-4` | `AZURE_API_KEY`, `AZURE_API_BASE`, `AZURE_API_VERSION` | 128K tokens | 10 files, 400K chars |
| **Together AI** | `together_ai/meta-llama/Llama-2-70b-chat-hf` | `TOGETHERAI_API_KEY` | 4K tokens | 5 files, 100K chars |
| **Local/Ollama** | `ollama/llama2` | None (local) | Varies | 3 files, 50K chars |
| **Groq** | `groq/llama2-70b-4096` | `GROQ_API_KEY` | 4K tokens | 3 files, 50K chars |

### Provider-Specific Examples

**Google Gemini (Recommended for best results):**
```bash
export GEMINI_API_KEY=your-api-key
export PYPI_SCOUT_MODEL=gemini/gemini-2.5-pro
export PYPI_SCOUT_MAX_FILES=100
export PYPI_SCOUT_MAX_TOTAL_CHARS=2500000
```

**Anthropic Claude:**
```bash
export ANTHROPIC_API_KEY=your-api-key
export PYPI_SCOUT_MODEL=anthropic/claude-3-5-sonnet-20240620
export PYPI_SCOUT_MAX_FILES=20
export PYPI_SCOUT_MAX_TOTAL_CHARS=800000
```

**OpenAI GPT-4:**
```bash
export OPENAI_API_KEY=your-api-key
export PYPI_SCOUT_MODEL=gpt-4-turbo
export PYPI_SCOUT_MAX_FILES=10
export PYPI_SCOUT_MAX_TOTAL_CHARS=400000
```

**For complete provider list and authentication details, see:** https://docs.litellm.ai/docs/providers

## 🚀 Quick Start

### Installation

```bash
# Clone or download the pypi-scout directory
cd pypi-scout

# Install dependencies
uv sync
# or: pip install fastmcp requests litellm
```

### Basic Usage

```bash
# Set your environment variables
export GITHUB_TOKEN=your-github-token
export GEMINI_API_KEY=your-gemini-api-key  # or your chosen provider

# Run the MCP server
uv run python server.py
# or: python server.py
```

The server will start and provide MCP tools that can be used by AI assistants, IDEs, or other MCP clients.

## 📚 Available Tools

### 1. `get_package_info`
Get comprehensive PyPI metadata for any Python package.

**Parameters:**
- `package_name` (string): Package name to look up

**Example:**
```python
get_package_info("requests")
```
Returns version, description, author, dependencies, license, and more.

### 2. `get_package_versions` 
List all available versions of a package with latest highlighted.

**Parameters:**
- `package_name` (string): Package name
- `limit` (int, optional): Max versions to show (default: 20)

**Example:**
```python
get_package_versions("django", limit=10)
```

### 3. `get_repo_info`
Extract repository URLs and metadata from PyPI package information.

**Parameters:**
- `package_name` (string): Package name

**Example:**
```python
get_repo_info("flask")
```
Returns GitHub, GitLab, or Bitbucket repository information.

### 4. `get_readme`
Fetch the README file directly from the package repository.

**Parameters:**
- `package_name` (string): Package name

**Example:**
```python
get_readme("fastapi")
```
Returns raw README content (markdown, rst, or text).

### 5. `generate_user_guide` ⭐ **Star Feature**
Generate comprehensive, practical user guides using LLM analysis of entire repository codebases.

**Parameters:**
- `package_name` (string): Package to analyze
- `focus_areas` (string, optional): Comma-separated areas to emphasize (e.g., "authentication,async,errors")

**Example:**
```python
generate_user_guide("stripe", focus_areas="authentication,webhooks,errors")
```

**What it does:**
1. Fetches up to 100 Python files from the package repository
2. Prioritizes core files (\_\_init\_\_.py, main.py, api.py, etc.)
3. Feeds comprehensive source code context to your chosen LLM
4. Generates practical user guides with:
   - Quick start examples
   - Authentication setup
   - Common use cases with complete code
   - Error handling patterns
   - Best practices and gotchas

## 💡 Usage Examples

### Basic Package Exploration
```python
# Get package information
info = get_package_info("pandas")

# Check available versions  
versions = get_package_versions("numpy", limit=5)

# Get repository details
repo = get_repo_info("scikit-learn")
```

### Advanced Analysis with Different Providers

**Using Gemini (Best for comprehensive analysis):**
```bash
export GEMINI_API_KEY=your-key
export PYPI_SCOUT_MODEL=gemini/gemini-2.5-pro
```
```python
# Analyze a complex package with large codebase
guide = generate_user_guide("transformers", focus_areas="models,training,tokenization")
```

**Using Claude (Good balance of quality and speed):**
```bash
export ANTHROPIC_API_KEY=your-key
export PYPI_SCOUT_MODEL=anthropic/claude-3-5-sonnet-20240620
export PYPI_SCOUT_MAX_FILES=20
```
```python
# Focused analysis on smaller packages
guide = generate_user_guide("click", focus_areas="commands,options")
```

**Using Local Models (Privacy-focused):**
```bash
export PYPI_SCOUT_MODEL=ollama/codellama
export PYPI_SCOUT_MAX_FILES=5
export PYPI_SCOUT_MAX_TOTAL_CHARS=50000
```
```python
# Lightweight analysis for basic packages
guide = generate_user_guide("rich")
```

## 🔒 Security Features

- **Repository Host Validation**: Only allows GitHub, GitLab, BitBucket
- **File Size Limits**: Configurable per-file and total size limits
- **Rate Limiting**: Built-in request timeout and retry logic
- **Token Authentication**: Secure GitHub API access

## 🏗️ Architecture

PyPI Scout uses a modular architecture:

- **server.py**: Main MCP server with tool definitions
- **pypi_api.py**: PyPI JSON API integration
- **source_fetcher.py**: Secure repository file fetching
- **formatters.py**: Human-readable output formatting

## 🛠️ Development

### MCP Integration

To use PyPI Scout with MCP clients:

1. Start the server: `uv run python server.py`
2. Connect your MCP client to the server
3. Available tools will be automatically discovered

### Adding to Cline/Claude Desktop

Add to your MCP configuration:

```json
{
  "servers": {
    "pypi-scout": {
      "command": "uv",
      "args": ["run", "python", "/path/to/pypi-scout/server.py"],
      "env": {
        "GITHUB_TOKEN": "your-token",
        "GEMINI_API_KEY": "your-key"
      }
    }
  }
}
```

### Testing

```bash
# Test basic functionality
python -c "
from pypi_api import get_pypi_package_data
print('✅ PyPI API working' if get_pypi_package_data('requests') else '❌ PyPI API failed')
"

# Test LLM connectivity  
python -c "
import litellm
litellm.completion(model='gemini/gemini-pro', messages=[{'role': 'user', 'content': 'test'}])
print('✅ LLM connection working')
"
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality  
4. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built with [FastMCP](https://github.com/pydantic/fastmcp) for MCP server functionality
- Uses [LiteLLM](https://litellm.ai/) for universal LLM provider support
- Powered by PyPI's public API for package metadata

---

**Made for the global LLM community** 🌍 - Use any model, any provider, anywhere!

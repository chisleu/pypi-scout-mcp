.PHONY: install dev test run clean

# Install dependencies using uv
install:
	uv sync

# Development mode installation (same as install for now)
dev: install

# Test the server (basic syntax check)
test:
	uv run python -m py_compile server.py
	@echo "✅ Syntax check passed"

# Run the MCP server
run:
	uv run python server.py

# Clean up generated files
clean:
	rm -rf __pycache__/
	rm -rf .pytest_cache/
	rm -f *.pyc
	rm -f *.pyo

# Show help
help:
	@echo "PyPI Scout MCP Server"
	@echo ""
	@echo "Available commands:"
	@echo "  install  - Install dependencies using uv"
	@echo "  dev      - Development setup"
	@echo "  test     - Run basic syntax tests"
	@echo "  run      - Start the MCP server"
	@echo "  clean    - Clean up generated files"
	@echo "  help     - Show this help message"

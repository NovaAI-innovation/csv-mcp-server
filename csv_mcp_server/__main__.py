"""
Allow running the CSV MCP server as a module.
Usage: python -m csv_mcp_server
"""

from .server import main

if __name__ == "__main__":
    main()

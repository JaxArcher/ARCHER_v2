"""
File Tools Implementation.
"""

import os
from glob import glob
from typing import Dict, Any, List
from src.tools.base import Tool
from src.tools.registry import get_tool_registry

# --- Implementation Helper Functions ---

def file_search(args: Dict[str, Any]) -> str:
    path = args.get("path", ".")
    query = args.get("query")
    # Simple glob search for now
    results = glob(f"{path}/**/*{query}*", recursive=True)
    return f"Found {len(results)} files: {results[:10]}"

def file_read(args: Dict[str, Any]) -> str:
    filepath = args.get("filepath")
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {e}"

def file_write(args: Dict[str, Any]) -> str:
    filepath = args.get("filepath")
    content = args.get("content")
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Successfully wrote to {filepath}"
    except Exception as e:
        return f"Error writing file: {e}"

def file_list(args: Dict[str, Any]) -> str:
    directory = args.get("directory", ".")
    try:
        files = os.listdir(directory)
        return f"Files in {directory}: {files[:20]}"
    except Exception as e:
        return f"Error Listing directory: {e}"

# --- Tool Definitions ---

tools_list = [
    Tool(
        name="file.search",
        category="file",
        description="Search for files by name",
        parameters={"query": "string", "path": "string"},
        execute=file_search
    ),
    Tool(
        name="file.read",
        category="file",
        description="Read file content",
        parameters={"filepath": "string"},
        execute=file_read
    ),
    Tool(
        name="file.write",
        category="file",
        description="Write content to file",
        parameters={"filepath": "string", "content": "string"},
        execute=file_write,
        requires_confirmation=True,
        safety_level=2
    ),
    Tool(
        name="file.list",
        category="file",
        description="List files in directory",
        parameters={"directory": "string"},
        execute=file_list
    )
]

def register_file_tools():
    registry = get_tool_registry()
    for tool in tools_list:
        registry.register(tool)

"""
File system utilities for directory management and file operations.
"""

import os
import re
from typing import Dict
from pathlib import Path


def sanitize_filename(filename: str) -> str:
    """
    Remove or replace invalid filesystem characters from filename.

    Args:
        filename: Filename to sanitize

    Returns:
        Sanitized filename safe for filesystem use
    """
    # Replace invalid characters with underscore
    # Invalid chars for most filesystems: < > : " / \ | ? *
    invalid_chars = r'[<>:"/\\|?*]'
    sanitized = re.sub(invalid_chars, '_', filename)

    # Remove any control characters
    sanitized = re.sub(r'[\x00-\x1f\x7f]', '', sanitized)

    # Trim whitespace and dots from start/end
    sanitized = sanitized.strip(' .')

    # If filename becomes empty, use a default
    if not sanitized:
        sanitized = 'unnamed'

    return sanitized


def ensure_directory(path: str) -> None:
    """
    Create directory and all parent directories if they don't exist.

    Args:
        path: Directory path to create
    """
    Path(path).mkdir(parents=True, exist_ok=True)


def save_markdown(filepath: str, content: str, frontmatter: Dict[str, str]) -> None:
    """
    Save markdown content with YAML frontmatter to file.

    Args:
        filepath: Path where file will be saved
        content: Markdown content
        frontmatter: Dictionary of frontmatter key-value pairs
    """
    # Ensure parent directory exists
    parent_dir = os.path.dirname(filepath)
    if parent_dir:
        ensure_directory(parent_dir)

    # Build YAML frontmatter
    yaml_lines = ['---']
    for key, value in frontmatter.items():
        # Escape value if it contains special characters
        if isinstance(value, str) and (':' in value or '#' in value):
            yaml_lines.append(f'{key}: "{value}"')
        else:
            yaml_lines.append(f'{key}: {value}')
    yaml_lines.append('---')

    # Combine frontmatter and content
    full_content = '\n'.join(yaml_lines) + '\n\n' + content

    # Write to file with UTF-8 encoding
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(full_content)


def calculate_relative_image_path(markdown_path: str, image_path: str) -> str:
    """
    Calculate relative path from markdown file to image file.

    Args:
        markdown_path: Path to markdown file (e.g., 'output/dxp/page.md')
        image_path: Path to image file (e.g., 'output/images/img.png')

    Returns:
        Relative path from markdown to image (e.g., '../images/img.png')
    """
    # Convert to Path objects
    md_path = Path(markdown_path)
    img_path = Path(image_path)

    # Get the directory containing the markdown file
    md_dir = md_path.parent

    # Calculate relative path
    try:
        relative_path = os.path.relpath(img_path, md_dir)
        # Normalize path separators for markdown (always use forward slash)
        relative_path = relative_path.replace('\\', '/')
        return relative_path
    except ValueError:
        # Paths are on different drives (Windows), use absolute path
        return str(img_path)


def file_exists(filepath: str) -> bool:
    """
    Check if file exists.

    Args:
        filepath: Path to file

    Returns:
        True if file exists, False otherwise
    """
    return os.path.isfile(filepath)


def get_file_size(filepath: str) -> int:
    """
    Get size of file in bytes.

    Args:
        filepath: Path to file

    Returns:
        File size in bytes, or 0 if file doesn't exist
    """
    try:
        return os.path.getsize(filepath)
    except OSError:
        return 0

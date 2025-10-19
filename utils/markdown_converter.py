"""
HTML to Markdown conversion utilities.
"""

import re
from typing import Dict
from markdownify import markdownify as md


def html_to_markdown(html: str) -> str:
    """
    Convert HTML to Markdown format.

    Args:
        html: HTML content to convert

    Returns:
        Markdown formatted text
    """
    if not html:
        return ''

    # Convert HTML to Markdown using markdownify
    markdown = md(
        html,
        heading_style='ATX',  # Use # for headings
        bullets='-',  # Use - for unordered lists
        code_language_callback=extract_code_language,  # Extract language from code blocks
        strip=['script', 'style']  # Remove script and style tags
    )

    # Clean up excessive newlines
    markdown = re.sub(r'\n{3,}', '\n\n', markdown)

    # Trim whitespace
    markdown = markdown.strip()

    return markdown


def extract_code_language(element) -> str:
    """
    Extract code language from code block element.

    Args:
        element: BeautifulSoup element

    Returns:
        Language identifier or empty string
    """
    # Check for class attribute with language (e.g., "language-python")
    classes = element.get('class', [])
    for cls in classes:
        if cls.startswith('language-'):
            return cls.replace('language-', '')
        elif cls.startswith('lang-'):
            return cls.replace('lang-', '')

    return ''


def update_image_references(markdown: str, image_mapping: Dict[str, str], markdown_path: str) -> str:
    """
    Update image references in markdown to point to local files.

    Args:
        markdown: Markdown content
        image_mapping: Dict mapping original URLs to local file paths
        markdown_path: Path to the markdown file (for calculating relative paths)

    Returns:
        Updated markdown with local image references
    """
    if not markdown or not image_mapping:
        return markdown

    updated_markdown = markdown

    # Import here to avoid circular dependency
    from utils.file_utils import calculate_relative_image_path

    # Replace each image URL with its local path
    for original_url, local_path in image_mapping.items():
        # Calculate relative path from markdown to image
        relative_path = calculate_relative_image_path(markdown_path, local_path)

        # Escape special regex characters in URL
        escaped_url = re.escape(original_url)

        # Replace markdown image syntax: ![alt](url)
        # Also handle: ![alt](url "title")
        pattern = r'!\[([^\]]*)\]\(' + escaped_url + r'(?:\s+"[^"]*")?\)'
        replacement = r'![\1](' + relative_path + ')'
        updated_markdown = re.sub(pattern, replacement, updated_markdown)

        # Also replace plain HTML img tags if any remain
        html_pattern = r'<img[^>]*src=["\']' + escaped_url + r'["\'][^>]*>'
        html_replacement = f'![image]({relative_path})'
        updated_markdown = re.sub(html_pattern, html_replacement, updated_markdown)

    return updated_markdown


def add_frontmatter(markdown: str, url: str, title: str, crawled_at: str) -> str:
    """
    Add YAML frontmatter to markdown content.

    Args:
        markdown: Markdown content
        url: Original URL
        title: Page title
        crawled_at: Timestamp when crawled

    Returns:
        Markdown with frontmatter prepended
    """
    # Escape values that might contain special YAML characters
    def escape_yaml_value(value: str) -> str:
        if ':' in value or '#' in value or value.startswith(('-', '[')):
            return f'"{value}"'
        return value

    frontmatter_lines = [
        '---',
        f'url: {escape_yaml_value(url)}',
        f'title: {escape_yaml_value(title)}',
        f'crawled_at: {crawled_at}',
        '---',
        ''
    ]

    frontmatter = '\n'.join(frontmatter_lines)

    return frontmatter + '\n' + markdown

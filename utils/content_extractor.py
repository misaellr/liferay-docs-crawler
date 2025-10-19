"""
Content extraction utilities for parsing HTML and extracting relevant content.
"""

from typing import Optional, List, Tuple
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import config


def extract_content(html: str) -> Optional[str]:
    """
    Extract main content from HTML using the target class selector.

    Args:
        html: HTML content to parse

    Returns:
        Extracted HTML content as string, or None if not found
    """
    if not html:
        return None

    soup = BeautifulSoup(html, 'lxml')

    # Find element with the target class
    # Class selector: "layout-content portlet-layout"
    content_div = soup.find(class_=config.CONTENT_CLASS)

    if content_div:
        return str(content_div)

    return None


def extract_title(html: str) -> str:
    """
    Extract page title from HTML.

    Args:
        html: HTML content

    Returns:
        Page title as string, or 'Untitled' if not found
    """
    if not html:
        return 'Untitled'

    soup = BeautifulSoup(html, 'lxml')

    # Try <title> tag first
    title_tag = soup.find('title')
    if title_tag and title_tag.string:
        return title_tag.string.strip()

    # Try first <h1> tag
    h1_tag = soup.find('h1')
    if h1_tag:
        return h1_tag.get_text().strip()

    # Try og:title meta tag
    og_title = soup.find('meta', property='og:title')
    if og_title and og_title.get('content'):
        return og_title['content'].strip()

    return 'Untitled'


def extract_images(content_html: str, base_url: str) -> List[Tuple[str, str]]:
    """
    Extract image URLs from HTML content.

    Args:
        content_html: HTML content to parse
        base_url: Base URL for resolving relative URLs

    Returns:
        List of tuples: (original_src, absolute_url)
    """
    if not content_html:
        return []

    soup = BeautifulSoup(content_html, 'lxml')
    images = []

    # Find all <img> tags
    for img_tag in soup.find_all('img'):
        src = img_tag.get('src')
        if not src:
            continue

        # Skip data URIs and other non-http(s) schemes
        if src.startswith('data:') or src.startswith('javascript:'):
            continue

        # Resolve relative URLs to absolute
        absolute_url = urljoin(base_url, src)

        images.append((src, absolute_url))

    return images


def extract_meta_description(html: str) -> str:
    """
    Extract meta description from HTML.

    Args:
        html: HTML content

    Returns:
        Meta description or empty string
    """
    if not html:
        return ''

    soup = BeautifulSoup(html, 'lxml')

    # Try meta description
    meta_desc = soup.find('meta', attrs={'name': 'description'})
    if meta_desc and meta_desc.get('content'):
        return meta_desc['content'].strip()

    # Try og:description
    og_desc = soup.find('meta', property='og:description')
    if og_desc and og_desc.get('content'):
        return og_desc['content'].strip()

    return ''

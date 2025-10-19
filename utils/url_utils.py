"""
URL utilities for normalization, validation, and manipulation.
"""

from urllib.parse import urlparse, urljoin, urlunparse, parse_qs, urlencode
from typing import List, Set
from bs4 import BeautifulSoup
import config


def normalize_url(url: str) -> str:
    """
    Normalize URL by:
    - Converting domain to lowercase
    - Removing trailing slashes
    - Removing URL fragments (anchors)
    - Sorting query parameters

    Args:
        url: URL to normalize

    Returns:
        Normalized URL string
    """
    if not url:
        return url

    # Parse the URL
    parsed = urlparse(url)

    # Normalize domain to lowercase
    netloc = parsed.netloc.lower()

    # Remove trailing slash from path
    path = parsed.path.rstrip('/') if parsed.path != '/' else parsed.path

    # Sort query parameters for consistency
    query = parsed.query
    if query:
        params = parse_qs(query, keep_blank_values=True)
        sorted_params = sorted(params.items())
        query = urlencode(sorted_params, doseq=True)

    # Reconstruct URL without fragment
    normalized = urlunparse((
        parsed.scheme,
        netloc,
        path,
        parsed.params,
        query,
        ''  # Remove fragment
    ))

    return normalized


def is_target_url(url: str) -> bool:
    """
    Check if URL matches any of the target URL patterns.

    Args:
        url: URL to check

    Returns:
        True if URL matches target patterns, False otherwise
    """
    if not url:
        return False

    # Normalize for comparison
    normalized = normalize_url(url)

    # Check if URL starts with any target pattern
    for pattern in config.TARGET_URL_PATTERNS:
        # Normalize the pattern too (remove trailing slash for comparison)
        normalized_pattern = pattern.rstrip('/')

        # Check if URL matches pattern exactly or starts with pattern followed by /
        if normalized == normalized_pattern or normalized.startswith(normalized_pattern + '/'):
            return True

    return False


def url_to_filepath(url: str, base_dir: str = 'output') -> str:
    """
    Convert URL to file system path.

    Args:
        url: URL to convert
        base_dir: Base output directory

    Returns:
        File path as string (e.g., 'output/dxp/building-applications/objects.md')
    """
    parsed = urlparse(url)

    # Extract path components
    path_parts = parsed.path.strip('/').split('/')

    # Remove 'w' if it's the first part (it's in all Liferay URLs)
    if path_parts and path_parts[0] == 'w':
        path_parts = path_parts[1:]

    # Filter out empty parts
    path_parts = [part for part in path_parts if part]

    # If no path parts, return base index
    if len(path_parts) == 0:
        return f"{base_dir}/index.md"

    # Check if URL ends with trailing slash or if last part is empty/index
    # In those cases, treat the whole path as directory and use index.md
    url_ends_with_slash = parsed.path.endswith('/')
    last_part_is_index = path_parts[-1] == 'index' if path_parts else False

    if url_ends_with_slash or last_part_is_index:
        # Entire path is directory structure
        if last_part_is_index:
            dir_parts = path_parts[:-1]  # Remove 'index' from parts
        else:
            dir_parts = path_parts
        filename = 'index'
    else:
        # Last part is filename, rest is directory
        if len(path_parts) == 1:
            # Single part - could be a page or a section
            # Check if it looks like a section name (single word, no extension)
            # For now, treat single segments as files unless they're known section names
            section_names = ['dxp', 'commerce', 'analytics-cloud', 'liferay-cloud']
            if path_parts[0] in section_names:
                # It's a section root, use index
                dir_parts = path_parts
                filename = 'index'
            else:
                # It's a file
                dir_parts = []
                filename = path_parts[0]
        else:
            # Multiple parts - last is filename, rest is directory
            dir_parts = path_parts[:-1]
            filename = path_parts[-1]

    # Build the full path
    if dir_parts:
        full_path = f"{base_dir}/{'/'.join(dir_parts)}/{filename}.md"
    else:
        full_path = f"{base_dir}/{filename}.md"

    return full_path


def extract_links(html: str, base_url: str) -> List[str]:
    """
    Extract all links from HTML and resolve them to absolute URLs.

    Args:
        html: HTML content
        base_url: Base URL for resolving relative links

    Returns:
        List of absolute URLs
    """
    if not html:
        return []

    soup = BeautifulSoup(html, 'lxml')
    links = []

    # Find all <a> tags with href attribute
    for anchor in soup.find_all('a', href=True):
        href = anchor['href']

        # Skip empty hrefs, mailto:, javascript:, etc.
        if not href or href.startswith(('#', 'mailto:', 'javascript:', 'tel:')):
            continue

        # Resolve relative URLs to absolute
        absolute_url = urljoin(base_url, href)

        # Normalize the URL
        normalized_url = normalize_url(absolute_url)

        links.append(normalized_url)

    return links


def extract_target_links(html: str, base_url: str) -> List[str]:
    """
    Extract only target links (matching target patterns) from HTML.

    Args:
        html: HTML content
        base_url: Base URL for resolving relative links

    Returns:
        List of absolute URLs that match target patterns
    """
    all_links = extract_links(html, base_url)

    # Filter to only target URLs
    target_links = [url for url in all_links if is_target_url(url)]

    return target_links

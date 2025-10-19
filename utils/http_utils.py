"""
HTTP utilities for fetching pages and downloading files.
"""

import time
import requests
from typing import Tuple, Optional
import config


def create_session() -> requests.Session:
    """
    Create a configured requests session with connection pooling.

    Returns:
        Configured requests.Session object
    """
    session = requests.Session()

    # Set User-Agent header
    session.headers.update({
        'User-Agent': config.DEFAULT_CONFIG['user_agent']
    })

    # Configure connection pooling
    adapter = requests.adapters.HTTPAdapter(
        pool_connections=100,
        pool_maxsize=100,
        max_retries=0  # We'll handle retries manually for better control
    )
    session.mount('http://', adapter)
    session.mount('https://', adapter)

    return session


def fetch_page(url: str, session: requests.Session, retries: int = 3, timeout: int = 30) -> Tuple[Optional[str], int]:
    """
    Fetch a web page with retry logic and exponential backoff.

    Args:
        url: URL to fetch
        session: Requests session to use
        retries: Maximum number of retries (default: 3)
        timeout: Request timeout in seconds (default: 30)

    Returns:
        Tuple of (HTML content, HTTP status code)
        Returns (None, status_code) on failure
    """
    last_exception = None

    for attempt in range(retries):
        try:
            response = session.get(url, timeout=timeout)
            response.raise_for_status()  # Raise exception for 4xx/5xx status codes

            # Return content and status code
            return response.text, response.status_code

        except requests.exceptions.Timeout as e:
            last_exception = e
            if attempt < retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s
                time.sleep(wait_time)
                continue
            else:
                return None, 0

        except requests.exceptions.HTTPError as e:
            # For HTTP errors, don't retry (e.g., 404, 403)
            status_code = e.response.status_code if e.response else 0
            return None, status_code

        except requests.exceptions.RequestException as e:
            # Network errors, connection errors, etc.
            last_exception = e
            if attempt < retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                time.sleep(wait_time)
                continue
            else:
                return None, 0

    return None, 0


def download_image(url: str, filepath: str, session: requests.Session, timeout: int = 30) -> bool:
    """
    Download an image file.

    Args:
        url: URL of image to download
        filepath: Local path where image will be saved
        session: Requests session to use
        timeout: Request timeout in seconds

    Returns:
        True if download successful, False otherwise
    """
    try:
        response = session.get(url, timeout=timeout, stream=True)
        response.raise_for_status()

        # Write to file in chunks
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        return True

    except Exception as e:
        # Log error (we'll add proper logging later)
        return False


def is_valid_content_type(response: requests.Response, expected_types: list = None) -> bool:
    """
    Check if response content type is valid.

    Args:
        response: Response object
        expected_types: List of expected content types (e.g., ['text/html'])

    Returns:
        True if content type is valid, False otherwise
    """
    if expected_types is None:
        expected_types = ['text/html', 'application/xhtml+xml']

    content_type = response.headers.get('Content-Type', '').lower()

    for expected in expected_types:
        if expected.lower() in content_type:
            return True

    return False

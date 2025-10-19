"""
Image downloading utilities.
"""

import os
import hashlib
from typing import Dict, Optional
from urllib.parse import urlparse
import requests
from utils.file_utils import ensure_directory, sanitize_filename
from utils.http_utils import download_image


def generate_image_filename(url: str) -> str:
    """
    Generate a unique filename for an image based on its URL.

    Args:
        url: Image URL

    Returns:
        Unique filename with extension
    """
    # Parse URL to get the path
    parsed = urlparse(url)
    path = parsed.path

    # Get the original filename
    original_filename = os.path.basename(path)

    # Get file extension
    _, ext = os.path.splitext(original_filename)
    if not ext:
        ext = '.jpg'  # Default extension

    # Create hash of full URL for uniqueness
    url_hash = hashlib.md5(url.encode('utf-8')).hexdigest()[:12]

    # Sanitize the original filename (without extension)
    name_part = os.path.splitext(original_filename)[0]
    sanitized_name = sanitize_filename(name_part)[:50]  # Limit length

    # Combine sanitized name with hash
    if sanitized_name:
        filename = f"{sanitized_name}_{url_hash}{ext}"
    else:
        filename = f"image_{url_hash}{ext}"

    return filename


def download_and_save_image(url: str, output_dir: str, session: requests.Session) -> Optional[str]:
    """
    Download an image and save it to the output directory.

    Args:
        url: Image URL to download
        output_dir: Directory where image will be saved
        session: Requests session to use

    Returns:
        Local file path if successful, None otherwise
    """
    try:
        # Ensure output directory exists
        ensure_directory(output_dir)

        # Generate unique filename
        filename = generate_image_filename(url)
        filepath = os.path.join(output_dir, filename)

        # Skip if already exists
        if os.path.isfile(filepath):
            return filepath

        # Download the image
        success = download_image(url, filepath, session)

        if success:
            return filepath
        else:
            return None

    except Exception as e:
        # Log error (we'll add proper logging later)
        return None


def process_page_images(images: list, output_dir: str, session: requests.Session) -> Dict[str, str]:
    """
    Download all images from a page and return URL-to-path mapping.

    Args:
        images: List of tuples (original_src, absolute_url)
        output_dir: Directory where images will be saved
        session: Requests session to use

    Returns:
        Dictionary mapping original URLs to local file paths
    """
    image_mapping = {}

    for original_src, absolute_url in images:
        local_path = download_and_save_image(absolute_url, output_dir, session)

        if local_path:
            # Map the original src (used in HTML/markdown) to local path
            image_mapping[original_src] = local_path
            # Also map the absolute URL to local path
            image_mapping[absolute_url] = local_path

    return image_mapping

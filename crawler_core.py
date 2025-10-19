"""
Core crawler logic for processing individual URLs.
"""

import time
from datetime import datetime
from typing import Optional
import requests

from crawler_state import CrawlerState
from utils.http_utils import fetch_page
from utils.content_extractor import extract_content, extract_title, extract_images
from utils.markdown_converter import html_to_markdown, update_image_references
from utils.image_downloader import process_page_images
from utils.url_utils import url_to_filepath, extract_target_links, normalize_url
from utils.file_utils import save_markdown, file_exists
import config


def process_url(
    url: str,
    depth: int,
    state: CrawlerState,
    cfg: dict,
    session: requests.Session
) -> bool:
    """
    Process a single URL: fetch, extract, convert, save, discover links.

    Args:
        url: URL to process
        depth: Current depth from start URL
        state: Crawler state object
        cfg: Configuration dictionary
        session: Requests session

    Returns:
        True if successful, False otherwise
    """
    try:
        # Normalize URL
        url = normalize_url(url)

        # Check if file already exists
        filepath = url_to_filepath(url, cfg['output_dir'])
        skip_saving = cfg.get('skip_existing', False) and file_exists(filepath)

        if skip_saving:
            print(f"  ⊘ Skipping (exists): {url}")
        else:
            print(f"  ↓ Fetching: {url}")

        # Fetch the page (even if skipping, we need it to discover links)
        html, status_code = fetch_page(url, session, retries=cfg.get('max_retries', 3))

        if html is None:
            print(f"  ✗ Failed to fetch (status {status_code}): {url}")
            state.increment_failed()
            return False

        # Only process content if not skipping
        if not skip_saving:
            # Extract title
            title = extract_title(html)

            # Extract main content
            content_html = extract_content(html)
            if content_html is None:
                print(f"  ⚠ No content found (missing class '{config.CONTENT_CLASS}'): {url}")
                state.increment_failed()
                return False

            # Convert to markdown
            markdown = html_to_markdown(content_html)

            # Process images if enabled
            image_mapping = {}
            if cfg.get('download_images', True):
                images = extract_images(content_html, url)
                if images:
                    print(f"    Found {len(images)} images, downloading...")
                    image_mapping = process_page_images(images, cfg['images_dir'], session)
                    print(f"    Downloaded {len(image_mapping)} images")

                    # Update image references in markdown
                    filepath = url_to_filepath(url, cfg['output_dir'])
                    markdown = update_image_references(markdown, image_mapping, filepath)

            # Create frontmatter
            crawled_at = datetime.utcnow().isoformat() + 'Z'
            frontmatter = {
                'url': url,
                'title': title,
                'crawled_at': crawled_at
            }

            # Save markdown file
            save_markdown(filepath, markdown, frontmatter)
            print(f"  ✓ Saved: {filepath}")

        # Discover and enqueue new links (if not at max depth)
        max_depth = cfg.get('max_depth')
        if max_depth is None or depth < max_depth:
            target_links = extract_target_links(html, url)

            new_links_count = 0
            for link in target_links:
                normalized_link = normalize_url(link)

                # Check if already visited or in queue
                if state.mark_visited(normalized_link):
                    # Successfully marked as visited (wasn't visited before)
                    state.add_to_queue(normalized_link, depth + 1)
                    new_links_count += 1

            if new_links_count > 0:
                print(f"    Discovered {new_links_count} new links")

        # Mark as successfully processed
        state.increment_processed()

        # Rate limiting
        delay_ms = cfg.get('delay_ms', 100)
        if delay_ms > 0:
            time.sleep(delay_ms / 1000.0)

        return True

    except Exception as e:
        print(f"  ✗ Error processing {url}: {e}")
        state.increment_failed()
        return False

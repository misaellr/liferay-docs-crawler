#!/usr/bin/env python3
"""
Integration test for Phase 2: Content Processing
Tests fetching a real Liferay page, extracting content, converting to markdown.
"""

import os
import shutil
from datetime import datetime
from utils.http_utils import create_session, fetch_page
from utils.content_extractor import extract_content, extract_title, extract_images
from utils.markdown_converter import html_to_markdown, add_frontmatter
from utils.url_utils import url_to_filepath
from utils.file_utils import save_markdown


def test_real_page_processing():
    """Test processing a real Liferay documentation page."""
    print("=" * 70)
    print("Phase 2 Integration Test: Real Page Processing")
    print("=" * 70 + "\n")

    # Test with a real Liferay page
    test_url = 'https://learn.liferay.com/w/dxp/index'
    print(f"Testing with URL: {test_url}\n")

    # Create session
    print("1. Creating HTTP session...")
    session = create_session()
    print("   ✓ Session created\n")

    # Fetch page
    print("2. Fetching page...")
    html, status_code = fetch_page(test_url, session)

    if html is None:
        print(f"   ❌ Failed to fetch page (status: {status_code})")
        return False

    print(f"   ✓ Page fetched successfully (status: {status_code})")
    print(f"   ✓ Content length: {len(html)} characters\n")

    # Extract title
    print("3. Extracting title...")
    title = extract_title(html)
    print(f"   ✓ Title: '{title}'\n")

    # Extract content
    print("4. Extracting main content...")
    content_html = extract_content(html)

    if content_html is None:
        print("   ❌ Failed to extract content (class 'layout-content portlet-layout' not found)")
        print("   ℹ️  This might mean the page structure is different than expected")
        return False

    print(f"   ✓ Content extracted ({len(content_html)} characters)\n")

    # Extract images
    print("5. Extracting images...")
    images = extract_images(content_html, test_url)
    print(f"   ✓ Found {len(images)} images\n")

    # Convert to markdown
    print("6. Converting to Markdown...")
    markdown = html_to_markdown(content_html)
    print(f"   ✓ Converted to Markdown ({len(markdown)} characters)\n")

    # Add frontmatter
    print("7. Adding frontmatter...")
    crawled_at = datetime.utcnow().isoformat() + 'Z'
    markdown_with_frontmatter = add_frontmatter(markdown, test_url, title, crawled_at)
    print(f"   ✓ Frontmatter added\n")

    # Save to file
    print("8. Saving to file...")
    output_dir = 'test_output'
    filepath = url_to_filepath(test_url, output_dir)
    print(f"   File path: {filepath}")

    # Create a simple frontmatter dict for testing
    frontmatter = {
        'url': test_url,
        'title': title,
        'crawled_at': crawled_at
    }

    save_markdown(filepath, markdown, frontmatter)
    print(f"   ✓ File saved\n")

    # Verify file was created
    print("9. Verifying output...")
    if not os.path.isfile(filepath):
        print("   ❌ Output file not created!")
        return False

    with open(filepath, 'r', encoding='utf-8') as f:
        saved_content = f.read()

    print(f"   ✓ File exists and is readable")
    print(f"   ✓ File size: {len(saved_content)} characters\n")

    # Show preview
    print("10. Preview of output:")
    print("   " + "-" * 66)
    preview_lines = saved_content.split('\n')[:20]
    for line in preview_lines:
        print(f"   {line}")
    if len(saved_content.split('\n')) > 20:
        print("   ...")
    print("   " + "-" * 66 + "\n")

    print("=" * 70)
    print("✅ INTEGRATION TEST PASSED!")
    print("=" * 70)
    print(f"\nTest output saved to: {filepath}")
    print("You can review the generated markdown file.\n")

    return True


if __name__ == '__main__':
    try:
        # Clean up previous test output
        if os.path.exists('test_output'):
            shutil.rmtree('test_output')

        success = test_real_page_processing()

        if not success:
            print("\n⚠️  Test completed with warnings")
            print("Please review the output above for details.\n")
            exit(1)

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        exit(1)

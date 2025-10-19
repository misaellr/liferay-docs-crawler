#!/usr/bin/env python3
"""
Test script for file utilities.
Tests the acceptance criteria from plan.md Task 1.3
"""

import os
import shutil
from utils.file_utils import (
    sanitize_filename,
    ensure_directory,
    save_markdown,
    calculate_relative_image_path,
    file_exists
)


def test_filename_sanitization():
    """Test filename sanitization function."""
    print("Testing Filename Sanitization...")

    # Test 1: Invalid characters
    result1 = sanitize_filename('file<name>:test?.md')
    # Should replace invalid chars
    assert '<' not in result1 and '>' not in result1 and ':' not in result1 and '?' not in result1
    print(f"✓ Invalid characters removed: 'file<name>:test?.md' -> '{result1}'")

    # Test 2: Normal filename
    result2 = sanitize_filename('normal-filename.md')
    expected2 = 'normal-filename.md'
    assert result2 == expected2
    print(f"✓ Normal filename unchanged: '{result2}'")

    # Test 3: All invalid characters
    result3 = sanitize_filename('<>:"/\\|?*')
    assert result3 != ''  # Should not be empty
    assert '<' not in result3
    print(f"✓ All invalid chars handled: '{result3}'")

    print("✅ Filename Sanitization tests passed!\n")


def test_directory_creation():
    """Test directory creation function."""
    print("Testing Directory Creation...")

    test_dir = 'test_output/nested/deep/path'

    # Clean up if exists
    if os.path.exists('test_output'):
        shutil.rmtree('test_output')

    # Test 1: Create nested directory
    ensure_directory(test_dir)
    assert os.path.isdir(test_dir)
    print(f"✓ Nested directory created: {test_dir}")

    # Test 2: Call again (should not error)
    ensure_directory(test_dir)
    assert os.path.isdir(test_dir)
    print(f"✓ Existing directory handled gracefully")

    # Clean up
    shutil.rmtree('test_output')

    print("✅ Directory Creation tests passed!\n")


def test_markdown_saving():
    """Test markdown file saving with frontmatter."""
    print("Testing Markdown Saving...")

    test_file = 'test_output/test.md'

    # Clean up if exists
    if os.path.exists('test_output'):
        shutil.rmtree('test_output')

    frontmatter = {
        'url': 'https://learn.liferay.com/w/dxp/test',
        'title': 'Test Page',
        'crawled_at': '2025-10-19T10:00:00Z'
    }
    content = '# Test\n\nThis is content.'

    # Save markdown
    save_markdown(test_file, content, frontmatter)

    # Verify file exists
    assert file_exists(test_file)
    print(f"✓ File created: {test_file}")

    # Read and verify content
    with open(test_file, 'r', encoding='utf-8') as f:
        file_content = f.read()

    # Check for frontmatter
    assert '---' in file_content
    assert 'url:' in file_content or 'url :' in file_content
    assert 'https://learn.liferay.com/w/dxp/test' in file_content
    assert 'title:' in file_content or 'title :' in file_content
    assert 'Test Page' in file_content
    assert '# Test' in file_content
    print(f"✓ Frontmatter and content correctly written")

    # Clean up
    shutil.rmtree('test_output')

    print("✅ Markdown Saving tests passed!\n")


def test_relative_path_calculation():
    """Test relative path calculation."""
    print("Testing Relative Path Calculation...")

    # Test 1: Simple case
    result1 = calculate_relative_image_path('output/dxp/page.md', 'output/images/img.png')
    expected1 = '../images/img.png'
    assert result1 == expected1, f"Failed: {result1} != {expected1}"
    print(f"✓ Simple relative path: {result1}")

    # Test 2: Deep nesting
    result2 = calculate_relative_image_path('output/dxp/nested/deep/page.md', 'output/images/img.png')
    expected2 = '../../../images/img.png'
    assert result2 == expected2, f"Failed: {result2} != {expected2}"
    print(f"✓ Deep nesting: {result2}")

    # Test 3: Same directory
    result3 = calculate_relative_image_path('output/images/page.md', 'output/images/img.png')
    expected3 = 'img.png'
    assert result3 == expected3, f"Failed: {result3} != {expected3}"
    print(f"✓ Same directory: {result3}")

    print("✅ Relative Path Calculation tests passed!\n")


if __name__ == '__main__':
    print("=" * 60)
    print("File Utils Test Suite")
    print("=" * 60 + "\n")

    try:
        test_filename_sanitization()
        test_directory_creation()
        test_markdown_saving()
        test_relative_path_calculation()

        print("=" * 60)
        print("ALL TESTS PASSED! ✅")
        print("=" * 60)
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        exit(1)

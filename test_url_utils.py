#!/usr/bin/env python3
"""
Test script for URL utilities.
Tests the acceptance criteria from plan.md Task 1.2
"""

from utils.url_utils import normalize_url, is_target_url, url_to_filepath, extract_links, extract_target_links


def test_url_normalization():
    """Test URL normalization function."""
    print("Testing URL Normalization...")

    # Test 1: Strip fragment
    result1 = normalize_url('https://learn.liferay.com/w/dxp/page#section1')
    expected1 = 'https://learn.liferay.com/w/dxp/page'
    assert result1 == expected1, f"Failed: {result1} != {expected1}"
    print(f"✓ Fragment stripping: {result1}")

    # Test 2: Strip trailing slash and normalize case
    result2 = normalize_url('https://Learn.Liferay.com/w/dxp/page/')
    expected2 = 'https://learn.liferay.com/w/dxp/page'
    assert result2 == expected2, f"Failed: {result2} != {expected2}"
    print(f"✓ Case normalization and trailing slash: {result2}")

    # Test 3: Keep query params, strip fragment
    result3 = normalize_url('https://learn.liferay.com/w/dxp/page?param=value#anchor')
    expected3 = 'https://learn.liferay.com/w/dxp/page?param=value'
    assert result3 == expected3, f"Failed: {result3} != {expected3}"
    print(f"✓ Query params preserved, fragment stripped: {result3}")

    print("✅ URL Normalization tests passed!\n")


def test_url_filtering():
    """Test URL filtering for target patterns."""
    print("Testing URL Filtering...")

    # Test 1: DXP URL
    assert is_target_url('https://learn.liferay.com/w/dxp/getting-started') == True
    print("✓ DXP URL recognized")

    # Test 2: Commerce URL
    assert is_target_url('https://learn.liferay.com/w/commerce/orders') == True
    print("✓ Commerce URL recognized")

    # Test 3: Non-target URL
    assert is_target_url('https://learn.liferay.com/w/other-section/page') == False
    print("✓ Non-target URL rejected")

    # Test 4: External URL
    assert is_target_url('https://external-site.com/page') == False
    print("✓ External URL rejected")

    # Test 5: Analytics Cloud URL
    assert is_target_url('https://learn.liferay.com/w/analytics-cloud/overview') == True
    print("✓ Analytics Cloud URL recognized")

    # Test 6: Liferay Cloud URL
    assert is_target_url('https://learn.liferay.com/w/liferay-cloud/getting-started') == True
    print("✓ Liferay Cloud URL recognized")

    print("✅ URL Filtering tests passed!\n")


def test_url_to_filepath():
    """Test URL to filepath conversion."""
    print("Testing URL to Filepath Conversion...")

    # Test 1: Standard path
    result1 = url_to_filepath('https://learn.liferay.com/w/dxp/building-applications/objects', 'output')
    expected1 = 'output/dxp/building-applications/objects.md'
    assert result1 == expected1, f"Failed: {result1} != {expected1}"
    print(f"✓ Standard path: {result1}")

    # Test 2: Index page
    result2 = url_to_filepath('https://learn.liferay.com/w/analytics-cloud/index', 'output')
    expected2 = 'output/analytics-cloud/index.md'
    assert result2 == expected2, f"Failed: {result2} != {expected2}"
    print(f"✓ Index page: {result2}")

    # Test 3: Root index
    result3 = url_to_filepath('https://learn.liferay.com/w/dxp/', 'output')
    expected3 = 'output/dxp/index.md'
    assert result3 == expected3, f"Failed: {result3} != {expected3}"
    print(f"✓ Root index: {result3}")

    print("✅ URL to Filepath tests passed!\n")


def test_link_extraction():
    """Test link extraction from HTML."""
    print("Testing Link Extraction...")

    html = '''
    <html>
        <body>
            <a href="/w/dxp/page1">Link 1</a>
            <a href="https://learn.liferay.com/w/commerce/page2">Link 2</a>
            <a href="#anchor">Anchor</a>
            <a href="mailto:test@example.com">Email</a>
            <a href="https://external.com/page">External</a>
        </body>
    </html>
    '''

    base_url = 'https://learn.liferay.com/w/dxp/'

    # Extract all links
    all_links = extract_links(html, base_url)
    print(f"✓ Extracted {len(all_links)} links (excluding anchors, mailto, etc.)")

    # Should have resolved relative URL
    assert 'https://learn.liferay.com/w/dxp/page1' in all_links
    print(f"✓ Relative URL resolved: https://learn.liferay.com/w/dxp/page1")

    # Should have absolute URL
    assert 'https://learn.liferay.com/w/commerce/page2' in all_links
    print(f"✓ Absolute URL preserved: https://learn.liferay.com/w/commerce/page2")

    # Extract only target links
    target_links = extract_target_links(html, base_url)
    print(f"✓ Extracted {len(target_links)} target links")

    # Should only have Liferay documentation links
    assert len(target_links) == 2  # page1 and page2
    assert 'https://external.com/page' not in target_links
    print(f"✓ External links filtered out")

    print("✅ Link Extraction tests passed!\n")


if __name__ == '__main__':
    print("=" * 60)
    print("URL Utils Test Suite")
    print("=" * 60 + "\n")

    try:
        test_url_normalization()
        test_url_filtering()
        test_url_to_filepath()
        test_link_extraction()

        print("=" * 60)
        print("ALL TESTS PASSED! ✅")
        print("=" * 60)
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        exit(1)
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        exit(1)

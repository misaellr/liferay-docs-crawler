"""
Configuration constants for the Liferay Documentation Crawler.
"""

# Target URL patterns
TARGET_URL_PATTERNS = [
    'https://learn.liferay.com/w/analytics-cloud',
    'https://learn.liferay.com/w/commerce',
    'https://learn.liferay.com/w/dxp/',
    'https://learn.liferay.com/w/liferay-cloud',
]

# Default configuration
DEFAULT_CONFIG = {
    'start_url': 'https://learn.liferay.com/w/dxp/index',
    'output_dir': './output',
    'images_dir': './output/images',
    'threads': 300,
    'delay_ms': 100,
    'timeout': 30,
    'max_retries': 3,
    'max_pages': None,
    'max_depth': None,
    'overwrite': False,
    'skip_existing': False,
    'resume': False,
    'download_images': True,
    'verbose': False,
    'quiet': False,
    'user_agent': 'Liferay-Docs-Crawler/1.0 (Educational Purpose)',
    'state_file': 'crawler_state.json',
    'log_file': 'crawler.log',
    'error_log_file': 'errors.log',
    'failed_urls_file': 'failed_urls.txt',
}

# HTML content extraction
CONTENT_CLASS = 'layout-content portlet-layout'

# State persistence settings
AUTO_SAVE_INTERVAL = 60  # seconds
AUTO_SAVE_PAGE_COUNT = 100  # save every N pages

# Liferay Documentation Crawler

A multi-threaded web crawler that downloads Liferay documentation from [learn.liferay.com](https://learn.liferay.com) and converts it to Markdown format with a preserved directory structure.

## Features

- ✅ **Multi-threaded crawling** (up to 300 concurrent threads)
- ✅ **HTML to Markdown conversion** with preserved formatting
- ✅ **Image downloading** with local storage and updated references
- ✅ **Directory structure** mirrors documentation URLs
- ✅ **YAML frontmatter** with URL, title, and crawl timestamp
- ✅ **URL deduplication** and normalization
- ✅ **Rate limiting** to respect server resources
- ✅ **Configurable limits** (max pages, max depth)
- ✅ **Resume capability** (skip already crawled pages)

## Requirements

- Python 3.8+
- Internet connection

## Installation

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Quick Start

Basic crawl with default settings (starts from DXP index):

```bash
python crawler.py --max-pages 10
```

This will:
- Crawl up to 10 pages
- Save markdown files to `./output/`
- Download images to `./output/images/`
- Use 300 concurrent threads
- Add 100ms delay between requests

## Usage

### Basic Examples

```bash
# Crawl 50 pages from the DXP documentation
python crawler.py --max-pages 50

# Crawl only 2 levels deep from the start URL
python crawler.py --max-depth 2

# Use fewer threads and longer delay (more polite)
python crawler.py --threads 10 --delay 1000

# Save to a custom output directory
python crawler.py --output ./my-docs

# Start from a different URL
python crawler.py --start-url https://learn.liferay.com/w/commerce/index

# Skip downloading images
python crawler.py --no-images

# Skip already crawled pages (resume crawl)
python crawler.py --skip-existing
```

### All Command-Line Options

```
usage: crawler.py [-h] [--start-url START_URL] [--output OUTPUT]
                  [--threads THREADS] [--delay DELAY] [--max-pages MAX_PAGES]
                  [--max-depth MAX_DEPTH] [--skip-existing] [--no-images]

optional arguments:
  -h, --help            Show this help message and exit

  --start-url START_URL
                        Starting URL (default: https://learn.liferay.com/w/dxp/index)

  --output OUTPUT       Output directory (default: ./output)

  --threads THREADS     Number of concurrent threads (default: 300)
                        Recommended: 10-50 for politeness, up to 300 for speed

  --delay DELAY         Delay between requests in milliseconds (default: 100)
                        Recommended: 100-500ms per thread

  --max-pages MAX_PAGES
                        Maximum number of pages to crawl (default: unlimited)
                        Useful for testing or partial crawls

  --max-depth MAX_DEPTH
                        Maximum crawl depth from start URL (default: unlimited)
                        Depth 1 = start page, Depth 2 = pages linked from start, etc.

  --skip-existing       Skip already crawled pages (check if .md file exists)
                        Useful for resuming interrupted crawls

  --no-images           Skip downloading images (faster, smaller output)
```

## Output Structure

The crawler creates a directory structure that mirrors the documentation URLs:

```
output/
├── images/                           # All downloaded images
│   ├── image1_hash.png
│   ├── image2_hash.jpg
│   └── ...
├── dxp/                              # DXP documentation
│   ├── index.md
│   ├── getting-started.md
│   ├── cloud/
│   │   ├── index.md
│   │   └── ...
│   └── ...
├── commerce/                         # Commerce documentation
│   ├── index.md
│   └── ...
├── analytics-cloud/                  # Analytics Cloud docs
│   └── ...
└── liferay-cloud/                    # Liferay Cloud docs
    └── ...
```

## Markdown File Format

Each markdown file includes YAML frontmatter:

```markdown
---
url: "https://learn.liferay.com/w/dxp/getting-started"
title: Getting Started - Liferay DXP
crawled_at: "2025-10-19T10:30:00Z"
---

# Getting Started

Content here...

![Image description](../images/image_hash.png)
```

## Target Documentation Sections

The crawler automatically discovers and follows links within these documentation sections:

- `https://learn.liferay.com/w/dxp/*` - DXP / Portal
- `https://learn.liferay.com/w/commerce/*` - Commerce
- `https://learn.liferay.com/w/analytics-cloud/*` - Analytics Cloud
- `https://learn.liferay.com/w/liferay-cloud/*` - Liferay Cloud

Links to other sites or sections are ignored.

## Performance Considerations

### Speed vs. Politeness

The default settings (300 threads, 100ms delay) prioritize speed. For a more polite crawl:

```bash
# Conservative settings
python crawler.py --threads 10 --delay 500
```

### Estimated Crawl Times

- **Small test (10 pages)**: ~10-30 seconds
- **Medium (100 pages)**: ~2-5 minutes
- **Large (1000 pages)**: ~20-40 minutes
- **Full site**: Several hours (depends on total pages)

Times vary based on:
- Network speed
- Thread count
- Delay settings
- Server response times

### Disk Space

- Each markdown page: ~5-50KB
- Each image: ~5-200KB
- Estimated for full crawl: 100-500MB

## Troubleshooting

### Import Errors

```bash
ModuleNotFoundError: No module named 'requests'
```

**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

### Permission Errors

```bash
PermissionError: [Errno 13] Permission denied: './output'
```

**Solution**: Specify a writable output directory
```bash
python crawler.py --output ~/liferay-docs
```

### Network Errors

If you see frequent network errors:

1. Reduce thread count: `--threads 10`
2. Increase delay: `--delay 500`
3. Check internet connection
4. Check if site is accessible in browser

### Empty Content

```
⚠ No content found (missing class 'layout-content portlet-layout')
```

This means the page structure is different than expected. The page HTML may have changed or may be dynamically loaded. The crawler skips these pages and continues.

## Advanced Usage

### Full Site Crawl

To crawl the entire Liferay documentation (may take several hours):

```bash
# Recommended settings for full crawl
python crawler.py \
  --threads 50 \
  --delay 200 \
  --output ./liferay-docs-full
```

### Resume After Interruption

If your crawl is interrupted (Ctrl+C or network issue):

```bash
# Resume by skipping already downloaded pages
python crawler.py --skip-existing
```

This checks if the `.md` file already exists before processing each URL.

### Crawl Specific Section

```bash
# Only crawl Commerce documentation
python crawler.py \
  --start-url https://learn.liferay.com/w/commerce/index \
  --output ./commerce-docs

# Only crawl Analytics Cloud
python crawler.py \
  --start-url https://learn.liferay.com/w/analytics-cloud/index \
  --output ./analytics-docs
```

### Test Before Full Crawl

Always test with limits first:

```bash
# Test with 5 pages
python crawler.py --max-pages 5 --threads 3

# Check output quality
ls -R output/
cat output/dxp/index.md
```

## Technical Details

### Architecture

- **Phase 1**: URL normalization and file system utilities
- **Phase 2**: HTTP client, content extraction, markdown conversion
- **Phase 3**: Multi-threaded crawler engine with thread-safe state

### Thread Safety

- Thread-safe URL queue (Python `Queue`)
- Thread-safe visited set (with locks)
- Thread-local HTTP sessions for connection pooling
- Atomic operations for state updates

### Content Extraction

- Targets HTML elements with class `layout-content portlet-layout`
- Extracts title from `<title>` tag or first `<h1>`
- Converts HTML to Markdown using `markdownify` library
- Downloads images and updates references to local paths

### URL Handling

- Normalizes URLs (lowercase domain, strip fragments, sort query params)
- Removes duplicate URLs
- Resolves relative URLs to absolute
- Filters non-target URLs

## Project Files

```
crawler/
├── crawler.py                    # Main entry point with CLI
├── liferay_crawler.py            # Multi-threaded crawler orchestrator
├── crawler_core.py               # Single-URL processing logic
├── crawler_state.py              # Thread-safe state management
├── config.py                     # Configuration constants
├── requirements.txt              # Python dependencies
├── requirements.md               # Full project requirements
├── plan.md                       # Implementation plan
├── README.md                     # This file
└── utils/                        # Utility modules
    ├── url_utils.py              # URL normalization and validation
    ├── file_utils.py             # File system operations
    ├── http_utils.py             # HTTP client and fetching
    ├── content_extractor.py      # HTML content extraction
    ├── markdown_converter.py     # HTML to Markdown conversion
    └── image_downloader.py       # Image downloading
```

## Limitations

- **No JavaScript rendering**: Only static HTML content is extracted (no Selenium/Playwright)
- **Fixed content selector**: Relies on `layout-content portlet-layout` class
- **No authentication**: Cannot access pages requiring login
- **Single start URL**: Must run separately for different starting points

## Future Enhancements

See `plan.md` for potential improvements:

- [ ] State persistence for true resume capability
- [ ] Comprehensive logging to file
- [ ] robots.txt compliance
- [ ] Progress bar UI
- [ ] Export crawl statistics
- [ ] Configuration file support

## License

This is an educational tool for personal documentation archival. Please respect Liferay's Terms of Service and use responsibly.

## Contributing

This project was generated as a learning exercise. Improvements welcome:

1. Test with different documentation sites
2. Improve error handling
3. Add progress visualization
4. Optimize performance
5. Enhance markdown conversion quality

## Support

For issues or questions:

1. Check the Troubleshooting section above
2. Review `requirements.md` for detailed specifications
3. Check `plan.md` for implementation details
4. Examine test files (`test_*.py`) for examples

## Credits

Built with:
- [requests](https://requests.readthedocs.io/) - HTTP library
- [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/) - HTML parsing
- [markdownify](https://github.com/matthewwithanm/python-markdownify) - HTML to Markdown conversion
- [lxml](https://lxml.de/) - Fast XML/HTML parsing

---

**Version**: 1.0
**Last Updated**: 2025-10-19

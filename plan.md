# Liferay Documentation Crawler - Implementation Plan

## Overview
This document outlines the implementation plan with phases, tasks, acceptance criteria, and test scenarios for the Liferay Documentation Crawler project.

---

## Phase 1: Foundation & Core Utilities

**Phase Goal**: Establish project structure and implement fundamental utilities for URL handling and file system operations.

### Phase 1 Acceptance Criteria
- [ ] Project structure created with all necessary directories
- [ ] Dependencies installed and verified
- [ ] URL normalization working correctly for all edge cases
- [ ] File system utilities can create directories and sanitize filenames
- [ ] All utility functions have unit-test-like validation

### Phase 1 Test Scenarios
1. **Project Setup Test**: Run `python crawler.py --help` and verify it doesn't crash
2. **URL Normalization Test**:
   - Input: `https://learn.liferay.com/w/dxp/page#section`, `https://learn.liferay.com/w/dxp/page/`, `https://learn.liferay.com/w/dxp/page`
   - Expected: All normalize to `https://learn.liferay.com/w/dxp/page`
3. **File Path Generation Test**:
   - Input URL: `https://learn.liferay.com/w/dxp/building-applications/objects`
   - Expected path: `output/dxp/building-applications/objects.md`
4. **Filename Sanitization Test**:
   - Input: `invalid<>:"/\|?*name`
   - Expected: `invalid_name` or similar safe variant

---

### Task 1.1: Project Setup and Dependencies

**Description**: Initialize project structure, install dependencies, and create basic configuration.

**Acceptance Criteria**:
- [ ] `requirements.txt` created with all necessary libraries
- [ ] Project directory structure exists:
  ```
  crawler/
  ├── requirements.txt
  ├── requirements.md
  ├── plan.md
  ├── crawler.py (main entry point)
  ├── config.py (configuration constants)
  └── utils/
      ├── __init__.py
      ├── url_utils.py
      ├── file_utils.py
      └── http_utils.py
  ```
- [ ] Dependencies install without errors: `pip install -r requirements.txt`
- [ ] Basic imports work in Python

**Test Scenarios**:
1. **Dependency Installation**:
   - Command: `pip install -r requirements.txt`
   - Expected: All packages install successfully, no errors
2. **Import Test**:
   - Command: `python -c "import requests, bs4, markdownify; print('OK')"`
   - Expected: Prints "OK", no import errors
3. **Project Structure**:
   - Command: `ls -R`
   - Expected: All directories and files exist

---

### Task 1.2: URL Normalization and Validation

**Description**: Implement utilities for URL normalization, validation, and filtering.

**File**: `utils/url_utils.py`

**Functions to Implement**:
- `normalize_url(url: str) -> str`: Normalize URL (strip fragments, trailing slashes, lowercase domain)
- `is_target_url(url: str) -> bool`: Check if URL matches target patterns
- `url_to_filepath(url: str, base_dir: str) -> str`: Convert URL to file system path
- `extract_links(html: str, base_url: str) -> List[str]`: Extract and resolve links from HTML

**Acceptance Criteria**:
- [ ] `normalize_url()` strips fragments, trailing slashes, normalizes domain case
- [ ] `normalize_url()` handles edge cases (missing protocol, query params, etc.)
- [ ] `is_target_url()` correctly identifies URLs matching the four target patterns
- [ ] `url_to_filepath()` generates valid file paths mirroring URL structure
- [ ] `extract_links()` finds all `<a>` tags and resolves relative URLs

**Test Scenarios**:
1. **URL Normalization**:
   - Input: `https://learn.liferay.com/w/dxp/page#section1`
   - Expected: `https://learn.liferay.com/w/dxp/page`

   - Input: `https://Learn.Liferay.com/w/dxp/page/`
   - Expected: `https://learn.liferay.com/w/dxp/page`

   - Input: `https://learn.liferay.com/w/dxp/page?param=value#anchor`
   - Expected: `https://learn.liferay.com/w/dxp/page?param=value`

2. **URL Filtering**:
   - Input: `https://learn.liferay.com/w/dxp/getting-started` → Expected: `True`
   - Input: `https://learn.liferay.com/w/commerce/orders` → Expected: `True`
   - Input: `https://learn.liferay.com/w/other-section/page` → Expected: `False`
   - Input: `https://external-site.com/page` → Expected: `False`

3. **URL to Filepath**:
   - Input: `https://learn.liferay.com/w/dxp/building-applications/objects`
   - Expected: `output/dxp/building-applications/objects.md`

   - Input: `https://learn.liferay.com/w/analytics-cloud/index`
   - Expected: `output/analytics-cloud/index.md`

4. **Link Extraction**:
   - Input HTML: `<a href="/w/dxp/page1">Link</a><a href="https://learn.liferay.com/w/commerce/page2">Link2</a>`
   - Base URL: `https://learn.liferay.com/w/dxp/`
   - Expected: `['https://learn.liferay.com/w/dxp/page1', 'https://learn.liferay.com/w/commerce/page2']`

---

### Task 1.3: File System Utilities

**Description**: Implement utilities for file system operations, directory creation, and filename sanitization.

**File**: `utils/file_utils.py`

**Functions to Implement**:
- `sanitize_filename(filename: str) -> str`: Remove invalid characters from filenames
- `ensure_directory(path: str) -> None`: Create directory if it doesn't exist
- `save_markdown(filepath: str, content: str, frontmatter: dict) -> None`: Save markdown with YAML frontmatter
- `calculate_relative_image_path(markdown_path: str, image_path: str) -> str`: Calculate relative path from markdown to image

**Acceptance Criteria**:
- [ ] `sanitize_filename()` removes/replaces invalid filesystem characters
- [ ] `ensure_directory()` creates nested directories as needed
- [ ] `save_markdown()` writes UTF-8 encoded files with proper YAML frontmatter
- [ ] `calculate_relative_image_path()` generates correct relative paths

**Test Scenarios**:
1. **Filename Sanitization**:
   - Input: `"file<name>:test?.md"`
   - Expected: `"file_name_test_.md"` (or similar safe variant)

   - Input: `"normal-filename.md"`
   - Expected: `"normal-filename.md"` (unchanged)

2. **Directory Creation**:
   - Command: Create `output/test/nested/deep/path/`
   - Expected: All directories created, no errors even if some already exist

3. **Markdown Saving**:
   - Input:
     ```python
     frontmatter = {
         'url': 'https://learn.liferay.com/w/dxp/test',
         'title': 'Test Page',
         'crawled_at': '2025-10-19T10:00:00Z'
     }
     content = '# Test\n\nThis is content.'
     ```
   - Expected file content:
     ```markdown
     ---
     url: https://learn.liferay.com/w/dxp/test
     title: Test Page
     crawled_at: 2025-10-19T10:00:00Z
     ---

     # Test

     This is content.
     ```

4. **Relative Path Calculation**:
   - Markdown: `output/dxp/page.md`
   - Image: `output/images/img.png`
   - Expected: `../images/img.png`

   - Markdown: `output/dxp/nested/deep/page.md`
   - Image: `output/images/img.png`
   - Expected: `../../../images/img.png`

---

## Phase 2: Content Processing

**Phase Goal**: Implement HTML parsing, content extraction, and conversion to Markdown.

### Phase 2 Acceptance Criteria
- [ ] Can fetch a real Liferay page and extract content from `layout-content portlet-layout` element
- [ ] HTML converts cleanly to Markdown preserving structure
- [ ] Images are downloaded and stored in `output/images/`
- [ ] Image references in Markdown updated to point to local files
- [ ] Can process at least one complete page from start to finish

### Phase 2 Test Scenarios
1. **Real Page Test**: Fetch `https://learn.liferay.com/w/dxp/index`
   - Expected: Content extracted, converted to markdown, saved with frontmatter
2. **Image Download Test**: Process a page with images
   - Expected: Images downloaded to `output/images/`, markdown references updated
3. **Markdown Quality Test**: Review generated markdown
   - Expected: Headings, lists, code blocks, links preserved correctly

---

### Task 2.1: HTTP Client and Content Fetcher

**Description**: Implement HTTP client with connection pooling, timeout, and retry logic.

**File**: `utils/http_utils.py`

**Functions to Implement**:
- `create_session() -> requests.Session`: Create configured session with connection pooling
- `fetch_page(url: str, session: requests.Session, retries: int = 3) -> Tuple[str, int]`: Fetch page with retry logic
- `download_image(url: str, filepath: str, session: requests.Session) -> bool`: Download image to file

**Acceptance Criteria**:
- [ ] Session created with appropriate User-Agent header
- [ ] Connection pooling enabled for efficiency
- [ ] Timeout set to 30 seconds
- [ ] Retry logic with exponential backoff (3 retries max)
- [ ] Returns HTML content and HTTP status code
- [ ] Images downloaded successfully

**Test Scenarios**:
1. **Successful Page Fetch**:
   - URL: `https://learn.liferay.com/w/dxp/index`
   - Expected: Returns HTML content (status 200), content contains "layout-content"

2. **Retry on Failure**:
   - Simulate network error
   - Expected: Retries up to 3 times with backoff

3. **Timeout Handling**:
   - Mock slow server (>30s)
   - Expected: Raises timeout exception after 30s

4. **Image Download**:
   - Download a real image from Liferay site
   - Expected: Image file saved, file size > 0, valid image format

---

### Task 2.2: HTML Parser and Content Extractor

**Description**: Extract main content from HTML using the `layout-content portlet-layout` class selector.

**File**: `utils/content_extractor.py`

**Functions to Implement**:
- `extract_content(html: str) -> Optional[str]`: Extract HTML content from target element
- `extract_title(html: str) -> str`: Extract page title from `<title>` or `<h1>`
- `extract_images(content_html: str, base_url: str) -> List[Tuple[str, str]]`: Extract image URLs and their src attributes

**Acceptance Criteria**:
- [ ] Correctly identifies element with class `layout-content portlet-layout`
- [ ] Returns None if element not found
- [ ] Extracts page title from `<title>` tag or first `<h1>`
- [ ] Finds all `<img>` tags and resolves relative URLs
- [ ] Returns list of (original_src, absolute_url) tuples for images

**Test Scenarios**:
1. **Content Extraction from Real Page**:
   - Fetch: `https://learn.liferay.com/w/dxp/index`
   - Expected: Extracts content div, HTML length > 0

2. **Missing Content Element**:
   - HTML: `<html><body><div class="other">Content</div></body></html>`
   - Expected: Returns None, logs warning

3. **Title Extraction**:
   - HTML with title: `<html><head><title>Test Page</title></head></html>`
   - Expected: Returns "Test Page"

   - HTML without title: `<html><body><h1>Header Title</h1></body></html>`
   - Expected: Returns "Header Title"

4. **Image Extraction**:
   - HTML: `<img src="/images/test.png"><img src="https://example.com/logo.jpg">`
   - Base URL: `https://learn.liferay.com`
   - Expected: `[('/images/test.png', 'https://learn.liferay.com/images/test.png'), ('https://example.com/logo.jpg', 'https://example.com/logo.jpg')]`

---

### Task 2.3: HTML to Markdown Converter

**Description**: Convert extracted HTML content to clean Markdown format.

**File**: `utils/markdown_converter.py`

**Functions to Implement**:
- `html_to_markdown(html: str) -> str`: Convert HTML to Markdown using markdownify
- `update_image_references(markdown: str, image_mapping: Dict[str, str]) -> str`: Update image paths to local files
- `add_frontmatter(markdown: str, url: str, title: str, crawled_at: str) -> str`: Add YAML frontmatter

**Acceptance Criteria**:
- [ ] Converts HTML to clean, readable Markdown
- [ ] Preserves headings, lists, code blocks, tables, links
- [ ] Image references updated to point to local paths
- [ ] YAML frontmatter properly formatted
- [ ] Output is valid UTF-8

**Test Scenarios**:
1. **Basic HTML Conversion**:
   - Input: `<h1>Title</h1><p>Paragraph with <strong>bold</strong> and <em>italic</em>.</p>`
   - Expected:
     ```markdown
     # Title

     Paragraph with **bold** and *italic*.
     ```

2. **Code Block Conversion**:
   - Input: `<pre><code class="language-python">def hello():\n    print("Hello")</code></pre>`
   - Expected:
     ````markdown
     ```python
     def hello():
         print("Hello")
     ```
     ````

3. **List Conversion**:
   - Input: `<ul><li>Item 1</li><li>Item 2</li></ul>`
   - Expected:
     ```markdown
     * Item 1
     * Item 2
     ```

4. **Image Reference Update**:
   - Input markdown: `![alt](https://learn.liferay.com/images/test.png)`
   - Mapping: `{'https://learn.liferay.com/images/test.png': 'output/images/test.png'}`
   - Markdown path: `output/dxp/page.md`
   - Expected: `![alt](../images/test.png)`

5. **Frontmatter Addition**:
   - Input: `# Content`
   - Metadata: url, title, timestamp
   - Expected:
     ```markdown
     ---
     url: https://example.com
     title: Test
     crawled_at: 2025-10-19T10:00:00Z
     ---

     # Content
     ```

---

### Task 2.4: Image Downloader

**Description**: Download images from pages and store them locally with proper naming.

**File**: `utils/image_downloader.py`

**Functions to Implement**:
- `generate_image_filename(url: str) -> str`: Generate unique filename for image (hash-based or sanitized URL)
- `download_and_save_image(url: str, output_dir: str, session: requests.Session) -> Optional[str]`: Download image and return local path
- `process_page_images(images: List[str], output_dir: str, session: requests.Session) -> Dict[str, str]`: Download all images, return URL-to-path mapping

**Acceptance Criteria**:
- [ ] Generates unique, collision-free filenames for images
- [ ] Preserves original file extensions
- [ ] Downloads images to `output/images/` directory
- [ ] Returns mapping of original URL to local path
- [ ] Handles download failures gracefully (logs error, continues)
- [ ] Skips already downloaded images (if file exists)

**Test Scenarios**:
1. **Filename Generation**:
   - Input: `https://learn.liferay.com/images/architecture/diagram.png`
   - Expected: `diagram_<hash>.png` or similar unique name

2. **Image Download**:
   - Download real image from Liferay
   - Expected: File saved to `output/images/`, valid image file

3. **Batch Processing**:
   - Input: List of 5 image URLs
   - Expected: All downloaded, mapping returned with 5 entries

4. **Skip Existing**:
   - Download image twice
   - Expected: Second download skipped if file exists, same path returned

5. **Handle Failure**:
   - Include invalid image URL in list
   - Expected: Logs error, continues with other images, invalid URL not in mapping

---

## Phase 3: Crawler Engine

**Phase Goal**: Implement the core crawling logic with multi-threading support.

### Phase 3 Acceptance Criteria
- [ ] Thread-safe URL queue and visited set working correctly
- [ ] Single URL can be crawled end-to-end (fetch, extract, convert, save)
- [ ] Multi-threaded crawler processes multiple URLs concurrently
- [ ] No race conditions or data corruption
- [ ] Crawl respects rate limiting (100ms delay between requests)
- [ ] Can crawl at least 10-20 pages successfully

### Phase 3 Test Scenarios
1. **Single Page Crawl**: Process one page completely
   - Expected: Markdown file created with correct structure and frontmatter
2. **Multi-Page Crawl**: Crawl 10 pages with `--max-pages 10`
   - Expected: 10 markdown files created, no duplicates, all valid
3. **Concurrency Test**: Run with 50 threads on 100 pages
   - Expected: All pages processed, no crashes, no duplicate processing
4. **Rate Limiting Test**: Monitor request timing
   - Expected: Minimum 100ms between requests per thread

---

### Task 3.1: Thread-Safe Data Structures

**Description**: Implement thread-safe queue and visited set for managing crawl state.

**File**: `crawler_state.py`

**Class to Implement**:
```python
class CrawlerState:
    def __init__(self):
        self.visited: Set[str]  # Thread-safe set of visited URLs
        self.queue: Queue[Tuple[str, int]]  # Queue of (url, depth) tuples
        self.lock: threading.Lock

    def is_visited(self, url: str) -> bool
    def mark_visited(self, url: str) -> None
    def add_to_queue(self, url: str, depth: int) -> None
    def get_from_queue(self) -> Optional[Tuple[str, int]]
    def queue_size(self) -> int
    def visited_count(self) -> int
```

**Acceptance Criteria**:
- [ ] Thread-safe operations using locks or thread-safe collections
- [ ] `is_visited()` and `mark_visited()` are atomic
- [ ] Queue supports concurrent producers and consumers
- [ ] No race conditions when multiple threads access simultaneously
- [ ] Depth tracking for max-depth limiting

**Test Scenarios**:
1. **Concurrent Visited Check**:
   - 10 threads simultaneously check and mark same URL
   - Expected: Only one thread marks it as visited, others see it as already visited

2. **Queue Operations**:
   - Producer adds 100 URLs
   - 10 consumer threads dequeue
   - Expected: All 100 URLs processed exactly once, no duplicates or losses

3. **State Queries**:
   - Add 50 URLs to visited, 30 to queue
   - Expected: `visited_count()` returns 50, `queue_size()` returns 30

---

### Task 3.2: Single-Threaded Crawler Core

**Description**: Implement core crawling logic for processing a single URL (fetch, extract, convert, save, discover links).

**File**: `crawler_core.py`

**Function to Implement**:
```python
def process_url(
    url: str,
    depth: int,
    state: CrawlerState,
    config: dict,
    session: requests.Session
) -> bool:
    """
    Process a single URL: fetch, extract, convert, save, discover links.
    Returns True if successful, False otherwise.
    """
```

**Acceptance Criteria**:
- [ ] Fetches page HTML
- [ ] Extracts content using `layout-content portlet-layout` selector
- [ ] Converts HTML to Markdown
- [ ] Processes and downloads images
- [ ] Saves Markdown file with frontmatter
- [ ] Discovers and enqueues new links (respecting depth limit)
- [ ] Respects rate limiting (delay after request)
- [ ] Returns success/failure status

**Test Scenarios**:
1. **Complete Single URL Processing**:
   - URL: `https://learn.liferay.com/w/dxp/index`
   - Expected:
     - Markdown file created at `output/dxp/index.md`
     - Contains frontmatter with correct URL
     - Images downloaded
     - New links added to queue

2. **Content Extraction Failure**:
   - URL with no `layout-content portlet-layout` element
   - Expected: Logs warning, returns False, no file created

3. **Link Discovery**:
   - Process page with 10 links (5 target URLs, 5 external)
   - Expected: Only 5 target URLs added to queue

4. **Depth Limiting**:
   - Process URL at depth 5 with max_depth=5
   - Expected: Page processed, but no new links added to queue

---

### Task 3.3: Multi-Threaded Crawler

**Description**: Implement main crawler orchestration with ThreadPoolExecutor.

**File**: `crawler.py`

**Class to Implement**:
```python
class Crawler:
    def __init__(self, config: dict):
        self.config = config
        self.state = CrawlerState()
        self.session = create_session()

    def crawl(self, start_url: str) -> None:
        """Main crawling loop with thread pool"""
```

**Acceptance Criteria**:
- [ ] Uses `ThreadPoolExecutor` with configurable worker count
- [ ] Initializes with start URL in queue
- [ ] Distributes work across threads
- [ ] Gracefully handles thread exceptions
- [ ] Stops when queue is empty or max_pages reached
- [ ] Implements rate limiting per thread
- [ ] Clean shutdown of thread pool

**Test Scenarios**:
1. **Small Crawl (10 pages)**:
   - Command: `python crawler.py --max-pages 10`
   - Expected: Processes 10 pages, creates 10 markdown files, stops

2. **Thread Count**:
   - Command: `python crawler.py --threads 5 --max-pages 20`
   - Expected: Uses 5 threads, processes 20 pages

3. **Depth Limiting**:
   - Command: `python crawler.py --max-depth 2`
   - Expected: Only crawls pages within 2 levels of start URL

4. **Rate Limiting**:
   - Monitor request timestamps with 10 threads
   - Expected: Each thread respects 100ms delay between requests

5. **Graceful Shutdown**:
   - Start crawl, interrupt with Ctrl+C
   - Expected: Threads shut down cleanly, partial results saved

---

## Phase 4: State Management & Resilience

**Phase Goal**: Add persistence, error handling, and recovery capabilities.

### Phase 4 Acceptance Criteria
- [ ] Crawl state can be saved to disk
- [ ] Can resume interrupted crawl from saved state
- [ ] Network errors handled gracefully with retries
- [ ] Comprehensive logging of all operations
- [ ] Statistics tracked and displayed
- [ ] Failed URLs logged for review

### Phase 4 Test Scenarios
1. **State Persistence**:
   - Crawl 50 pages, interrupt
   - Expected: State saved to `crawler_state.json`
2. **Resume Test**:
   - Resume previous crawl with `--resume`
   - Expected: Continues from where it left off, no duplicate processing
3. **Error Recovery**:
   - Include invalid URL in crawl
   - Expected: Logged as failed, crawl continues
4. **Statistics Test**:
   - Crawl 100 pages
   - Expected: Final report shows counts, success rate, duration

---

### Task 4.1: State Persistence

**Description**: Save and load crawler state to/from disk for resume capability.

**File**: `state_persistence.py`

**Functions to Implement**:
- `save_state(state: CrawlerState, stats: dict, filepath: str) -> None`: Save state to JSON
- `load_state(filepath: str) -> Tuple[CrawlerState, dict]`: Load state from JSON
- `state_exists(filepath: str) -> bool`: Check if state file exists

**Acceptance Criteria**:
- [ ] State saved as JSON including visited URLs, queue, statistics
- [ ] Automatic periodic saving (e.g., every 100 URLs or 60 seconds)
- [ ] State can be loaded and crawler resumes correctly
- [ ] Handles corrupted state files gracefully
- [ ] State file includes timestamp and metadata

**Test Scenarios**:
1. **Save State**:
   - Crawl 50 pages, force save
   - Expected: `crawler_state.json` created with 50 visited URLs

2. **Load State**:
   - Load saved state
   - Expected: CrawlerState object restored with same visited/queue contents

3. **Resume Crawl**:
   - Crawl 30 pages, save, stop
   - Resume with `--resume`
   - Expected: Continues from URL 31, doesn't re-process first 30

4. **Corrupted State**:
   - Corrupt state JSON file
   - Expected: Warning logged, starts fresh crawl

5. **Auto-Save**:
   - Crawl with auto-save enabled
   - Expected: State file updated periodically during crawl

---

### Task 4.2: Error Handling and Retry Logic

**Description**: Comprehensive error handling for network, parsing, and file system errors.

**File**: Update `crawler_core.py` and `utils/http_utils.py`

**Error Scenarios to Handle**:
- Network errors (timeouts, connection refused, DNS failures)
- HTTP errors (404, 500, etc.)
- Parsing errors (malformed HTML, missing content)
- File system errors (permissions, disk full)

**Acceptance Criteria**:
- [ ] Network errors retry up to 3 times with exponential backoff
- [ ] Failed URLs logged to `failed_urls.txt`
- [ ] HTTP 404 logged but not retried
- [ ] Parsing errors logged, page skipped
- [ ] File system errors logged and handled gracefully
- [ ] Crawler continues after errors, doesn't crash

**Test Scenarios**:
1. **Network Retry**:
   - Mock intermittent network failure
   - Expected: Retries 3 times, succeeds on retry

2. **HTTP 404 Handling**:
   - Include non-existent URL in crawl
   - Expected: Logged as failed (404), no retries, crawl continues

3. **Parsing Error**:
   - Page with no content area
   - Expected: Warning logged, page skipped, crawl continues

4. **File System Error**:
   - Make output directory read-only
   - Expected: Error logged, crawl continues (or fails gracefully)

5. **Failed URL Log**:
   - Crawl with some failures
   - Expected: `failed_urls.txt` contains all failed URLs with error messages

---

### Task 4.3: Logging and Statistics

**Description**: Implement comprehensive logging and real-time statistics tracking.

**File**: `utils/logging_utils.py` and `stats.py`

**Logging Requirements**:
- Console output with progress indicators
- Detailed log file (`crawler.log`)
- Separate error log (`errors.log`)
- Configurable verbosity (--verbose, --quiet)

**Statistics to Track**:
- Total URLs discovered
- Total URLs processed
- Total URLs failed
- Total files created
- Total images downloaded
- Data volume downloaded (bytes)
- Elapsed time
- URLs per second

**Acceptance Criteria**:
- [ ] Console shows real-time progress (e.g., "Processed 45/100 URLs...")
- [ ] Log file contains detailed operation logs
- [ ] Error log contains only errors and warnings
- [ ] Statistics updated in real-time
- [ ] Final summary report printed at end
- [ ] Verbose mode shows debug information
- [ ] Quiet mode shows minimal output

**Test Scenarios**:
1. **Console Progress**:
   - Crawl 50 pages
   - Expected: Console shows periodic progress updates

2. **Log Files**:
   - Check `crawler.log` after crawl
   - Expected: Contains entries for each URL processed, timestamps

3. **Error Log**:
   - Crawl with some failures
   - Expected: `errors.log` contains only errors, with timestamps and details

4. **Statistics Summary**:
   - Complete crawl
   - Expected: Final report shows:
     ```
     Crawl Summary:
     - Total URLs discovered: 150
     - Total URLs processed: 100
     - Total URLs failed: 5
     - Total files created: 95
     - Total images downloaded: 230
     - Elapsed time: 5m 23s
     - Average speed: 0.31 URLs/sec
     ```

5. **Verbosity Control**:
   - Run with `--verbose`: Expected: Debug messages shown
   - Run with `--quiet`: Expected: Only critical messages shown

---

## Phase 5: CLI & User Interface

**Phase Goal**: Create polished command-line interface with all configuration options and documentation.

### Phase 5 Acceptance Criteria
- [ ] All CLI options working as specified
- [ ] Help text clear and comprehensive
- [ ] README with installation and usage instructions
- [ ] Example commands provided
- [ ] Error messages helpful and actionable

### Phase 5 Test Scenarios
1. **Help Command**:
   - Command: `python crawler.py --help`
   - Expected: Shows all options with descriptions
2. **All CLI Options**:
   - Test each option individually
   - Expected: Each works as documented
3. **README Accuracy**:
   - Follow README instructions from scratch
   - Expected: Can install and run successfully

---

### Task 5.1: CLI Argument Parsing

**Description**: Implement complete CLI with argparse supporting all configuration options.

**File**: `cli.py`

**Arguments to Implement**:
- `--start-url URL`: Starting URL (default: https://learn.liferay.com/w/dxp/index)
- `--output DIR`: Output directory (default: ./output)
- `--threads N`: Number of threads (default: 300)
- `--delay MS`: Delay between requests in ms (default: 100)
- `--max-pages N`: Maximum pages to crawl (optional)
- `--max-depth N`: Maximum crawl depth (optional)
- `--overwrite`: Overwrite existing files
- `--skip-existing`: Skip already crawled pages
- `--resume`: Resume from saved state
- `--no-images`: Skip image downloading
- `--verbose`: Verbose logging
- `--quiet`: Minimal output

**Acceptance Criteria**:
- [ ] All arguments parsed correctly
- [ ] Defaults applied when arguments not provided
- [ ] Mutually exclusive options handled (e.g., --overwrite vs --skip-existing)
- [ ] Validation of argument values (e.g., threads > 0)
- [ ] Help text comprehensive and clear
- [ ] Config dict created from arguments

**Test Scenarios**:
1. **Default Arguments**:
   - Command: `python crawler.py`
   - Expected: Uses all defaults, starts crawling from default URL

2. **Custom Configuration**:
   - Command: `python crawler.py --threads 50 --delay 200 --max-pages 100 --output ./my-docs`
   - Expected: Uses specified values

3. **Help Text**:
   - Command: `python crawler.py --help`
   - Expected: Shows all options with descriptions, examples

4. **Argument Validation**:
   - Command: `python crawler.py --threads 0`
   - Expected: Error: "threads must be > 0"

   - Command: `python crawler.py --delay -100`
   - Expected: Error: "delay must be >= 0"

5. **Mutual Exclusivity**:
   - Command: `python crawler.py --overwrite --skip-existing`
   - Expected: Error: "Cannot use both --overwrite and --skip-existing"

---

### Task 5.2: Progress Indicators and User Feedback

**Description**: Enhance user experience with progress bars, ETA, and clear status messages.

**File**: Update `crawler.py` and logging

**Features to Implement**:
- Real-time progress display (e.g., "Processed 45/100 [45%] | ETA: 2m 15s")
- Periodic status updates
- Clear start/completion messages
- Colorized output (optional, using colorama)

**Acceptance Criteria**:
- [ ] Progress shown in console during crawl
- [ ] ETA calculated and displayed
- [ ] Status messages clear and informative
- [ ] Works correctly with different verbosity levels
- [ ] No output clutter in quiet mode

**Test Scenarios**:
1. **Progress Display**:
   - Crawl with `--max-pages 100`
   - Expected: Console shows "Processing: 45/100 (45%) | Rate: 2.1 pages/sec | ETA: 26s"

2. **Status Messages**:
   - Start crawl
   - Expected:
     ```
     Starting Liferay Documentation Crawler
     Start URL: https://learn.liferay.com/w/dxp/index
     Output: ./output
     Threads: 300
     Max pages: unlimited

     [Progress updates...]

     Crawl completed successfully!
     Total time: 5m 23s
     Pages processed: 450
     ```

3. **Quiet Mode**:
   - Run with `--quiet`
   - Expected: Minimal output, only final summary

---

### Task 5.3: Documentation

**Description**: Create comprehensive README and usage documentation.

**Files to Create**:
- `README.md`: Installation, usage, features
- Update `requirements.md` with final implementation notes
- Code comments and docstrings

**README Sections**:
1. Overview and features
2. Installation instructions
3. Quick start
4. Usage examples
5. Configuration options
6. Troubleshooting
7. License and credits

**Acceptance Criteria**:
- [ ] README covers all functionality
- [ ] Installation steps tested and work
- [ ] Usage examples are accurate
- [ ] All CLI options documented
- [ ] Troubleshooting section covers common issues
- [ ] Code has docstrings for all public functions

**Test Scenarios**:
1. **Fresh Installation**:
   - Follow README from scratch on clean system
   - Expected: Can install and run successfully

2. **Example Commands**:
   - Run each example command from README
   - Expected: All work as documented

3. **Documentation Accuracy**:
   - Verify CLI options in README match actual implementation
   - Expected: All documented options exist and work

---

## Phase 6: Final Testing and Optimization (Optional Enhancement)

**Phase Goal**: Comprehensive testing and performance optimization.

### Phase 6 Acceptance Criteria
- [ ] Successfully crawl entire Liferay documentation (all 4 sections)
- [ ] No crashes or data corruption
- [ ] Performance meets expectations (reasonable completion time)
- [ ] Output quality verified (random sample of markdown files)

### Phase 6 Test Scenarios
1. **Full Site Crawl**:
   - Command: `python crawler.py` (no limits)
   - Expected: Crawls all pages, completes successfully

2. **Large Scale Test**:
   - Crawl with 300 threads
   - Expected: Handles concurrency well, no crashes

3. **Quality Check**:
   - Manually review 20 random markdown files
   - Expected: Proper formatting, images work, frontmatter correct

4. **Resumability Test**:
   - Start large crawl, interrupt halfway, resume
   - Expected: Resumes correctly, completes successfully

---

## Summary Checklist

### Phase 1: Foundation ✓
- [ ] Project setup complete
- [ ] URL utilities working
- [ ] File utilities working

### Phase 2: Content Processing ✓
- [ ] HTTP client working
- [ ] Content extraction working
- [ ] Markdown conversion working
- [ ] Image downloading working

### Phase 3: Crawler Engine ✓
- [ ] Thread-safe state management
- [ ] Single-page crawling working
- [ ] Multi-threaded crawling working

### Phase 4: Resilience ✓
- [ ] State persistence working
- [ ] Error handling comprehensive
- [ ] Logging and statistics working

### Phase 5: CLI & Docs ✓
- [ ] CLI complete and tested
- [ ] Progress indicators working
- [ ] Documentation complete

### Phase 6: Final Testing ✓
- [ ] Full site crawl successful
- [ ] Quality verified
- [ ] Performance acceptable

---

## Implementation Order

**Recommended sequence:**

1. **Phase 1** → **Phase 2** → **Phase 3.1** → **Phase 3.2**
2. Test single-page end-to-end crawling
3. **Phase 3.3** → **Phase 4**
4. Test multi-page crawling with resilience
5. **Phase 5**
6. Final integration testing and optimization

**Development approach:**
- Build incrementally, test each component before moving forward
- Use real Liferay pages for testing early and often
- Start with small crawls (1-10 pages) before attempting large scale
- Verify thread safety with concurrent tests
- Validate output quality regularly

# Liferay Documentation Crawler - Requirements

## 1. Project Overview
A multi-threaded web crawler to download and convert Liferay documentation from their learning portal into markdown files, preserving the documentation hierarchy structure.

## 2. Functional Requirements

### 2.1 Crawling Scope
- **Starting URL**: `https://learn.liferay.com/w/dxp/index`
- **Target URL Patterns** (to be crawled recursively):
  - `https://learn.liferay.com/w/analytics-cloud/*`
  - `https://learn.liferay.com/w/commerce/*`
  - `https://learn.liferay.com/w/dxp/*`
  - `https://learn.liferay.com/w/liferay-cloud/*`

### 2.2 Content Extraction
- **Target HTML Element**: Elements with class `layout-content portlet-layout`
- **Uniqueness**: This class should uniquely identify the main content area on each page
- **Content Type**: HTML content to be converted to Markdown

### 2.3 Content Transformation
- Convert extracted HTML content to clean, readable Markdown format
- Preserve:
  - Headings hierarchy
  - Links (internal and external)
  - Code blocks
  - Lists (ordered and unordered)
  - Tables
  - Images (with references)
  - Inline formatting (bold, italic, code)

### 2.4 File Persistence
- **Directory Structure**: Mirror the URL path structure
  - Example: `https://learn.liferay.com/w/dxp/building-applications/objects`
  - Should create: `./output/dxp/building-applications/objects.md`
- **File Naming**: Use the last URL segment as filename (with `.md` extension)
- **Special Cases**:
  - Index pages should be saved as `index.md`
  - URL fragments (anchors) are stripped - treated as same page
  - Sanitize filenames (remove invalid characters)
  - Normalize URLs to prevent duplicates

### 2.5 Link Discovery
- Extract all `<a>` tags from each page
- Filter links matching the target URL patterns
- Add to crawl queue if not already visited
- Track visited URLs to prevent duplicate processing

## 3. Technical Requirements

### 3.1 Multi-threading
- **Maximum Threads**: 300 concurrent threads
- **Thread Safety**: Ensure thread-safe access to:
  - Visited URLs set
  - Crawl queue
  - File I/O operations
  - Statistics/counters

### 3.2 Performance
- Implement connection pooling for HTTP requests
- Use async I/O where possible
- Queue-based task distribution
- Efficient URL deduplication

### 3.3 Error Handling
- **Network Errors**:
  - Retry failed requests (max 3 retries with exponential backoff)
  - Handle timeouts gracefully
  - Skip unreachable pages and log errors
- **Parsing Errors**:
  - Handle malformed HTML
  - Continue crawling even if content extraction fails on one page
- **File System Errors**:
  - Handle permission issues
  - Manage disk space concerns
  - Handle long path names

### 3.4 Politeness & Rate Limiting
- **Respect robots.txt**: Check and honor Liferay's robots.txt
- **Rate Limiting**: Implement configurable delay between requests
- **User-Agent**: Set appropriate User-Agent header
- **Connection Limits**: Respect server connection limits despite 300 thread capability

## 4. Data Requirements

### 4.1 URL Management
- **Visited URLs**: Store in a set/database to prevent reprocessing
- **Queue**: Maintain pending URLs to be crawled
- **Failed URLs**: Track and log failed URLs for review

### 4.2 Metadata
- Store metadata for each page:
  - Original URL
  - Crawl timestamp
  - HTTP status code
  - File path

### 4.3 Statistics
- Track crawling progress:
  - Total URLs discovered
  - Total URLs processed
  - Total URLs failed
  - Total files created
  - Data volume downloaded
  - Elapsed time

## 5. Output Requirements

### 5.1 Directory Structure
```
./output/
├── images/                  # Centralized image storage
│   ├── image1.png
│   ├── image2.jpg
│   └── ...
├── analytics-cloud/
│   ├── index.md
│   ├── topic-1/
│   │   └── subtopic.md
│   └── topic-2.md
├── commerce/
│   └── ...
├── dxp/
│   └── ...
└── liferay-cloud/
    └── ...
```

### 5.2 Markdown Files
- UTF-8 encoding
- Clean formatting
- Preserve relative links where possible
- **Required**: YAML frontmatter with metadata (URL, title, crawl date)
- Image references updated to point to `../images/` or appropriate relative path

### 5.3 Logs
- **Progress Log**: Real-time progress updates
- **Error Log**: Failed URLs and error details
- **Summary Report**: Final statistics and completion status

## 6. Configuration

### 6.1 Configurable Parameters (via CLI)
- Maximum threads (default: 300, configurable via `--threads`)
- Request timeout (default: 30 seconds)
- Retry attempts (default: 3)
- Delay between requests (default: 100ms, configurable via `--delay`)
- Output directory path (default: ./output, configurable via `--output`)
- User-Agent string
- Overwrite vs skip existing files (via `--overwrite` or `--skip-existing`)
- Max pages to crawl (optional limit via `--max-pages`)
- Max crawl depth (optional limit via `--max-depth`)
- Resume from saved state (via `--resume`)
- Skip image downloads (via `--no-images`)
- Verbosity level (via `--verbose` or `--quiet`)

## 7. Technology Stack - FINALIZED DECISIONS

### 7.1 Programming Language
- **Selected: Python**
  - Primary libraries:
    - `requests` - HTTP client with connection pooling
    - `BeautifulSoup4` with `lxml` parser - HTML parsing and DOM traversal
    - `markdownify` - HTML to Markdown conversion
    - `concurrent.futures.ThreadPoolExecutor` - Multi-threading management
    - `urllib3` - URL parsing and normalization

### 7.2 Implementation Details
- **Threading**: Use `ThreadPoolExecutor` for I/O-bound concurrent operations (300 workers max)
- **No Headless Browser**: Simple HTTP requests only (faster, lighter)
- **Why Python for this project**:
  - GIL is not an issue for I/O-bound web crawling
  - Rich ecosystem with mature libraries
  - Simple thread pool implementation
  - Easy to maintain and extend

## 7.3 Finalized Feature Decisions

### Images & Assets
- **Download Strategy**: Download all images locally
- **Storage Location**: Centralized folder `./output/images/`
- **Markdown References**: Update image references in markdown to point to local files
- **Naming**: Use original filename or hash to prevent collisions

### URL Handling
- **Fragment/Anchor Handling**: Strip URL fragments (e.g., `#section1`) - treat as same page
- **Normalization**:
  - Remove trailing slashes
  - Sort query parameters
  - Lowercase domains
  - Strip fragments
  - Treat normalized duplicates as single page

### Markdown Output
- **Frontmatter**: Include YAML frontmatter in each markdown file:
  ```yaml
  ---
  url: https://learn.liferay.com/w/dxp/page
  title: Page Title
  crawled_at: 2025-10-19T14:30:00Z
  ---
  ```
- **Encoding**: UTF-8
- **Format**: Clean, readable markdown preserving structure

### Rate Limiting
- **Delay Between Requests**: 100ms (configurable)
- **Rationale**: Balance between speed and politeness

### Resume/Recovery
- **State Persistence**: Save crawl state periodically to disk
- **State File**: JSON file with visited URLs, queue, statistics
- **Auto-resume**: Detect existing state on startup and offer resume option

### CLI Configuration Options
- `--overwrite` / `--skip-existing`: Control behavior for existing files
- `--max-pages N`: Limit total pages crawled (for testing)
- `--max-depth N`: Limit crawl depth from starting URL
- `--threads N`: Number of concurrent threads (default: 300)
- `--delay MS`: Delay between requests in milliseconds (default: 100)
- `--output DIR`: Output directory (default: ./output)
- `--resume`: Resume from saved state
- `--no-images`: Skip image downloading
- `--verbose` / `--quiet`: Control log verbosity

## 8. Non-Functional Requirements

### 8.1 Reliability
- Resume capability (save state periodically)
- Crash recovery
- Consistent output even with concurrent processing

### 8.2 Maintainability
- Clean, documented code
- Modular architecture
- Easy to extend/modify URL patterns
- Configuration file support

### 8.3 Usability
- Clear progress indicators
- Verbose/quiet modes
- Dry-run option
- Ability to crawl specific sections only

## 9. Implementation Phases

### Phase 1: Core Crawler
- Single-threaded proof of concept
- URL discovery and filtering
- Content extraction
- HTML to Markdown conversion

### Phase 2: Concurrency
- Implement multi-threading
- Thread-safe queue and visited set
- Performance optimization

### Phase 3: Robustness
- Error handling and retries
- Rate limiting and politeness
- Logging and statistics

### Phase 4: Polish
- Configuration file support
- Resume/recovery features
- Documentation and testing

## 10. Constraints & Considerations

### 10.1 Legal/Ethical
- Ensure crawling complies with Liferay's Terms of Service
- Respect robots.txt
- Don't overload their servers

### 10.2 Technical Constraints
- Memory usage with 300 threads
- Disk space for downloaded content
- Network bandwidth

### 10.3 Edge Cases
- Pages with no content area (log warning, skip)
- Duplicate URLs with different parameters (normalize and deduplicate)
- Circular link references (visited set prevents infinite loops)
- Very deep nesting levels (optional max-depth limit)
- Special characters in URLs/filenames (sanitize)
- **Note**: Dynamic content loaded via JavaScript will NOT be captured (simple HTTP only)

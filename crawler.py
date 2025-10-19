#!/usr/bin/env python3
"""
Liferay Documentation Crawler
Main entry point for the crawler application.
"""

import sys
import argparse
from liferay_crawler import LiferayCrawler
import config


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Crawl Liferay documentation and convert to Markdown'
    )

    parser.add_argument(
        '--start-url',
        default=config.DEFAULT_CONFIG['start_url'],
        help=f"Starting URL (default: {config.DEFAULT_CONFIG['start_url']})"
    )

    parser.add_argument(
        '--output',
        default=config.DEFAULT_CONFIG['output_dir'],
        help=f"Output directory (default: {config.DEFAULT_CONFIG['output_dir']})"
    )

    parser.add_argument(
        '--threads',
        type=int,
        default=config.DEFAULT_CONFIG['threads'],
        help=f"Number of concurrent threads (default: {config.DEFAULT_CONFIG['threads']})"
    )

    parser.add_argument(
        '--delay',
        type=int,
        default=config.DEFAULT_CONFIG['delay_ms'],
        help=f"Delay between requests in ms (default: {config.DEFAULT_CONFIG['delay_ms']})"
    )

    parser.add_argument(
        '--max-pages',
        type=int,
        default=None,
        help='Maximum number of pages to crawl (default: unlimited)'
    )

    parser.add_argument(
        '--max-depth',
        type=int,
        default=None,
        help='Maximum crawl depth (default: unlimited)'
    )

    parser.add_argument(
        '--skip-existing',
        action='store_true',
        help='Skip already crawled pages'
    )

    parser.add_argument(
        '--no-images',
        action='store_true',
        help='Skip downloading images'
    )

    return parser.parse_args()


def main():
    """Main entry point for the crawler."""
    args = parse_args()

    # Build configuration from args
    cfg = config.DEFAULT_CONFIG.copy()
    cfg['start_url'] = args.start_url
    cfg['output_dir'] = args.output
    cfg['images_dir'] = f"{args.output}/images"
    cfg['threads'] = args.threads
    cfg['delay_ms'] = args.delay
    cfg['max_pages'] = args.max_pages
    cfg['max_depth'] = args.max_depth
    cfg['skip_existing'] = args.skip_existing
    cfg['download_images'] = not args.no_images

    # Create and run crawler
    crawler = LiferayCrawler(cfg)
    crawler.crawl(args.start_url)

    return 0


if __name__ == '__main__':
    sys.exit(main())

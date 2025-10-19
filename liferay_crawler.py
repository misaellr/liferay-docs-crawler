"""
Main crawler class with multi-threaded execution.
"""

import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Optional

from crawler_state import CrawlerState
from crawler_core import process_url
from utils.http_utils import create_session
from utils.url_utils import normalize_url
import config


class LiferayCrawler:
    """Main crawler orchestrator with multi-threading support."""

    def __init__(self, cfg: dict):
        """
        Initialize crawler.

        Args:
            cfg: Configuration dictionary
        """
        self.config = cfg
        self.state = CrawlerState()
        self.sessions = {}  # Thread-local sessions
        self.sessions_lock = threading.Lock()
        self.start_time = None
        self.stop_requested = False

    def get_session(self) -> 'requests.Session':
        """
        Get or create a session for the current thread.

        Returns:
            Requests session
        """
        thread_id = threading.get_ident()

        with self.sessions_lock:
            if thread_id not in self.sessions:
                self.sessions[thread_id] = create_session()

            return self.sessions[thread_id]

    def worker_task(self) -> bool:
        """
        Worker task that processes URLs from the queue.

        Returns:
            True if work was done, False if queue was empty
        """
        # Get URL from queue
        item = self.state.get_from_queue(timeout=0.5)
        if item is None:
            return False  # Queue is empty

        url, depth = item

        # Get thread-local session
        session = self.get_session()

        # Process the URL
        process_url(url, depth, self.state, self.config, session)

        return True

    def should_stop(self) -> bool:
        """
        Check if crawler should stop.

        Returns:
            True if should stop, False otherwise
        """
        if self.stop_requested:
            return True

        # Check max_pages limit
        max_pages = self.config.get('max_pages')
        if max_pages and self.state.get_stats()['processed'] >= max_pages:
            return True

        return False

    def print_progress(self) -> None:
        """Print current progress."""
        stats = self.state.get_stats()

        # Calculate elapsed time
        elapsed = time.time() - self.start_time if self.start_time else 0
        elapsed_str = time.strftime("%H:%M:%S", time.gmtime(elapsed))

        # Calculate rate
        rate = stats['processed'] / elapsed if elapsed > 0 else 0

        print(f"\n📊 Progress: {stats['processed']} processed | "
              f"{stats['failed']} failed | "
              f"{stats['queued']} queued | "
              f"{stats['visited']} visited | "
              f"⏱️  {elapsed_str} | "
              f"🚀 {rate:.2f} pages/sec")

    def crawl(self, start_url: str) -> None:
        """
        Main crawling loop with thread pool.

        Args:
            start_url: Starting URL for the crawl
        """
        print("\n" + "=" * 70)
        print("🕷️  Liferay Documentation Crawler")
        print("=" * 70)
        print(f"\nStart URL: {start_url}")
        print(f"Output: {self.config['output_dir']}")
        print(f"Threads: {self.config['threads']}")
        print(f"Max pages: {self.config.get('max_pages', 'unlimited')}")
        print(f"Max depth: {self.config.get('max_depth', 'unlimited')}")
        print(f"Rate limit: {self.config.get('delay_ms', 100)}ms between requests")
        print("\n" + "=" * 70 + "\n")

        # Initialize
        self.start_time = time.time()
        normalized_start = normalize_url(start_url)

        # Mark start URL as visited and add to queue
        self.state.mark_visited(normalized_start)
        self.state.add_to_queue(normalized_start, 0)

        # Get number of threads
        num_threads = self.config.get('threads', 300)

        # Progress reporting
        last_progress_time = time.time()
        progress_interval = 10  # seconds

        try:
            with ThreadPoolExecutor(max_workers=num_threads) as executor:
                active_futures = []

                while not self.should_stop():
                    # Submit new tasks if we have capacity
                    while len(active_futures) < num_threads and not self.state.is_empty():
                        if self.should_stop():
                            break

                        future = executor.submit(self.worker_task)
                        active_futures.append(future)

                    # Wait for some tasks to complete
                    if active_futures:
                        # Check for completed futures
                        done_futures = []
                        for future in active_futures:
                            if future.done():
                                done_futures.append(future)

                        # Remove completed futures
                        for future in done_futures:
                            active_futures.remove(future)

                        # If nothing completed, wait a bit
                        if not done_futures:
                            time.sleep(0.1)

                    # Check if queue is empty and no active futures
                    if self.state.is_empty() and len(active_futures) == 0:
                        # Wait a bit to see if new URLs get added
                        time.sleep(0.5)
                        if self.state.is_empty():
                            print("\n✓ Queue exhausted, no more URLs to crawl")
                            break

                    # Print progress periodically
                    now = time.time()
                    if now - last_progress_time >= progress_interval:
                        self.print_progress()
                        last_progress_time = now

        except KeyboardInterrupt:
            print("\n\n⚠️  Interrupted by user, shutting down...")
            self.stop_requested = True

        # Final statistics
        self.print_final_stats()

    def print_final_stats(self) -> None:
        """Print final crawl statistics."""
        stats = self.state.get_stats()
        elapsed = time.time() - self.start_time if self.start_time else 0

        print("\n" + "=" * 70)
        print("📊 Crawl Summary")
        print("=" * 70)
        print(f"Total URLs discovered: {stats['visited']}")
        print(f"Total URLs processed:  {stats['processed']}")
        print(f"Total URLs failed:     {stats['failed']}")
        print(f"Total time elapsed:    {time.strftime('%H:%M:%S', time.gmtime(elapsed))}")

        if elapsed > 0:
            rate = stats['processed'] / elapsed
            print(f"Average speed:         {rate:.2f} pages/sec")

        print("=" * 70 + "\n")

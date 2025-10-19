"""
Thread-safe crawler state management.
Manages visited URLs, crawl queue, and ensures thread safety.
"""

import threading
from queue import Queue, Empty
from typing import Set, Optional, Tuple


class CrawlerState:
    """Thread-safe state management for the crawler."""

    def __init__(self):
        """Initialize crawler state."""
        self.visited: Set[str] = set()
        self.queue: Queue = Queue()
        self.lock = threading.Lock()
        self._pages_processed = 0
        self._pages_failed = 0

    def is_visited(self, url: str) -> bool:
        """
        Check if URL has been visited.

        Args:
            url: URL to check

        Returns:
            True if visited, False otherwise
        """
        with self.lock:
            return url in self.visited

    def mark_visited(self, url: str) -> bool:
        """
        Mark URL as visited (atomic operation).

        Args:
            url: URL to mark as visited

        Returns:
            True if URL was newly marked (wasn't visited before), False if already visited
        """
        with self.lock:
            if url in self.visited:
                return False
            self.visited.add(url)
            return True

    def add_to_queue(self, url: str, depth: int = 0) -> None:
        """
        Add URL to crawl queue.

        Args:
            url: URL to add
            depth: Depth level from start URL
        """
        self.queue.put((url, depth))

    def get_from_queue(self, timeout: float = 0.1) -> Optional[Tuple[str, int]]:
        """
        Get next URL from queue.

        Args:
            timeout: Timeout in seconds (default: 0.1)

        Returns:
            Tuple of (url, depth) or None if queue is empty
        """
        try:
            return self.queue.get(timeout=timeout)
        except Empty:
            return None

    def queue_size(self) -> int:
        """
        Get current queue size.

        Returns:
            Number of URLs in queue
        """
        return self.queue.qsize()

    def visited_count(self) -> int:
        """
        Get count of visited URLs.

        Returns:
            Number of visited URLs
        """
        with self.lock:
            return len(self.visited)

    def increment_processed(self) -> None:
        """Increment count of successfully processed pages."""
        with self.lock:
            self._pages_processed += 1

    def increment_failed(self) -> None:
        """Increment count of failed pages."""
        with self.lock:
            self._pages_failed += 1

    def get_stats(self) -> dict:
        """
        Get current statistics.

        Returns:
            Dictionary with statistics
        """
        with self.lock:
            return {
                'visited': len(self.visited),
                'queued': self.queue.qsize(),
                'processed': self._pages_processed,
                'failed': self._pages_failed
            }

    def is_empty(self) -> bool:
        """
        Check if queue is empty.

        Returns:
            True if queue is empty, False otherwise
        """
        return self.queue.empty()

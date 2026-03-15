"""BrowserPool — manage a pool of reusable browser instances."""

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, List, Optional

from playwright.async_api import Browser, Playwright

if TYPE_CHECKING:
    from headless_browser.browser import BrowserConfig

logger = logging.getLogger(__name__)


@dataclass
class _PoolEntry:
    browser: Browser
    in_use: bool = False
    created_at: float = field(default_factory=time.time)
    last_used: float = field(default_factory=time.time)


class BrowserPool:
    """Manage a fixed-size pool of Playwright browser instances.

    Usage::

        pool = BrowserPool(max_instances=5)
        browser = await pool.acquire()
        # ... do work ...
        await pool.release(browser)
    """

    def __init__(self, max_instances: int = 5) -> None:
        self.max_instances = max_instances
        self._entries: List[_PoolEntry] = []
        self._lock = asyncio.Lock()
        self._playwright: Optional[Playwright] = None
        self._config: Optional["BrowserConfig"] = None

    # ------------------------------------------------------------------
    # Internal start (called by AIBrowser)
    # ------------------------------------------------------------------

    async def _start(self, playwright: Playwright, config: "BrowserConfig") -> None:
        self._playwright = playwright
        self._config = config

    # ------------------------------------------------------------------
    # Acquire / Release
    # ------------------------------------------------------------------

    async def acquire(self) -> Browser:
        """Acquire an idle browser from the pool, launching one if needed."""
        async with self._lock:
            # Reuse an idle entry
            for entry in self._entries:
                if not entry.in_use:
                    entry.in_use = True
                    entry.last_used = time.time()
                    logger.debug("Reused pooled browser")
                    return entry.browser

            # Create a new one if capacity allows
            if len(self._entries) < self.max_instances:
                browser = await self._launch()
                entry = _PoolEntry(browser=browser, in_use=True)
                self._entries.append(entry)
                logger.info("Pool: launched new browser (%d/%d)", len(self._entries), self.max_instances)
                return browser

        raise RuntimeError(
            f"Browser pool exhausted (max_instances={self.max_instances}). "
            "Release a browser or increase the pool size."
        )

    async def release(self, browser: Browser) -> None:
        """Return a browser to the pool so it can be reused."""
        async with self._lock:
            for entry in self._entries:
                if entry.browser is browser:
                    entry.in_use = False
                    entry.last_used = time.time()
                    logger.debug("Released browser back to pool")
                    return
        logger.warning("Attempted to release a browser not managed by this pool")

    # ------------------------------------------------------------------
    # Health check
    # ------------------------------------------------------------------

    async def health_check(self) -> dict:
        """Return pool health information."""
        async with self._lock:
            total = len(self._entries)
            in_use = sum(1 for e in self._entries if e.in_use)
            return {
                "total": total,
                "in_use": in_use,
                "available": total - in_use,
                "max_instances": self.max_instances,
                "can_grow": total < self.max_instances,
            }

    # ------------------------------------------------------------------
    # Cleanup
    # ------------------------------------------------------------------

    async def close_all(self) -> None:
        """Close all browsers in the pool."""
        async with self._lock:
            for entry in self._entries:
                try:
                    await entry.browser.close()
                except Exception:
                    logger.exception("Error closing pooled browser")
            self._entries.clear()
        logger.info("All pooled browsers closed")

    async def close_idle(self, max_idle_seconds: float = 300) -> int:
        """Close browsers that have been idle longer than *max_idle_seconds*.

        Returns the number of browsers closed.
        """
        now = time.time()
        closed = 0
        async with self._lock:
            remaining: List[_PoolEntry] = []
            for entry in self._entries:
                if not entry.in_use and (now - entry.last_used) > max_idle_seconds:
                    try:
                        await entry.browser.close()
                        closed += 1
                    except Exception:
                        logger.exception("Error closing idle browser")
                else:
                    remaining.append(entry)
            self._entries = remaining
        if closed:
            logger.info("Closed %d idle browsers", closed)
        return closed

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    async def _launch(self) -> Browser:
        if self._playwright is None or self._config is None:
            raise RuntimeError("BrowserPool has not been started. Use AIBrowser with pool_size > 1.")
        launcher = getattr(self._playwright, self._config.browser_type)
        return await launcher.launch(headless=self._config.headless)

    @property
    def size(self) -> int:
        return len(self._entries)

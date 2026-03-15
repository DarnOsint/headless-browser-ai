"""Core AI Browser — launch, navigate, screenshot, and extract text from web pages."""

from __future__ import annotations

import asyncio
import logging
from typing import Optional

from playwright.async_api import async_playwright, Browser, BrowserContext, Page, Playwright
from pydantic import BaseModel, Field

from headless_browser.pool import BrowserPool

logger = logging.getLogger(__name__)


class BrowserConfig(BaseModel):
    """Configuration for AIBrowser."""

    headless: bool = True
    browser_type: str = Field(default="chromium", pattern="^(chromium|firefox|webkit)$")
    viewport_width: int = 1280
    viewport_height: int = 720
    user_agent: Optional[str] = None
    timeout: int = 30_000
    slow_mo: int = 0
    locale: str = "en-US"
    ignore_https_errors: bool = False
    pool_size: int = 1


class AIBrowser:
    """High-level headless browser designed for AI agent workflows.

    Provides simple methods for launching a browser, navigating to pages,
    capturing screenshots, and extracting page text. Supports browser pool
    management for concurrent workloads.
    """

    def __init__(self, config: Optional[BrowserConfig] = None) -> None:
        self.config = config or BrowserConfig()
        self._playwright: Optional[Playwright] = None
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None
        self._page: Optional[Page] = None
        self._pool: Optional[BrowserPool] = None

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    async def launch(self) -> "AIBrowser":
        """Launch the browser and create a default page."""
        self._playwright = await async_playwright().start()
        launcher = getattr(self._playwright, self.config.browser_type)
        self._browser = await launcher.launch(
            headless=self.config.headless,
            slow_mo=self.config.slow_mo,
        )
        self._context = await self._browser.new_context(
            viewport={
                "width": self.config.viewport_width,
                "height": self.config.viewport_height,
            },
            user_agent=self.config.user_agent,
            locale=self.config.locale,
            ignore_https_errors=self.config.ignore_https_errors,
        )
        self._context.set_default_timeout(self.config.timeout)
        self._page = await self._context.new_page()

        if self.config.pool_size > 1:
            self._pool = BrowserPool(max_instances=self.config.pool_size)
            await self._pool._start(self._playwright, self.config)

        logger.info("AIBrowser launched (%s, headless=%s)", self.config.browser_type, self.config.headless)
        return self

    async def close(self) -> None:
        """Shut down the browser and release all resources."""
        if self._pool:
            await self._pool.close_all()
            self._pool = None
        if self._context:
            await self._context.close()
            self._context = None
        if self._browser:
            await self._browser.close()
            self._browser = None
        if self._playwright:
            await self._playwright.stop()
            self._playwright = None
        logger.info("AIBrowser closed")

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------

    async def goto(self, url: str, wait_until: str = "domcontentloaded") -> None:
        """Navigate to *url* and wait for the page to reach *wait_until* state."""
        self._ensure_page()
        assert self._page is not None
        await self._page.goto(url, wait_until=wait_until)
        logger.info("Navigated to %s", url)

    async def go_back(self) -> None:
        """Navigate back in browser history."""
        self._ensure_page()
        assert self._page is not None
        await self._page.go_back()

    async def go_forward(self) -> None:
        """Navigate forward in browser history."""
        self._ensure_page()
        assert self._page is not None
        await self._page.go_forward()

    async def reload(self) -> None:
        """Reload the current page."""
        self._ensure_page()
        assert self._page is not None
        await self._page.reload()

    # ------------------------------------------------------------------
    # Content
    # ------------------------------------------------------------------

    async def get_text(self, selector: Optional[str] = None) -> str:
        """Return visible text content of the page or a specific element."""
        self._ensure_page()
        assert self._page is not None
        if selector:
            element = await self._page.query_selector(selector)
            if element is None:
                return ""
            return (await element.inner_text()).strip()
        return (await self._page.inner_text("body")).strip()

    async def get_html(self) -> str:
        """Return the full HTML content of the current page."""
        self._ensure_page()
        assert self._page is not None
        return await self._page.content()

    async def get_url(self) -> str:
        """Return the current page URL."""
        self._ensure_page()
        assert self._page is not None
        return self._page.url

    async def get_title(self) -> str:
        """Return the current page title."""
        self._ensure_page()
        assert self._page is not None
        return await self._page.title()

    # ------------------------------------------------------------------
    # Screenshots
    # ------------------------------------------------------------------

    async def screenshot(self, path: str = "screenshot.png", full_page: bool = False) -> bytes:
        """Capture a screenshot and save it to *path*. Returns raw PNG bytes."""
        self._ensure_page()
        assert self._page is not None
        data = await self._page.screenshot(path=path, full_page=full_page)
        logger.info("Screenshot saved to %s", path)
        return data

    # ------------------------------------------------------------------
    # Pool access
    # ------------------------------------------------------------------

    @property
    def pool(self) -> Optional[BrowserPool]:
        """Return the browser pool, if configured."""
        return self._pool

    @property
    def page(self) -> Optional[Page]:
        """Return the active Playwright page."""
        return self._page

    @property
    def context(self) -> Optional[BrowserContext]:
        """Return the active browser context."""
        return self._context

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _ensure_page(self) -> None:
        if self._page is None:
            raise RuntimeError("Browser not launched. Call `await browser.launch()` first.")

    # ------------------------------------------------------------------
    # Context manager
    # ------------------------------------------------------------------

    async def __aenter__(self) -> "AIBrowser":
        await self.launch()
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.close()

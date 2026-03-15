"""ScreenshotManager — capture, compare, and manage screenshots."""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Optional

from playwright.async_api import Page

logger = logging.getLogger(__name__)


class ScreenshotManager:
    """Capture full-page, viewport, and element-level screenshots.

    Supports saving to disk and basic comparison via content hashing.

    Usage::

        sm = ScreenshotManager(page, output_dir="screenshots")
        await sm.capture("homepage")
        await sm.full_page("homepage_full")
        await sm.element("header", selector="header")
        changed = await sm.compare("homepage")
    """

    def __init__(self, page: Page, output_dir: str = "screenshots") -> None:
        self._page = page
        self._output_dir = Path(output_dir)
        self._output_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Capture
    # ------------------------------------------------------------------

    async def capture(self, name: str = "screenshot", fmt: str = "png") -> Path:
        """Capture a viewport screenshot and save it as *name*."""
        path = self._build_path(name, fmt)
        await self._page.screenshot(path=str(path))
        logger.info("Viewport screenshot saved: %s", path)
        return path

    async def full_page(self, name: str = "full_page", fmt: str = "png") -> Path:
        """Capture a full-page screenshot (scrolled)."""
        path = self._build_path(name, fmt)
        await self._page.screenshot(path=str(path), full_page=True)
        logger.info("Full-page screenshot saved: %s", path)
        return path

    async def element(self, name: str, selector: str, fmt: str = "png") -> Optional[Path]:
        """Capture a screenshot of a specific element identified by *selector*.

        Returns ``None`` if the element is not found.
        """
        el = await self._page.query_selector(selector)
        if el is None:
            logger.warning("Element not found for screenshot: %s", selector)
            return None
        path = self._build_path(name, fmt)
        await el.screenshot(path=str(path))
        logger.info("Element screenshot saved: %s", path)
        return path

    # ------------------------------------------------------------------
    # Compare
    # ------------------------------------------------------------------

    async def compare(self, name: str, fmt: str = "png") -> bool:
        """Take a new screenshot and compare it to the previously saved one.

        Returns ``True`` if the screenshot has changed (or no previous version
        exists), ``False`` if unchanged.
        """
        path = self._build_path(name, fmt)
        old_hash = self._file_hash(path) if path.exists() else None
        await self._page.screenshot(path=str(path))
        new_hash = self._file_hash(path)
        changed = old_hash != new_hash
        if changed:
            logger.info("Screenshot '%s' changed", name)
        else:
            logger.info("Screenshot '%s' unchanged", name)
        return changed

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------

    def list_screenshots(self) -> list[str]:
        """List all screenshot files in the output directory."""
        return sorted(p.name for p in self._output_dir.iterdir() if p.is_file())

    def delete(self, name: str, fmt: str = "png") -> bool:
        """Delete a screenshot by name. Returns True if deleted."""
        path = self._build_path(name, fmt)
        if path.exists():
            path.unlink()
            return True
        return False

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _build_path(self, name: str, fmt: str) -> Path:
        filename = f"{name}.{fmt}" if "." not in name else name
        return self._output_dir / filename

    @staticmethod
    def _file_hash(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

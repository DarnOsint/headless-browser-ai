"""Navigator — interact with pages using natural language or CSS selectors."""

from __future__ import annotations

import logging
import re
from typing import Optional, Union

from playwright.async_api import Page, Locator

logger = logging.getLogger(__name__)


class Navigator:
    """Click, fill, select, scroll and wait using natural-language descriptions
    or standard CSS/XPath selectors.

    The resolver tries selectors in order:
      1. Exact CSS / XPath (if it looks like one)
      2. Playwright ``get_by_text`` (visible text match)
      3. Playwright ``get_by_role`` with name
      4. Playwright ``get_by_label``
      5. Playwright ``get_by_placeholder``
    """

    def __init__(self, page: Page) -> None:
        self._page = page

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def click(self, selector_or_text: str, timeout: Optional[int] = None) -> None:
        """Click an element identified by a CSS selector or natural-language text."""
        locator = await self._resolve(selector_or_text)
        kwargs = {"timeout": timeout} if timeout else {}
        await locator.click(**kwargs)
        logger.info("Clicked: %s", selector_or_text)

    async def fill(self, field: str, value: str, timeout: Optional[int] = None) -> None:
        """Fill an input field identified by label, placeholder, or selector."""
        locator = await self._resolve_input(field)
        kwargs = {"timeout": timeout} if timeout else {}
        await locator.fill(value, **kwargs)
        logger.info("Filled '%s' with value", field)

    async def select(self, selector_or_text: str, value: str, timeout: Optional[int] = None) -> None:
        """Select an option from a ``<select>`` element."""
        locator = await self._resolve(selector_or_text)
        kwargs = {"timeout": timeout} if timeout else {}
        await locator.select_option(value, **kwargs)
        logger.info("Selected '%s' in %s", value, selector_or_text)

    async def scroll(self, direction: str = "down", amount: int = 500) -> None:
        """Scroll the page. *direction* can be ``up``, ``down``, ``left``, ``right``."""
        delta_x, delta_y = 0, 0
        if direction == "down":
            delta_y = amount
        elif direction == "up":
            delta_y = -amount
        elif direction == "right":
            delta_x = amount
        elif direction == "left":
            delta_x = -amount
        else:
            raise ValueError(f"Invalid scroll direction: {direction}")
        await self._page.mouse.wheel(delta_x, delta_y)
        logger.info("Scrolled %s by %d px", direction, amount)

    async def wait(self, selector_or_text: str, state: str = "visible", timeout: int = 30_000) -> None:
        """Wait for an element to reach the given *state* (visible, hidden, attached, detached)."""
        locator = await self._resolve(selector_or_text)
        await locator.wait_for(state=state, timeout=timeout)
        logger.info("Waited for '%s' to be %s", selector_or_text, state)

    async def hover(self, selector_or_text: str) -> None:
        """Hover over an element."""
        locator = await self._resolve(selector_or_text)
        await locator.hover()
        logger.info("Hovered: %s", selector_or_text)

    async def type_text(self, selector_or_text: str, text: str, delay: int = 50) -> None:
        """Type text character-by-character into an element (useful for autocomplete)."""
        locator = await self._resolve(selector_or_text)
        await locator.press_sequentially(text, delay=delay)
        logger.info("Typed into '%s'", selector_or_text)

    # ------------------------------------------------------------------
    # Resolution helpers
    # ------------------------------------------------------------------

    def _looks_like_selector(self, text: str) -> bool:
        """Heuristic: does *text* look like a CSS or XPath selector?"""
        if text.startswith(("//", "xpath=")):
            return True
        if re.match(r"^[#.\[]", text):
            return True
        if re.match(r"^[a-z][\w-]*(\s*[>+~]\s*[a-z]|\[)", text, re.IGNORECASE):
            return True
        return False

    async def _resolve(self, selector_or_text: str) -> Locator:
        """Resolve a natural-language description or selector to a Playwright Locator."""
        if self._looks_like_selector(selector_or_text):
            return self._page.locator(selector_or_text)

        # Try get_by_role with accessible name
        for role in ("button", "link", "menuitem", "tab", "checkbox", "radio"):
            locator = self._page.get_by_role(role, name=selector_or_text)
            if await locator.count() > 0:
                return locator.first

        # Try visible text
        locator = self._page.get_by_text(selector_or_text, exact=False)
        if await locator.count() > 0:
            return locator.first

        # Try label
        locator = self._page.get_by_label(selector_or_text)
        if await locator.count() > 0:
            return locator.first

        # Try placeholder
        locator = self._page.get_by_placeholder(selector_or_text)
        if await locator.count() > 0:
            return locator.first

        # Fallback: treat as CSS selector
        return self._page.locator(selector_or_text)

    async def _resolve_input(self, field: str) -> Locator:
        """Resolve an input field by label, placeholder, or selector."""
        if self._looks_like_selector(field):
            return self._page.locator(field)

        # Label first
        locator = self._page.get_by_label(field)
        if await locator.count() > 0:
            return locator.first

        # Placeholder
        locator = self._page.get_by_placeholder(field)
        if await locator.count() > 0:
            return locator.first

        # Role textbox with name
        locator = self._page.get_by_role("textbox", name=field)
        if await locator.count() > 0:
            return locator.first

        # Fallback
        return self._page.locator(field)

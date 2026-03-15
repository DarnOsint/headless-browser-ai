"""SessionManager — save, load, and manage browser session state."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from playwright.async_api import BrowserContext, Page

logger = logging.getLogger(__name__)


class SessionManager:
    """Persist and restore cookies and storage state across browsing sessions.

    Usage::

        session = SessionManager()
        await session.save_cookies(page, "session.json")
        # ... later ...
        await session.load_cookies(page, "session.json")
    """

    def __init__(self, storage_dir: str = ".sessions") -> None:
        self._storage_dir = Path(storage_dir)
        self._storage_dir.mkdir(parents=True, exist_ok=True)
        self._sessions: Dict[str, Dict[str, Any]] = {}

    # ------------------------------------------------------------------
    # Cookies
    # ------------------------------------------------------------------

    async def save_cookies(self, page_or_context: Page | BrowserContext, name: str) -> Path:
        """Save cookies from *page_or_context* to a JSON file under *name*."""
        context = self._get_context(page_or_context)
        cookies = await context.cookies()
        path = self._resolve_path(name)
        path.write_text(json.dumps(cookies, indent=2), encoding="utf-8")
        logger.info("Saved %d cookies to %s", len(cookies), path)
        return path

    async def load_cookies(self, page_or_context: Page | BrowserContext, name: str) -> int:
        """Load cookies from a JSON file and add them to *page_or_context*.

        Returns the number of cookies loaded.
        """
        context = self._get_context(page_or_context)
        path = self._resolve_path(name)
        if not path.exists():
            logger.warning("Cookie file not found: %s", path)
            return 0
        cookies = json.loads(path.read_text(encoding="utf-8"))
        await context.add_cookies(cookies)
        logger.info("Loaded %d cookies from %s", len(cookies), path)
        return len(cookies)

    async def clear_cookies(self, page_or_context: Page | BrowserContext) -> None:
        """Clear all cookies from *page_or_context*."""
        context = self._get_context(page_or_context)
        await context.clear_cookies()
        logger.info("Cleared all cookies")

    # ------------------------------------------------------------------
    # Full storage state (cookies + localStorage + sessionStorage)
    # ------------------------------------------------------------------

    async def save_state(self, context: BrowserContext, name: str) -> Path:
        """Persist the full storage state (cookies, localStorage, etc.)."""
        path = self._resolve_path(name)
        await context.storage_state(path=str(path))
        logger.info("Saved full storage state to %s", path)
        return path

    # ------------------------------------------------------------------
    # Session management
    # ------------------------------------------------------------------

    def list_sessions(self) -> List[str]:
        """Return names of all stored session files."""
        return [p.name for p in self._storage_dir.glob("*.json")]

    def delete_session(self, name: str) -> bool:
        """Delete a stored session file. Returns True if deleted."""
        path = self._resolve_path(name)
        if path.exists():
            path.unlink()
            logger.info("Deleted session %s", name)
            return True
        return False

    def session_exists(self, name: str) -> bool:
        """Check whether a session file exists."""
        return self._resolve_path(name).exists()

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _resolve_path(self, name: str) -> Path:
        if not name.endswith(".json"):
            name += ".json"
        return self._storage_dir / name

    @staticmethod
    def _get_context(page_or_context: Page | BrowserContext) -> BrowserContext:
        if isinstance(page_or_context, Page):
            return page_or_context.context
        return page_or_context

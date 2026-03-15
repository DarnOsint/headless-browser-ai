"""Headless Browser AI — A headless browser for AI agents with natural language selectors."""

from headless_browser.browser import AIBrowser
from headless_browser.navigator import Navigator
from headless_browser.extractor import ContentExtractor
from headless_browser.session import SessionManager
from headless_browser.pool import BrowserPool
from headless_browser.screenshot import ScreenshotManager

__all__ = [
    "AIBrowser",
    "Navigator",
    "ContentExtractor",
    "SessionManager",
    "BrowserPool",
    "ScreenshotManager",
]

__version__ = "0.1.0"
